# Phần A — Thiết lập Flow Vibe Coding & Pilot

Tài liệu này giới thiệu phần **Flow** (quy trình phát triển có hỗ trợ AI) và bộ kiểm thử thí điểm **Pilot** do mình thực hiện, đồng thời hướng dẫn cách cài đặt môi trường và chạy kiểm thử.

##  Giới thiệu phần Flow

Phần **Flow** xác định bộ quy tắc, mẫu prompt, danh sách kiểm tra và rủi ro nhằm chuẩn hóa cách làm việc với AI, hạn chế lỗi ngầm và đảm bảo mọi kết quả đều có kiểm chứng[cite: 11, 12].

* **Cấu trúc thư mục `flow/`:**
  * `flow.png` (hoặc `flow_with_explanation.png`): Sơ đồ luồng triển khai và giải thích các bước/cổng kiểm soát[cite: 11, 12].
  * `RULES.md`: Các quy tắc bắt buộc khi triển khai và kiểm chứng[cite: 11, 12].
  * `prompt_templates.md`: Các mẫu prompt chuẩn cho từng loại tác vụ[cite: 11, 12].
  * `checklist.md`: Danh sách kiểm tra trước khi chốt mã hoặc tài liệu[cite: 11, 12].
  * `risks.md`: Các rủi ro/lỗi thường gặp và cách phòng tránh[cite: 11, 12].
  * `prompts.md`: Nhật ký chi tiết các lượt dùng AI cho phần Flow & Pilot[cite: 10, 11].
  * `pilot/`: Mã nguồn và bộ test thí điểm (`stats_basic.py`, `test_stats_basic.py`, `run_pilot.py`).
* **Nhật ký chung:** Các mục tóm tắt của phần Flow & Pilot được ghi nối tiếp trong [`PROMPT_LOG.md`](PROMPT_LOG.md)[cite: 10, 11, 12].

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
