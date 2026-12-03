# Kiểm định lịch BTC perpetual với sizing theo rủi ro

Đã hoàn tất ngày 03/12/2026 ICT. [Kết quả thiết kế, validation và holdout](../reports/backtest-261203-2026-freqtrade-weekly-risk.md)

Mục tiêu là so sánh lịch BTC USD-M 1h gốc với cùng lịch có bộ lọc `close > EMA200`. Cả hai dùng Freqtrade 2026.11, ví 100 USDT, isolated 2×, stop cách giá mở 1% và ngân sách lỗ mô hình tối đa 1% equity mỗi lệnh. Dự trù phí, trượt giá và funding khi tính khối lượng. Làm tròn xuống theo lượng và kiểm tra notional tối thiểu. Trả về lý do bỏ tín hiệu khi không thể khớp trong ngân sách.

- Khóa snapshot Binance 1h, 5m, mark 1h và funding. Giữ PoC trước làm bằng chứng đối chiếu. Cửa sổ thiết kế là năm 2023. Chạy từng quý từ 2024 đến hết quý 2/2025, sau đó mới mở holdout tháng 7–12/2025. Giữ tham số cố định giữa các đoạn và bỏ tín hiệu không đủ 28 giờ trước ranh giới.
- Kiểm tra với Freqtrade `lookahead-analysis`, `recursive-analysis`, kiểm tra sizing theo vị thế xuất ra và so sánh với mô hình chi phí bất lợi cố định. Điều kiện có thể nghiên cứu tiếp là lợi nhuận ròng ngoài mẫu dương, đủ giao dịch, kết quả không tập trung ở một đoạn và chịu được stress chi phí. Báo kết quả thiếu mẫu khi các điều kiện dữ liệu hoặc khối lượng giới hạn kết luận.
- Artefact engine và snapshot nằm trong `results/freqtrade-weekly-risk/`. Mã của thử nghiệm nằm trong `tools/freqtrade-weekly/`.
