# HANDOFF: Vibe-Trading spot và perpetual backtest PoC

## Kết quả phiên tiếp tục ngày 03/12/2026

PoC Freqtrade đạt tiêu chí bàn giao. Bốn lượt chạy dùng cùng snapshot, kết quả hai lượt của mỗi thị trường khớp chính xác và cả 5 giao dịch perpetual khớp funding. Snapshot và bundle nằm trong `results/` của máy đã chạy. [Báo cáo PoC](../reports/backtest-261203-1909-vibe-trading.md)

Hai thử nghiệm tiếp theo cũng đã hoàn tất. [Backtest perpetual 2×](../reports/backtest-261203-1923-vibe-trading-2x.md) · [Kiểm định sizing theo rủi ro và EMA 200](../reports/backtest-261203-2026-freqtrade-weekly-risk.md)

Các phần dưới đây ghi lại trạng thái và kế hoạch tại thời điểm bàn giao ban đầu, lúc 17:53 ICT.

## Mission and current status

Tiếp tục PoC backtest BTC spot và linear perpetual 1h trên cùng venue. Mỗi thị trường cần chạy hai lần trên cùng snapshot đầu vào và đối chiếu kết quả. Phiên nghiên cứu đã hoàn tất khảo sát kiến trúc và chốt yêu cầu tái lập với người dùng. **Chưa cài Freqtrade, chưa tải dataset, chưa tạo strategy, chưa chạy backtest.**

## Scope and guardrails

- Làm việc trong checkout của fork `origin`, nhánh `handoff/vibe-trading-backtest`. Xác minh repository và Git state trên môi trường mới trước khi cài đặt.
- Phạm vi lần chạy đầu gồm BTC spot và USD-M perpetual, dữ liệu công khai, một strategy baseline xác định, hai lần chạy cho mỗi thị trường và đối soát funding.
- Người dùng chốt rằng hai lần chạy dùng cùng dữ liệu là đủ. Freqtrade được phép gọi public API để nạp market metadata khi khởi tạo.
- Giữ credentials ngoài repo và ngoài môi trường backtest. Chỉ chạy workflow phân tích lịch sử ở mốc này. Dry-run liên tục, giao dịch live, agent tự tối ưu và triển khai 24/7 thuộc các mốc sau.

## Current state

Snapshot ghi ngày 03/12/2026 lúc 17:53 ICT. Tại lúc capture, checkout ở `main`, base SHA `f3d6c911f0ca73ff04e248155ecf2f030b24bb31`, trùng với `origin/main` đã kiểm tra trực tiếp. Handoff được đóng gói trên nhánh `handoff/vibe-trading-backtest` của fork.

- Hai file untracked thuộc phạm vi khi bắt đầu handoff là `vibe-trading.md` và `plans/reports/research-261203-1630-vibe-trading.md`. Chúng đi cùng tài liệu này để checkout mới có đầy đủ brief và evidence.
- Index ban đầu rỗng. Không có thay đổi source hoặc config PoC. Không thấy `.venv-freqtrade`, `user_data` hay output backtest tại các đường dẫn dự kiến.
- Windows có Python `3.12.10`, Codex CLI `0.173.0`, Docker CLI `29.8.2` và Compose `5.5.1`. Docker Engine chưa truy cập được qua pipe trong phiên cũ, còn truy vấn WSL trả access denied. Kiểm tra lại sau khi đổi máy. Codex Cloud có thể dùng đường cài Python trên Linux.

## Decisions and rationale

| Quyết định | Lý do và trạng thái |
| --- | --- |
| Backtest trên dataset đã khóa, cho phép nạp metadata công khai | Đây là yêu cầu người dùng đã chốt. Freqtrade `2026.11` đọc lịch sử cục bộ, đồng thời nạp market metadata lúc khởi tạo. Chụp metadata ảnh hưởng phép tính để nhận diện drift. |
| Freqtrade `2026.11`, Binance public data, BTC 1h | Cấu hình PoC đề xuất. Spot `BTC/USDT`, perpetual `BTC/USDT:USDT`, isolated margin. Xác nhận truy cập và độ phủ tại máy chạy trước khi khóa dataset. |
| `2026-11-01T00:00:00Z` đến trước `2026-12-01T00:00:00Z` | Cửa sổ PoC đề xuất cho cả hai thị trường, chưa dùng trong lần chạy thực tế. Tải thêm nến warm-up trước mốc bắt đầu. Giữ cùng cửa sổ UTC, với bộ OHLCV riêng cho mỗi instrument. |
| Model C cho kiến trúc tổng thể | Dùng Codex CLI cho research và evaluator độc lập. Vibe-Trading là comparator sau baseline Freqtrade. NautilusTrader được cân nhắc nếu sai khác fill, margin hoặc latency làm thay đổi kết luận. Benchmark `2022-01-01` đến hết `2025-12-31` trong báo cáo là một mốc riêng. |

