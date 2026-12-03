# Kiểm định lịch BTC perpetual với sizing theo rủi ro và EMA 200

Đã triển khai và kiểm chứng hai bản lịch BTC USD-M 1h. Bản EMA 200 có PnL ròng dương nhẹ trên sáu quý validation và gần hòa vốn khi tăng chi phí. Cả hai bản đứng ngoài trong sáu tháng holdout vì khối lượng lệnh tối thiểu vượt ngân sách lỗ đã đặt. Kết quả chưa đủ để đưa bản EMA sang thử nghiệm forward. [Kế hoạch](../261203-2026-freqtrade-weekly-risk/plan.md) · Bằng chứng máy đọc (`results/freqtrade-weekly-risk/verification.json`)

Dữ liệu, log và bundle được lưu cục bộ trong `results/freqtrade-weekly-risk/`. Các đường dẫn đến thư mục này tính từ gốc checkout.

## Thiết kế đã khóa

- `WeeklyRisk` giữ lịch long Chủ nhật và thoát thứ Hai trong 28 giờ nếu chưa chạm stop. `WeeklyRiskEma200` dùng cùng lịch và sizing, thêm điều kiện giá đóng nến tín hiệu cao hơn EMA 200 của nến 1h. Khớp tại đầu nến kế tiếp. Nến chi tiết 5m kiểm tra stop và mô phỏng khớp trong giờ. [Chiến lược](../../tools/freqtrade-weekly/weekly-risk.py) · [Giả định Freqtrade](https://www.freqtrade.io/en/stable/backtesting/#assumptions-made-by-backtesting)
- Mỗi đoạn bắt đầu với 100 USDT, Binance isolated 2×, stop cách giá vào 1% và ngân sách lỗ kế hoạch 1% equity lúc vào. Khi tính khối lượng, dự trù phí 5 bp và trượt giá 5 bp mỗi chiều, cộng 3 bp funding cho thời gian giữ. Khối lượng làm tròn xuống, kiểm tra lại theo kích cỡ, notional tối thiểu và số dư. Ở ví 100 USDT, ngân sách 1 USDT giới hạn giá trị vị thế khoảng 81,30 USDT trước khi làm tròn. Theo bước 0,001 BTC của snapshot, trên khoảng 81.301 USDT/BTC thì ngay cả một bước khối lượng đã vượt ngân sách. [Cấu hình](../../tools/freqtrade-weekly/config.json) · Metadata Binance (`results/freqtrade-weekly-risk/snapshot/raw/exchange-info.json`)
- Phí cơ sở là 5 bp mỗi chiều. Kịch bản stress cộng thêm 5 bp mỗi chiều vào chi phí khớp trong engine và giữ nguyên funding lịch sử. Phụ phí mô phỏng chi phí trượt giá trên PnL. Engine vẫn dùng giá khớp OHLCV của nó.
- Tập thiết kế là năm 2023. Sáu đoạn validation theo quý từ tháng 1/2024 đến tháng 6/2025 dùng chung tham số đã khóa. Holdout tháng 7–12/2025 chạy sau các kiểm tra thiết kế và validation. Tín hiệu ở ranh giới bị bỏ nếu thời gian giữ đầy đủ đi quá cuối đoạn.
- Snapshot chứa 27.768 nến 1h giao dịch, 333.216 nến 5m, 27.768 nến mark 1h và 3.471 kỳ funding, gồm warm-up từ 01/11/2022. Kho theo tháng thiếu 24 nến mark ngày 24/02/2023 UTC. REST công khai của cùng Binance cấp đủ 24 nến. Mỗi chuỗi đã qua kiểm tra mốc giờ, khoảng trống, bản ghi trùng và checksum. Manifest (`results/freqtrade-weekly-risk/snapshot/manifest.json`) · [Kho Binance Public Data](https://github.com/binance/binance-public-data)

## Kết quả validation và holdout

PnL là tổng của các đoạn độc lập, với mỗi đoạn bắt đầu lại ở 100 USDT. Drawdown là mức giảm equity lớn nhất trong một đoạn, tính từ dữ liệu ví của engine.

| Validation | Lệnh | PnL cơ sở | PnL stress | Kỳ vọng cơ sở mỗi lệnh | Drawdown cơ sở lớn nhất | Bỏ qua vì sizing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Lịch gốc | 37 | −2,3937 USDT | −4,7548 USDT | −0,0647 USDT | 6,90% | 39/76 |
| Lịch gốc + EMA 200 | 21 | +1,4168 USDT | +0,0709 USDT | +0,0675 USDT | 5,00% | 23/44 |

Bản EMA có lãi ở 2/6 quý, gồm +4,0062 USDT trong quý 4/2024. Hai quý đầu 2025 không có lệnh. Trong holdout, sizing chặn cả 26 tín hiệu lịch gốc và cả 10 tín hiệu qua bộ lọc EMA. Số dư của hai bản giữ 100 USDT, nên holdout chưa cung cấp quan sát PnL từ giao dịch. Bỏ tín hiệu vì vượt ngân sách là hành vi đã định.

## Kiểm chứng và chạy lại

- Freqtrade 2026.11 kiểm tra lookahead trên 30 tín hiệu của bản EMA và ghi nhận 0 sai lệch entry, exit hoặc chỉ báo. Kiểm tra đệ quy ghi chênh lệch EMA làm tròn 0,000% với 999 nến. Kiểm tra thêm 131 mốc tín hiệu trước holdout cho cùng quyết định khi dùng 999 nến warm-up và toàn bộ phần lịch sử trước mốc đó. Lookahead (`results/freqtrade-weekly-risk/runs/lookahead/run.log`) · Recursive analysis (`results/freqtrade-weekly-risk/runs/recursive/run.log`) · Đối chiếu warm-up (`results/freqtrade-weekly-risk/ema-prefix-check.json`)
- Bộ xác minh kiểm tra SHA-256, ZIP, mã thoát, giá stop, giờ vào, đòn bẩy, lượng tối thiểu, ngân sách và số dư cho tất cả 16 bundle. Không có lệnh mở vượt ngân sách kế hoạch hoặc bị thoát cưỡng bức. [Bộ kiểm chứng](../../tools/freqtrade-weekly/summarize-benchmark.py) · Kết quả theo từng đoạn và bundle (`results/freqtrade-weekly-risk/verification.json`)
- Script ngoài mẫu chạy theo ba giai đoạn `design`, `validation`, `holdout`, với `checks` chạy hai công cụ chẩn đoán. Dùng một thư mục đầu ra mới khi muốn tái lập. [Tải và khóa dữ liệu](../../tools/freqtrade-weekly/freeze-data.py) · [Script chạy benchmark](../../tools/freqtrade-weekly/run-benchmark.py)

Để chạy lại trên Linux từ gốc repo, dùng Python 3.12 với Freqtrade `2026.11` và CCXT `4.5.95`. Chọn thư mục kết quả mới và tạo `user_data` trước khi chạy benchmark.

```bash
run_root=results/freqtrade-weekly-risk-replay
python tools/freqtrade-weekly/freeze-data.py "$run_root/snapshot"
python -m freqtrade create-userdir --userdir "$run_root/user_data"
python tools/freqtrade-weekly/run-benchmark.py "$run_root" design
python tools/freqtrade-weekly/run-benchmark.py "$run_root" validation
python tools/freqtrade-weekly/run-benchmark.py "$run_root" checks
python tools/freqtrade-weekly/run-benchmark.py "$run_root" holdout
python tools/freqtrade-weekly/summarize-benchmark.py "$run_root"
```

Khi chạy lại, ghi phiên bản môi trường và đối chiếu đủ 16 bundle gồm 2 lượt design, 12 lượt validation và 2 lượt holdout. Trình tổng hợp xác minh các bundle hiện diện cùng checksum đầu vào.
