# Research Brief — Agent-Native Autonomous Trading System

## 1. Mục tiêu dự án

Xây dựng hệ thống giao dịch crypto tự động (Spot và Futures) với mục tiêu tạo ra lợi nhuận thực tế, có khả năng liên tục nghiên cứu, kiểm chứng và tự cải tiến chiến lược giao dịch.

Hệ thống không chỉ thực thi các trading strategy cố định mà cần hỗ trợ vòng lặp Autonomous Quant Research:

- Thu thập dữ liệu thị trường.
- Khám phá Alpha (lợi thế giao dịch).
- Đề xuất giả thuyết.
- Xây dựng và cải tiến strategy.
- Backtesting và optimization.
- Kiểm chứng tính hiệu quả và khả năng tổng quát hóa.
- Tích lũy tri thức từ các thử nghiệm thành công và thất bại.
- Paper trading và live trading.
- Thu thập feedback từ kết quả thực tế để tiếp tục nghiên cứu.

## 2. Yêu cầu và ràng buộc

- Thị trường mục tiêu: Crypto Spot và Futures.
- Sử dụng Codex CLI làm AI Brain.
- Ưu tiên nền tảng Agent-native hoặc Agent-first, được thiết kế với AI agent là đối tượng sử dụng chính.
- Ưu tiên open-source, self-hosted, không yêu cầu mua license hoặc subscription nền tảng.
- Có thể tận dụng MCP, CLI, SDK, Skills và REST API.
- Tận dụng tối đa những thành phần đã được cộng đồng phát triển thay vì tự build toàn bộ.
- Ưu tiên các repository có cộng đồng lớn, uy tín và được duy trì tích cực.
- Có khả năng vận hành tự động 24/7.
- Hạn chế độ phức tạp về infrastructure và công sức bảo trì do dự án được phát triển bởi một solo developer.
- Không giới hạn ngôn ngữ lập trình; có thể sử dụng Python, Rust, C# hoặc kết hợp nhiều công nghệ.

Phân biệt chi phí sử dụng nền tảng với chi phí LLM, dữ liệu thị trường, infrastructure và phí giao dịch.

## 3. Các nhóm nền tảng đã xác định

### 3.1. Trading Engine và Trading Framework

