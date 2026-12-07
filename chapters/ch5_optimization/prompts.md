# Nhật ký prompt — Chương 5

Các mục kỹ thuật dưới đây ghi theo nội dung công việc và kết quả quan sát được trong phiên Codex. Phần tóm tắt chỉ dẫn kỹ thuật không phải bản chép nguyên văn của các lượt giao tiếp riêng.

## 1. Cài đặt và đối chiếu

- Yêu cầu chi tiết từ đề: “Gradient descent (bước cố định, bước giảm dần, backtracking line search) có và không có momentum; phương pháp Newton. Vẽ đường đồng mức cùng quỹ đạo hội tụ và so sánh số vòng lặp.”
- Codex triển khai ba lịch bước, Newton giảm bước và ví dụ logistic L2. Nghiệm đối chiếu được tính bằng SciPy. Nghiệm của cả bảy cấu hình khớp với nghiệm tham chiếu trong dung sai 1e-6.

## 2. Sửa lỗi Armijo

- Chỉ dẫn kỹ thuật tóm tắt: kiểm tra backtracking khi điểm ban đầu nằm ngoài miền của −log(x)+x. Từ x=−1, hàm mục tiêu trả +∞ và test yêu cầu báo lỗi vì điều kiện Armijo thiếu giả thiết hữu hạn.
- Kết quả AI chưa tốt: mã đầu so sánh giá trị ứng viên với một cận +∞. Pytest báo `DID NOT RAISE ValueError`.
- Chỉnh sửa: kiểm tra giá trị hàm tại điểm hiện tại bằng isfinite trước khi tìm bước.
- Kiểm chứng: test biên qua cùng với các test đối chiếu SciPy. Bài học là phải ghi cả miền hợp lệ của hàm mục tiêu khi đặc tả line search.