## Work performed

- Đọc brief, audit source Vibe-Trading `0.1.20`, đối chiếu docs engine và lưu báo cáo nghiên cứu.
- Kiểm tra Python, Codex, Docker/Compose, trạng thái Git và output folder dự kiến. Đọc source Freqtrade `2026.11` để phân biệt replay cùng snapshot với yêu cầu ngắt mạng hoàn toàn.
- Preview HTML gặp lỗi `process is not defined` trong runtime compiler. Preview bằng sơ đồ trong chat đã mô tả phạm vi PoC và người dùng đã chốt yêu cầu dùng cùng dữ liệu.
- 0 redactions applied. Handoff chỉ chứa thông tin vận hành cần thiết và liên kết nguồn công khai.

## Verification

| Kiểm tra | Kết quả |
| --- | --- |
| Báo cáo nghiên cứu | Đã kiểm tra các đường dẫn nội bộ và bảy navigation anchors. |
| Freqtrade `2026.11` | Đã xác minh package tồn tại, yêu cầu Python `>=3.12` và cách khởi tạo exchange qua source/docs. Chưa thử cài package hoặc tải dữ liệu. |
| Dataset, backtest, spot/perpetual parity, funding | Chưa chạy. Chưa có số liệu performance, benchmark, demo hoặc live execution. |

## Open risks and blockers

- Môi trường chạy còn phải xác minh có thể cài dependencies và kết nối public endpoints của Binance.
- Cần xác định coverage, gap, mark bars, funding cadence và metadata của perpetual. Nếu không đủ dữ liệu cho cửa sổ đề xuất, báo gap cụ thể trước khi đổi cửa sổ hoặc venue.
- Cần chốt strategy baseline, warm-up, fee và tolerance dùng để so sánh. Baseline cần giữ ít nhất một vị thế perpetual qua funding settlement để kiểm chứng hạch toán.

## Exact next actions

1. **First safe step** — đối chiếu `git status --short --branch`, `git log -1 --oneline`, `python --version` và `git remote -v`. Đọc lại brief và phần benchmark được dẫn bên dưới trước khi chọn đường cài.
2. Tạo venv Python 3.12+ riêng. Trên Windows dùng `py -3.12 -m venv .venv-freqtrade` và gọi `& .\.venv-freqtrade\Scripts\python.exe -m pip install "freqtrade==2026.11"`. Trên Linux dùng `python3 -m venv .venv-freqtrade` rồi `.venv-freqtrade/bin/python -m pip install 'freqtrade==2026.11'`. Kiểm tra `freqtrade --version` từ venv, ghi version và dependencies. Tạo userdir làm việc riêng bằng `freqtrade create-userdir`.
3. Tạo config spot và futures riêng, `dry_run: true`, static pairlist, fees đã ghi, cùng rule baseline và timerange. Tải public data, kiểm tra timerange và gaps bằng `list-data --show-timerange`. Lưu snapshot cùng SHA-256, instrument/venue, UTC boundaries, format, coverage và market metadata. Giữ file nguồn nguyên vẹn giữa các lần replay.
4. Chạy `freqtrade backtesting` với `--cache none` hai lần cho mỗi config. Lưu riêng bốn output bundles để không ghi đè và lưu command/exit status. So sánh trades, equity và metrics sau khi bỏ metadata theo thời gian sinh report. Đối chiếu ít nhất một `funding_fees` với settlement và mark có trong snapshot.
5. Kết thúc PoC khi có bốn output bundles, mỗi cặp khớp với cùng input hash, và có bằng chứng đối soát funding. Ghi bất kỳ sai khác hoặc thiếu coverage với nguyên nhân trước khi mở rộng sang Vibe-Trading comparator.

## Source pointers

- [Research brief](../../vibe-trading.md)
- [Research report và benchmark PoC](../reports/research-261203-1630-vibe-trading.md#poc)
- [Freqtrade 2026.11](https://github.com/freqtrade/freqtrade/releases/tag/2026.11)
- [Freqtrade installation](https://www.freqtrade.io/en/stable/installation/) · [Data downloading](https://www.freqtrade.io/en/stable/data-download/) · [Backtesting](https://www.freqtrade.io/en/stable/backtesting/)
- [Vibe-Trading strict perpetual loader](../../agent/backtest/loaders/ccxt_loader.py) · [Freqtrade exchange initialization](https://github.com/freqtrade/freqtrade/blob/2026.11/freqtrade/exchange/exchange.py#L311)
