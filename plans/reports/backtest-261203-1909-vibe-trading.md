# Kết quả PoC backtest BTC spot và perpetual

Ngày 03/12/2026 ICT, tại commit `864de31c2f32ea4073f522c9e4969feb8a7bdc65` của nhánh `handoff/vibe-trading-backtest`, Freqtrade 2026.11 đã chạy xong hai lượt Binance `BTC/USDT` spot và hai lượt Binance `BTC/USDT:USDT` perpetual USD-M isolated trên cùng snapshot. Hai lượt trong mỗi thị trường khớp chính xác về giao dịch, thống kê sau khi bỏ timestamp thực thi, 719 điểm equity từ ví và số dư cuối kỳ. Cả 5 giao dịch perpetual khớp funding tính từ snapshot. [Handoff](../handoffs/vibe-trading-backtest-20261203-1753.md) · Kết quả kiểm chứng (`results/freqtrade-poc/verification.json`)

Dữ liệu, log và bundle được lưu cục bộ trong `results/freqtrade-poc/`. Các đường dẫn đến thư mục này tính từ gốc checkout.

| Thị trường | Giao dịch mỗi lượt | PnL ròng (USDT) | Lợi nhuận trên vốn đầu kỳ | Số dư cuối (USDT) | Funding (USDT) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Spot | 5 | +51.59738725 | +0.515974% | 10,051.59738725 | 0 |
| Perpetual | 5 | +52.56054263 | +0.525605% | 10,052.56054263 | −0.68118918 |

## Snapshot và giả định chạy