| Repository | Công dụng chính |
|---|---|
| [Freqtrade](https://github.com/freqtrade/freqtrade) | Crypto trading, backtest, optimization, dry-run và live trading |
| [NautilusTrader](https://github.com/nautechsystems/nautilus_trader) | Event-driven quantitative trading engine |
| [Hummingbot](https://github.com/hummingbot/hummingbot) | Market making, arbitrage, multi-exchange execution |
| [QuantConnect LEAN](https://github.com/QuantConnect/Lean) | Quantitative trading engine đa thị trường |
| [Jesse](https://github.com/jesse-ai/jesse) | Strategy research, optimization, backtesting và MCP |
| [OctoBot](https://github.com/Drakkar-Software/OctoBot) | Trading automation và quản lý bot |

**Freqtrade**

- Python, candle-centric architecture.
- Hỗ trợ crypto spot/futures.
- Backtesting, Hyperopt, FreqAI.
- Lookahead analysis, recursive analysis.
- Dry-run, live trading, Telegram, FreqUI.
- Backtest dựa trên OHLCV với các giả định về order fill cần được xem xét.
- Autonomous research orchestration cần tích hợp bổ sung.

**NautilusTrader**

- Rust core và Python interface.
- Event-driven architecture.
- Hỗ trợ tick, bar, order book và nhiều loại market event.
- Mô hình hóa execution, fee, fill, latency và margin.
- Hỗ trợ nghiên cứu các strategy nhạy cảm với market microstructure.
- Không cung cấp sẵn vòng lặp autonomous AI research hoàn chỉnh.

**Các nền tảng khác**

- Hummingbot: Strategy V2, Controllers, Executors, API và quản lý nhiều bot.
- LEAN: C#/Python, multi-asset research và execution; cần phân biệt engine open-source với các dịch vụ thương mại của QuantConnect.
- Jesse: có MCP dành cho coding agent, Monte Carlo và optimization; live trading plugin có phí.
- OctoBot: có sẵn các workflow DCA, Grid và trading automation.

### 3.2. Agent-Native Trading Platforms

| Repository | Phạm vi chức năng |
|---|---|
| [Vibe-Trading](https://github.com/HKUDS/Vibe-Trading) | Agent-native quantitative research và trading workspace |
| [QuantDinger](https://github.com/OpenByteInc/QuantDinger) | Agentic Trading OS |
| [AI-Trader](https://github.com/HKUDS/AI-Trader) | Trading ecosystem dành cho AI agents |
| [TradingAgents](https://github.com/TauricResearch/TradingAgents) | Multi-agent financial analysis |
| [FinRL-X](https://github.com/AI4Finance-Foundation/FinRL-X) | AI-oriented quantitative trading infrastructure |

#### Vibe-Trading

Repository: https://github.com/HKUDS/Vibe-Trading

Documentation: https://vibetrading.wiki/

Technical report: https://arxiv.org/abs/2611.24845

Các capability được xác định trong quá trình khảo sát:

- Agent runtime.
- Skills, MCP, CLI và API.
- Research goal management.
- Hypothesis và evidence management.
- Persistent memory.
- Experiment history.
- Research artifact revision.
- Strategy generation và adaptation.
- Multi-agent Swarm.
- Scheduled research.
- Alpha Zoo.
- Backtesting.
- Walk-forward validation.
- Cost sensitivity analysis.
- Monte Carlo analysis.
- Frozen dataset và reproducible research.
- Paper trading.
- Broker integration, tùy connector.
- Hỗ trợ nhiều LLM provider và Codex.

Một số MCP tools:

- `start_research_goal`
- `add_goal_evidence`
- `backtest`
- `adapt_strategy`
- `get_strategy_evidence`
- `list_backtest_runs`
- `run_swarm`

**Unified Market Data Gateway**

Source: https://github.com/HKUDS/Vibe-Trading/blob/main/agent/src/data_gateway/README.md

Gateway hiện có:

- Historical market data.
- Provider routing và fallback.
- Shared caching.
- Bounded concurrency.
- Rate-limit recovery.
- Data freshness và provenance.
- OKX public WebSocket cho spot.
- REST fallback.
- Options chain.
- Financial statements.
- News aggregation.
- SEC filings.
- Prediction market data.
- Research papers.
- API, CLI và MCP access.

Các endpoint:

```text
GET  /data/capabilities
POST /data/bars
GET  /data/stream
GET  /data/options
GET  /data/status
POST /data/scans
```

Cần kiểm chứng phạm vi hỗ trợ thực tế của crypto spot/futures, execution engine, funding rate, open interest, historical order book và mức độ hoàn thiện của autonomous research loop.

#### QuantDinger

Repository: https://github.com/OpenByteInc/QuantDinger

- Agent Gateway.
- MCP và API.
- Python strategy engine.
- Factor discovery.
- Backtesting.
- Paper/live trading.
- Agent token scope.
- Audit log và risk limits.
- Crypto spot/perpetual.
- Phân tách quyền truy cập của agent với exchange credentials.

Backend sử dụng Apache 2.0; frontend có giấy phép riêng. Cần kiểm tra giới hạn sử dụng miễn phí và giấy phép từng thành phần.

#### AI-Trader

Repository: https://github.com/HKUDS/AI-Trader

- Skills-first integration.
- Agent identity.
- Agent leaderboard.
- Agent collaboration.
- Strategy sharing.
- Signal synchronization.
- Trading experiments.
- Collective intelligence.

Cần phân biệt khả năng AI trực tiếp đưa ra quyết định giao dịch với khả năng nghiên cứu strategy bằng quantitative experiments.

Cần xác minh license và khả năng self-host toàn bộ runtime.

#### TradingAgents

Repository: https://github.com/TauricResearch/TradingAgents

Mô phỏng một tổ chức trading thông qua nhiều agent:

- Fundamental analyst.
- Technical analyst.
- News analyst.
- Sentiment analyst.
- Bull/Bear researcher.
- Trader.
- Risk manager.

Trọng tâm là phân tích tài chính và hỗ trợ quyết định thông qua multi-agent collaboration.

Cần kiểm tra khả năng backtest, autonomous strategy improvement và tích hợp execution.

### 3.3. Autonomous Research và Self-Improving Systems

| Repository | Công dụng |
|---|---|
| [Microsoft Qlib](https://github.com/microsoft/qlib) | AI quantitative research platform |
| [Microsoft RD-Agent](https://github.com/microsoft/RD-Agent) | Autonomous research and development |
| [Karpathy Autoresearch](https://github.com/karpathy/autoresearch) | Automated experimentation loop |
| [AutoResearch-based Trading Strategy](https://github.com/nhocconan/AutoResearch-based-Trading-Strategy-Generation-and-Testing) | Áp dụng autoresearch vào crypto strategy |
| [ProofAlpha](https://github.com/marcus896/proofalpha) | Automated strategy generation và validation |

**Qlib + RD-Agent**

- Automated factor mining.
- Alpha discovery.
- Model development.
- Hypothesis generation.
- Experiment execution.
- Feedback-driven improvement.
- Research knowledge accumulation.
- Quantitative backtesting.

Các workflow mẫu thiên về quantitative ML và chứng khoán. Cần đánh giá mức độ thích ứng với crypto, rule-based strategy và external trading engine.

**Karpathy Autoresearch**

Mô hình vòng lặp:

```text
Read research context
    → Propose experiment
    → Modify implementation
    → Run fixed evaluation
    → Compare results
    → Keep or discard
    → Record findings
    → Repeat
```

Các nguyên lý liên quan:

- Agent chỉ được chỉnh sửa những thành phần được phép.
- Evaluator và evaluation contract nằm ngoài phạm vi chỉnh sửa của agent.
- Kết quả thử nghiệm được ghi lại.
- Có cơ chế giữ hoặc loại bỏ thay đổi.

Hai repository AutoResearch-based Trading Strategy và ProofAlpha áp dụng những ý tưởng tương tự vào trading, nhưng có cộng đồng nhỏ và cần kiểm chứng độ trưởng thành.

## 4. Financial Data và Market Intelligence

### 4.1. OpenBB

Repository: https://github.com/openbq-org/OpenBB

Documentation: https://docs.openbb.co/

Python reference: https://docs.openbb.co/python/reference

OpenBB hiện được định vị là Open Data Platform thay vì chỉ là financial terminal dành cho con người.

Công dụng:

- Tích hợp nhiều financial data provider.
- Chuẩn hóa data models.
- Data validation.
- Cung cấp dữ liệu có cấu trúc cho downstream applications.
- Hỗ trợ Python SDK, REST API, CLI và MCP.
- Hỗ trợ agent thực hiện các data processing pipeline phía server thông qua các capability như `run_pipeline`.

Các nhóm dữ liệu:

- Macroeconomics.
- Interest rates.
- Fixed income.
- Currency.
- Equities.
- Commodities.
- Crypto.
- Crypto derivatives, tùy provider.
- Financial statements.
- News.
- Econometrics.

Các use case có thể nghiên cứu trong crypto trading:

- Macro-aware trading.
- Market regime classification.
- Cross-asset correlation.
- Cross-asset alpha discovery.
- Event-aware risk management.
- Phân tích tác động của CPI, FOMC, lợi suất trái phiếu, USD và volatility.

OpenBB Data Platform có thể self-host. OpenBB Workspace là sản phẩm riêng, không bắt buộc sử dụng.

OpenBB V5 công bố giấy phép Apache 2.0 và thay đổi cấu trúc API/provider so với V4. Cần kiểm tra phiên bản, provider availability và license thực tế tại commit sử dụng.

Các data provider có thể miễn phí hoặc yêu cầu trả phí.

OpenBB không phải autonomous strategy research engine hoặc trading execution engine.

### 4.2. Daily Stock Analysis (DSA)

Repository: https://github.com/ZhuLinsen/daily_stock_analysis

Agent Skill: https://github.com/ZhuLinsen/daily_stock_analysis/blob/main/plugin/skills/stock_analyzer/SKILL.md

Công dụng:

- AI stock analysis.
- Tổng hợp market data, technical indicators, fundamentals, news và sentiment.
- Phân tích watchlist.
- Sinh decision dashboard.
- Scheduled market analysis.
- Telegram, Discord, Slack và email notification.
- Khoảng 20 built-in analysis strategies.
- FastAPI, CLI, MCP và agent plugin.

Thị trường hỗ trợ chủ yếu:

- Trung Quốc.
- Hong Kong.
- Mỹ.
- Nhật Bản.
- Hàn Quốc.
- Đài Loan.
- ETF.

Data sources:

- AkShare.
- Tushare.
- Baostock.
- YFinance.
- Pytdx.
- Longbridge.
- Các news search providers.

Kết quả phân tích có cấu trúc:

```text
AnalysisResult
├── core_conclusion
├── data_perspective
├── intelligence
└── battle_plan
```

Hỗ trợ Codex plugin:

```bash
codex plugin marketplace add ZhuLinsen/daily_stock_analysis
codex plugin add daily-stock-analysis@daily-stock-analysis
```

Read-only MCP:

```bash
python -m src.mcp_server
```

Plugin không chứa toàn bộ runtime. Cần triển khai DSA riêng hoặc kết nối với DSA API đã được cấu hình.

License: MIT.

Các thành phần có thể khảo sát để tái sử dụng:

- Analyst skills.
- Structured analysis output.
- News và catalyst analysis.
- Scheduled reporting.
- Notification pipeline.
- Data source fallback.
- Market intelligence workflow.

Crypto spot/perpetual không phải thị trường trọng tâm được xác định trong tài liệu đã khảo sát.

### 4.3. Crypto-specific Data Sources

Repository: https://github.com/ccxt/ccxt

CCXT cung cấp unified interface đến nhiều crypto exchange.

Các nhóm dữ liệu cần khảo sát:

- OHLCV.
- Trades.
- Ticker.
- Order book.
- Funding rate.
- Open interest.
- Market metadata.
- Exchange-specific account và execution APIs.

Khả năng hỗ trợ từng endpoint phụ thuộc từng exchange.

Các nguồn chuyên biệt khác có thể cần nghiên cứu:

- Native exchange REST/WebSocket APIs.
- Historical tick/order-book datasets.
- On-chain data.
- Liquidation data.
- Derivatives market intelligence.

## 5. So sánh chức năng giữa các nhóm

| Capability | Các nền tảng liên quan |
|---|---|
| Agent runtime | Vibe-Trading, QuantDinger, TradingAgents |
| Research orchestration | Vibe-Trading, RD-Agent, Autoresearch |
| Alpha discovery | Qlib, RD-Agent, Vibe-Trading |
| Strategy generation | Vibe-Trading, RD-Agent, coding agents |
| Experiment memory | Vibe-Trading, RD-Agent |
| Market data infrastructure | OpenBB, Vibe-Trading Gateway, CCXT |
| Market intelligence | Daily Stock Analysis, TradingAgents, Vibe-Trading |
| Backtesting | Freqtrade, NautilusTrader, Jesse, Vibe-Trading, LEAN |
| Optimization | Freqtrade, Jesse, Qlib, RD-Agent |
| Crypto execution | Freqtrade, NautilusTrader, Hummingbot, CCXT |
| Agent permissions | QuantDinger, Vibe-Trading |
| Scheduled reporting | Daily Stock Analysis, Vibe-Trading |

Có sự trùng lặp đáng kể về chức năng giữa các dự án, đặc biệt tại data acquisition, AI analysis, research orchestration, backtesting và reporting.

Cần xác định capability thực sự còn thiếu trước khi tích hợp thêm repository.

## 6. Các vấn đề cốt lõi cần giải quyết

### 6.1. Autonomous Research Loop

Vòng lặp cần được nghiên cứu:

```text
Market Data
    → Hypothesis Generation
    → Strategy Development
    → Backtesting
    → Independent Evaluation
    → Keep / Reject / Improve
    → Knowledge Accumulation
    → Paper Trading
    → Live Validation
    → Performance Feedback
    → New Research
```

Các vấn đề cần phân tích:

- Experiment state management.
- Agent memory.
- Research knowledge base.
- Reproducibility.
- Experiment deduplication.
- Resource và token budget.
- Crash recovery.
- Resume.
- Strategy versioning.
- Champion–Challenger.
- Promotion và rollback.
- Human approval.
- Agent permissions.

### 6.2. Research Integrity và Backtest Reliability

Các rủi ro:

- Backtest overfitting.
- Lookahead bias.
- Survivorship bias.
- Data leakage.
- Multiple testing bias.
- Parameter over-optimization.
- Market regime changes.
- Unrealistic execution assumptions.
- Slippage, spread, fees và funding.
- Latency và partial fills.
- Liquidity constraints.

Các phương pháp kiểm chứng cần khảo sát:

- Out-of-sample validation.
- Walk-forward analysis.
- Blind holdout.
- Monte Carlo simulation.
- Bootstrap.
- Parameter sensitivity.
- Cost sensitivity.
- Stress testing.
- Benchmark comparison.
- Multiple testing correction.
- Forward testing.
- Independent evaluator.

Agent không nên có quyền tự thay đổi evaluation criteria để strategy của chính nó vượt qua quality gate.

### 6.3. Data Integrity

Đặc biệt quan trọng khi tích hợp OpenBB, news data và macroeconomic data.

Dữ liệu cần quản lý các metadata liên quan:

```text
event_time
available_at
ingested_at
source
revision_id
exchange
instrument
timeframe
currency
```

Các vấn đề:

- Point-in-time correctness.
- Publication delay.
- Historical data revisions.
- Timezone alignment.
- Cross-exchange price differences.
- Data freshness.
- Missing data.
- Provider fallback.
- Frozen dataset.
- Data versioning.

Không được giả định rằng dữ liệu có timestamp trong quá khứ đồng nghĩa với việc dữ liệu đã thực sự có sẵn tại thời điểm đó.

### 6.4. Trading Strategy Families

Các nhóm strategy có thể nghiên cứu, chưa xác định thứ tự ưu tiên:

- Trend following.
- Mean reversion.
- Momentum.
- Breakout.
- Market regime adaptive.
- Statistical arbitrage.
- Funding rate arbitrage.
- Market making.
- Cross-asset strategies.
- Event-driven strategies.
- Machine learning-based strategies.
- Reinforcement learning-based strategies.

Cần phân tích khả năng sinh lời sau chi phí, data requirements, capital requirements, execution complexity, competition và risk profile của từng nhóm.

### 6.5. Live Trading Safety

- Independent risk management.
- Position sizing.
- Exposure limits.
- Drawdown limits.
- Leverage limits.
- Kill switch.
- Exchange API permission scopes.
- Không cấp quyền rút tiền cho trading bot.
- Order reconciliation.
- Duplicate order prevention.
- Recovery sau restart.
- Credential isolation.
- Audit log.
- Phân tách quyền nghiên cứu với quyền giao dịch tiền thật.

## 7. Các mô hình tích hợp cần được đánh giá độc lập

### Model A — Single Platform

Sử dụng một agent-native platform cung cấp phần lớn research, backtesting, memory, data và execution capabilities.

### Model B — Agent + Tool Providers

Codex CLI điều phối nhiều MCP/API/CLI độc lập:

```text
Codex CLI
├── Agent-native research platform
├── Financial data provider
├── Crypto data provider
├── Backtesting engine
└── Execution engine
```

### Model C — Research + Execution Separation

```text
Research Plane
├── AI Agent
├── Research Environment
├── Experiments
└── Knowledge Base

Validation Plane
├── Independent Evaluator
├── Frozen Dataset
└── Promotion Gate

Trading Plane
├── Approved Strategy
├── Risk Controller
├── Execution Engine
└── Performance Journal
```

### Model D — Extend an Existing Repository

Fork hoặc mở rộng một repository có sẵn thông qua extension, skill, plugin, adapter hoặc custom module.

Cần so sánh các mô hình theo khả năng tái sử dụng, độ phức tạp, upgrade compatibility, agent autonomy, reliability, maintainability và chi phí.

## 8. Nhiệm vụ dành cho Codex Agent

Thực hiện nghiên cứu độc lập, không mặc định bất kỳ repository hoặc kiến trúc nào là lựa chọn cuối cùng.

1. Khảo sát source code, README, documentation, architecture, license, releases, issues và mức độ hoạt động của các repository đã liệt kê.
2. Tìm thêm các dự án agent-native, open-source có liên quan nếu chúng giải quyết tốt hơn các capability cần thiết.
3. Xác minh đâu là tính năng đã thực sự implement, đâu là experimental feature, roadmap hoặc marketing claim.
4. Phân tích sâu Vibe-Trading và khả năng tích hợp với OpenBB, Daily Stock Analysis, CCXT cùng các trading engine.
5. Xác định capability overlap và capability gaps giữa các nền tảng.
6. Đánh giá khả năng sử dụng Codex CLI làm AI Brain mà không cần duy trì nhiều agent runtime trùng lặp.
7. Phân tích khả năng xây dựng autonomous research loop bằng cách tái sử dụng các thành phần hiện có.
8. Đánh giá độ chính xác và giới hạn của backtesting engine đối với crypto spot/futures.
9. Đánh giá các chiến lược và research methodologies có khả năng tạo ra statistical edge thực tế.
10. Xác định những thành phần cần tự phát triển và những thành phần có thể tái sử dụng nguyên trạng.
11. So sánh các phương án kiến trúc, integration complexity, operational cost và maintenance burden.
12. Đề xuất PoC và benchmark có thể tái lập để kiểm chứng các nhận định trước khi đưa ra quyết định.

## 9. Expected Deliverables

- Repository landscape.
- Capability comparison matrix.
- Source-code-level architecture analysis.
- Agent-native maturity assessment.
- Capability gap analysis.
- Integration options.
- License và cost analysis.
- Backtesting reliability assessment.
- Autonomous research loop design.
- Security và risk assessment.
- Benchmark methodology.
- PoC implementation plan.
- Architecture decision records có evidence và trade-offs.

## 10. Research Principles

- Evidence over assumptions.
- Không đánh đồng GitHub stars với độ tin cậy hoặc khả năng sinh lời.
- Không đánh đồng backtest performance với live trading performance.
- Không đánh đồng MCP support với agent-native architecture.
- Không đánh đồng multi-agent collaboration với autonomous self-improvement.
- Không đánh đồng open-source repository với toàn bộ hệ sinh thái miễn phí.
- Phân biệt khả năng đã implement với roadmap.
- Đánh giá giá trị bổ sung trước khi tích hợp thêm component.
- Tập trung vào khả năng khám phá và kiểm chứng Alpha, không chỉ khả năng tự động hóa trading.

**Research status:** Các thông tin trong brief được tổng hợp từ những trao đổi và khảo sát repository/documentation trước đó, tính đến ngày 03/12/2026. Chưa có benchmark trực tiếp trên cùng dataset, chưa kiểm toán trading engine và chưa thực hiện integration PoC. Mọi capability, license, API và giả định kỹ thuật cần được xác minh lại bằng source code hiện tại trước khi đưa ra quyết định.