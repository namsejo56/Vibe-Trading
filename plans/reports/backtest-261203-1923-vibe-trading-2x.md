# Backtest BTC perpetual 2x ngày 2–3/12/2026

Với vốn ban đầu 100 USDT và Binance `BTC/USDT:USDT` isolated 2x, lịch gốc Chủ nhật–thứ Hai không phát tín hiệu trong cửa sổ này. Lịch dịch sang thứ Tư–thứ Năm mở một lệnh long kéo dài 28 giờ. Hai lượt chạy lịch dịch cho cùng kết quả **−8,857369 USDT (−8,857369%)**, số dư cuối **91,142631 USDT**. [PoC tháng 11](backtest-261203-1909-vibe-trading.md) · Đối soát (`results/freqtrade-dec-02-03/verification.json`)

Dữ liệu, log và bundle được lưu cục bộ trong `results/freqtrade-dec-02-03/`. Các đường dẫn đến thư mục này tính từ gốc checkout.

## Cửa sổ và cấu hình

Dùng khung 1h với mốc UTC như PoC trước, từ `2026-12-02T00:00:00Z` đến trước `2026-12-03T12:00:00Z`. Tính theo giờ Việt Nam, cửa sổ bắt đầu 07:00 ngày 2/12 và kết thúc 19:00 ngày 3/12. Snapshot có đủ 36 nến giao dịch và 36 nến mark trong cửa sổ, 48 nến warm-up cho mỗi chuỗi và 5 kỳ funding trong cửa sổ. Nến cuối mở lúc 18:00 và đóng lúc 19:00 ngày 3/12 giờ Việt Nam. Manifest (`results/freqtrade-dec-02-03/snapshot/manifest.json`) · Dữ liệu Freqtrade đọc được (`results/freqtrade-dec-02-03/list-data.log`) · [Binance USD-M market data](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data)

Giữ phí giả lập 0,05% mỗi lượt khớp và đặt ký quỹ mục tiêu 95 USDT. Sau khi làm tròn theo bước khối lượng 0,001 BTC của Binance, Freqtrade dùng 89,51985 USDT ký quỹ và mở vị thế danh nghĩa 179,03970 USDT. Lịch dịch giữ cùng thời lượng, khớp ở đầu nến sau tín hiệu và thoát theo tín hiệu. Cấu hình (`results/freqtrade-dec-02-03/config/futures.json`) · Chiến lược (`results/freqtrade-dec-02-03/strategy/weekday-funding-baseline.py`)

## Giao dịch và đối soát

| Giờ Việt Nam | Khớp lệnh | Giá (USDT/BTC) | Khối lượng |
| --- | --- | ---: | ---: |
| 02/12 09:00 | Mở long | 59.679,90 | 0,003 BTC |
| 03/12 13:00 | Đóng theo tín hiệu | 56.795,70 | 0,003 BTC |

| Thành phần | USDT |
| --- | ---: |
| PnL theo chênh lệch giá | −8,65260000 |
| Phí mở và đóng | −0,17471340 |
| Funding qua ba kỳ | −0,03005560 |
| PnL ròng | **−8,85736900** |

Ba kỳ funding trong lệnh là 02/12 08:00, 02/12 16:00 và 03/12 00:00 UTC. Tính funding từ khối lượng, giá mở nến mark và tỷ lệ funding của từng kỳ cho `−0.030055595543604093 USDT`. Hợp đồng thoát theo tín hiệu. Đối soát lệnh, phí và funding (`results/freqtrade-dec-02-03/verification.json`) · [Mã nguồn Freqtrade](https://github.com/freqtrade/freqtrade/blob/2026.11/freqtrade/exchange/exchange.py#L3898-L4005)

## Bundle cục bộ

Mọi lượt dùng Freqtrade 2026.11 với `--cache none` và cùng manifest SHA-256 `73cf91d81cfadfc071999a90a5b8372320627f15dbc43864e5970d1119cdc7b2`.

| Lượt | Bundle | Lệnh và mã thoát |
| --- | --- | --- |
| Lịch gốc | `results/freqtrade-dec-02-03/runs/weekly-baseline/backtest-result-2026-12-03_12-26-54.zip` | `results/freqtrade-dec-02-03/runs/weekly-baseline/run.json` |
| Lịch dịch 1 | `results/freqtrade-dec-02-03/runs/futures-1/backtest-result-2026-12-03_12-27-00.zip` | `results/freqtrade-dec-02-03/runs/futures-1/run.json` |
| Lịch dịch 2 | `results/freqtrade-dec-02-03/runs/futures-2/backtest-result-2026-12-03_12-27-05.zip` | `results/freqtrade-dec-02-03/runs/futures-2/run.json` |