- Cửa sổ đánh giá bắt đầu `2026-11-01T00:00:00Z` và kết thúc trước `2026-12-01T00:00:00Z`. Mỗi chuỗi spot, perpetual và mark có đủ 720 nến 1h, cộng 48 nến warm-up từ `2026-10-30T00:00:00Z`. Có 90 kỳ funding cách nhau 8 giờ trong cửa sổ và 6 kỳ trong warm-up. Kiểm tra dữ liệu và trình đọc Freqtrade ghi nhận đủ các mốc, không có khoảng trống hay bản ghi trùng. Danh sách dữ liệu (`results/freqtrade-poc/list-data.log`)
- Manifest ghi URL nguồn, phạm vi, định dạng, phép chuẩn hóa và SHA-256 của sáu phản hồi Binance cùng bốn tệp engine đọc. Giữ nguyên timestamps gốc. File funding của Freqtrade đưa 42 kỳ lệch tối đa 5 ms về mốc giờ UTC để ghép với mark. Manifest SHA-256 `954492b8ed79f7f5b20a494e74539d6542c03d02321a1f5cd55dac2278a4f3d7`. Manifest (`results/freqtrade-poc/snapshot/manifest.json`)
- `WeeklyBaseline` phát tín hiệu long ở nến Chủ nhật 01:00 UTC, thoát ở nến thứ Hai 05:00 UTC và khớp ở đầu nến kế tiếp. Cả hai dùng vốn giả lập 10.000 USDT, stake 1.000 USDT, tối đa một vị thế. Perpetual dùng isolated 1x. Phí cố định của PoC là 0,10% mỗi lượt khớp spot và 0,05% mỗi lượt khớp perpetual. Quy tắc theo lịch tạo năm vị thế giữ qua các kỳ funding để kiểm chứng replay. Chiến lược (`results/freqtrade-poc/strategy/weekly-baseline.py`) · Cấu hình spot (`results/freqtrade-poc/config/spot.json`) · Cấu hình perpetual (`results/freqtrade-poc/config/futures.json`)
- Windows, Python 3.12.10, Freqtrade 2026.11 và CCXT 4.5.95. Cả bốn lượt gọi `backtesting --cache none --export trades`, dùng JSON cục bộ và Binance metadata công khai khi khởi tạo. Các trường BTCUSDT trong hai lần lấy `exchangeInfo` trước và sau thử nghiệm đều khớp. Perpetual dùng bảng leverage tier đi kèm Freqtrade trong chế độ `dry_run`, với checksum ghi trong từng `run.json`. Phiên bản môi trường (`results/freqtrade-poc/environment.txt`) · Đối chiếu metadata (`results/freqtrade-poc/diagnostics/metadata-after-replay/comparison.json`) · [Mã nguồn Binance adapter](https://github.com/freqtrade/freqtrade/blob/2026.11/freqtrade/exchange/binance.py#L388-L397)

## Đối soát funding

Vị thế long đầu tiên giữ 0,012 BTC từ 02:00 UTC 01/11 đến 06:00 UTC 02/11 và qua ba kỳ settlement. Với long, khoản funding mỗi kỳ là `−khối lượng BTC × mark open × funding rate`. [Cách Freqtrade hạch toán funding](https://github.com/freqtrade/freqtrade/blob/2026.11/freqtrade/exchange/exchange.py#L3898-L4005)

| Settlement UTC | Funding rate | Mark open (USDT/BTC) | Funding (USDT) |
| --- | ---: | ---: | ---: |
| 01/11 08:00 | 0.0001 | 77,930.10 | −0.09351612 |
| 01/11 16:00 | 0.0001 | 77,950.92810145 | −0.09354111 |
| 02/11 00:00 | 0.0001 | 78,314.33068216 | −0.09397720 |

Cộng đủ độ chính xác ra `−0.28103443054033206 USDT`, khớp với `funding_fees` trong cả hai lượt perpetual. Cả 5 phép đối soát đạt dung sai tuyệt đối `1e-8 USDT`. Sai lệch lớn nhất quan sát được là `2.78e-17 USDT`. Giá settlement nguyên gốc của Binance khớp ba giá mark open trong ví dụ. Trên toàn snapshot, 55/96 kỳ có hai giá bằng nhau, chênh lệch tuyệt đối lớn nhất 17,02369565 USDT/BTC. Dữ liệu gốc giữ cả hai để kiểm tra giả định định giá. Funding nguồn (`results/freqtrade-poc/snapshot/raw/funding.json`) · Đối soát từng giao dịch (`results/freqtrade-poc/verification.json`)

## Artefact và kiểm chứng lại

| Lượt | Bundle | Lệnh và mã thoát | Log |
| --- | --- | --- | --- |
| Spot 1 | `results/freqtrade-poc/runs/spot-1/backtest-result-2026-12-03_12-16-28.zip` | `results/freqtrade-poc/runs/spot-1/run.json` | `results/freqtrade-poc/runs/spot-1/run.log` |
| Spot 2 | `results/freqtrade-poc/runs/spot-2/backtest-result-2026-12-03_12-16-33.zip` | `results/freqtrade-poc/runs/spot-2/run.json` | `results/freqtrade-poc/runs/spot-2/run.log` |
| Perpetual 1 | `results/freqtrade-poc/runs/futures-1/backtest-result-2026-12-03_12-17-36.zip` | `results/freqtrade-poc/runs/futures-1/run.json` | `results/freqtrade-poc/runs/futures-1/run.log` |
| Perpetual 2 | `results/freqtrade-poc/runs/futures-2/backtest-result-2026-12-03_12-17-41.zip` | `results/freqtrade-poc/runs/futures-2/run.json` | `results/freqtrade-poc/runs/futures-2/run.log` |

Lần thử perpetual ban đầu dừng khi xác thực cấu hình vì Binance futures yêu cầu bật order-book pricing. Hai lượt perpetual đạt dùng cấu hình đã sửa với mô phỏng khớp lệnh trên nến lịch sử. Log lần thử đầu (`results/freqtrade-poc/diagnostics/futures-pricing-validation/run.log`) · [Giả định khớp lệnh Freqtrade](https://www.freqtrade.io/en/stable/backtesting/#assumptions-made-by-backtesting)

Chạy lại bộ kiểm chứng trên các bundle hiện có từ gốc checkout bằng PowerShell. Khi chạy lại engine, dùng lệnh trong `run.json` và đặt `--backtest-directory` vào thư mục mới để giữ bundle hiện tại.

```powershell
$poc = (Resolve-Path 'results/freqtrade-poc').Path
& "$poc/env/.venv-freqtrade/Scripts/python.exe" "$poc/tools/verify-replays.py" --root $poc
```

Các artefact nằm trong `results/freqtrade-poc/` cục bộ. Phạm vi đã xác minh là khả năng tái lập một tháng backtest và hạch toán funding trên Freqtrade.
