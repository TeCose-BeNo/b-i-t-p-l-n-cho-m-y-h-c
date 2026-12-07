# Phương pháp toán cho Máy học

Phần B · Chương 5 **Tối ưu hóa** và Chương 6 **Đặc trưng mẫu và ước lượng**.

[Đặc tả Chương 5](chapters/ch5_optimization/spec.md) · [Phân tích Chương 5](chapters/ch5_optimization/analysis.md)
[Đặc tả Chương 6](chapters/ch6_estimation/spec.md) · [Phân tích Chương 6](chapters/ch6_estimation/analysis.md)
[Nhật ký hỗ trợ AI](PROMPT_LOG.md)

Yêu cầu Python 3.10 trở lên. Chạy từ thư mục gốc của kho Git.

```sh
python -m pip install -r requirements.txt
python -m pytest -q
python -m chapters.ch5_optimization.demo
python -m chapters.ch6_estimation.demo
```

Demo in kết quả và ghi hình PNG vào `outputs/ch5` và `outputs/ch6`. Có thể đặt biến môi trường `MPLBACKEND=Agg` khi chạy trên máy không có giao diện.

Các hàm nằm trong `chapters/<chapter>/src/`. Mỗi chương đi kèm đặc tả, hai bài tự đặt, kiểm thử, phân tích và trích nhật ký. Chương 6 dùng gradient descent của Chương 5 để đối chiếu MLE. Các điểm nối với Chương 1–3 được ghi trong đặc tả của từng chương.
