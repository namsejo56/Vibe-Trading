"""Two BTC weekly research strategies with identical risk rules."""

import logging
from datetime import timedelta
from decimal import Decimal

from pandas import DataFrame
from talib.abstract import EMA

from freqtrade.configuration import TimeRange
from freqtrade.enums import RunMode
from freqtrade.strategy import IStrategy


logger = logging.getLogger(__name__)
LEVERAGE = 2
STOP_DISTANCE = Decimal("0.01")
RISK_FRACTION = Decimal("0.01")
# Two 5 bp commissions, 5 bp slippage per side, and 3 bp funding total.
ENTRY_COST_RESERVE = Decimal("0.001")
RESERVED_LOSS_RATE = STOP_DISTANCE + 2 * ENTRY_COST_RESERVE + Decimal("0.0003")
HOLD = timedelta(hours=28)


def order_limits(market):
    if not market or market["contractSize"] != 1 or market["symbol"] != "BTC/USDT:USDT":
        return None
    filters = {item["filterType"]: item for item in market["info"]["filters"]}
    lot = filters["LOT_SIZE"]
    market_lot = filters["MARKET_LOT_SIZE"]
    if Decimal(lot["stepSize"]) != Decimal(market_lot["stepSize"]):
        return None
    return (
        Decimal(market_lot["stepSize"]),
        max(Decimal(lot["minQty"]), Decimal(market_lot["minQty"])),
        min(Decimal(lot["maxQty"]), Decimal(market_lot["maxQty"])),
        Decimal(filters["MIN_NOTIONAL"]["notional"]),
    )


def risk_sized_quantity(equity, available_margin, rate, limits):
    step, min_qty, max_qty, min_notional = limits
    risk_notional = equity * RISK_FRACTION / RESERVED_LOSS_RATE
    affordable_notional = available_margin / (Decimal(1) / LEVERAGE + ENTRY_COST_RESERVE)
    qty = (min(risk_notional, affordable_notional, max_qty * rate) / rate // step) * step
    return qty if qty >= min_qty and qty * rate >= min_notional else Decimal(0)


class WeeklyRisk(IStrategy):
    INTERFACE_VERSION = 3
    timeframe = "1h"
    startup_candle_count = 999
    can_short = False
    position_adjustment_enable = False
    minimal_roi = {}
    stoploss = -float(STOP_DISTANCE) * LEVERAGE
    use_exit_signal = True
    order_types = {"entry": "market", "exit": "market", "stoploss": "market", "stoploss_on_exchange": False}

    def leverage(self, pair, current_time, current_rate, proposed_leverage, max_leverage,
                 entry_tag, side, **kwargs):
        return LEVERAGE

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        return dataframe

    def entry_condition(self, dataframe: DataFrame):
        utc = dataframe["date"].dt.tz_convert("UTC")
        return (utc.dt.dayofweek == 6) & (utc.dt.hour == 1)

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["enter_long"] = self.entry_condition(dataframe).astype(int)
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        utc = dataframe["date"].dt.tz_convert("UTC")
        dataframe["exit_long"] = ((utc.dt.dayofweek == 0) & (utc.dt.hour == 5)).astype(int)
        return dataframe

    def log_skip(self, current_time, reason):
        logger.info("RISK_SKIP %s %s %s", type(self).__name__, current_time.isoformat(), reason)
        return 0.0

    def fits_fold(self, current_time):
        if self.config["runmode"] != RunMode.BACKTEST:
            # The lookahead tool truncates its range around individual signals.
            return True
        stop = TimeRange.parse_timerange(self.config.get("timerange")).stopts
        return not stop or (current_time + HOLD).timestamp() <= stop

    def custom_stake_amount(self, pair, current_time, current_rate, proposed_stake,
                            min_stake, max_stake, leverage, entry_tag, side, **kwargs):
        if current_time.minute or current_time.second:
            # A rejected entry at the next hourly open may otherwise be retried every 5m.
            return 0.0
        if not self.fits_fold(current_time):
            return self.log_skip(current_time, "fold_boundary")
        # Confirmation also rejects the engine's stake fallback if this callback fails.
        try:
            limits = order_limits(self.dp.market(pair))
            if limits is None or leverage != LEVERAGE or side != "long":
                return self.log_skip(current_time, "unsupported_order")
            rate = Decimal(str(current_rate))
            equity = Decimal(str(self.wallets.get_total_stake_amount()))
            available = Decimal(str(max_stake))
            qty = risk_sized_quantity(equity, available, rate, limits)
            if not qty:
                return self.log_skip(current_time, "minimum_order_over_budget")
            # Give Freqtrade enough headroom for float conversion. If its reserved
            # minimum requires a larger quantity, confirmation rejects that increase.
            stake = float(qty * rate / LEVERAGE) * (1 + 1e-10)
            request = max(stake, min_stake or 0)
            if request > max_stake:
                return self.log_skip(current_time, "engine_minimum_unaffordable")
            return request
        except (ArithmeticError, AttributeError, KeyError, TypeError, ValueError):
            return self.log_skip(current_time, "missing_constraints")

    def confirm_trade_entry(self, pair, order_type, amount, rate, time_in_force,
                            current_time, entry_tag, side, **kwargs):
        try:
            limits = order_limits(self.dp.market(pair))
            if (limits is None or side != "long" or current_time.minute or current_time.second
                or not self.fits_fold(current_time)):
                return False
            step, min_qty, max_qty, min_notional = limits
            quantity = Decimal(str(amount))
            notional = quantity * Decimal(str(rate))
            equity = Decimal(str(self.wallets.get_total_stake_amount()))
            available = Decimal(str(self.wallets.get_available_stake_amount()))
            if (min_qty <= quantity <= max_qty and quantity % step == 0
                and notional >= min_notional and notional * RESERVED_LOSS_RATE <= equity * RISK_FRACTION
                and notional * (Decimal(1) / LEVERAGE + ENTRY_COST_RESERVE) <= available):
                return True
            return bool(self.log_skip(current_time, "rounded_order_over_budget"))
        except (ArithmeticError, AttributeError, KeyError, TypeError, ValueError):
            return bool(self.log_skip(current_time, "missing_constraints"))


class WeeklyRiskEma200(WeeklyRisk):
    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["ema200"] = EMA(dataframe, timeperiod=200)
        return dataframe

    def entry_condition(self, dataframe: DataFrame):
        return super().entry_condition(dataframe) & (dataframe["close"] > dataframe["ema200"])
