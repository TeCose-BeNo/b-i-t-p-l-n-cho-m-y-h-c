# Nhật ký prompt — Chương 6

Các mục kỹ thuật dưới đây ghi theo nội dung công việc và kết quả quan sát được trong phiên Codex. Phần tóm tắt chỉ dẫn kỹ thuật không phải bản chép nguyên văn của các lượt giao tiếp riêng.

## 1. Cài đặt và đối chiếu

- Yêu cầu chi tiết từ đề: “MLE: suy ra công thức và cài đặt cho phân phối chuẩn 1 chiều […], chuẩn nhiều chiều […], phân phối categorical […] và một phân phối trong {nhị thức, Poisson, mũ}. Kiểm tra bằng cực đại hóa log-hợp lý bằng số (gradient ascent của Chương 5).”
- Codex chọn Poisson và tái dùng gradient descent để tối thiểu hóa âm log-hợp lý. Nghiệm số khớp với nghiệm giải tích trên các mẫu đầu vào trong dung sai 1e-6.

## 2. Sửa lỗi kích thước mẫu Gaussian

- Chỉ dẫn kỹ thuật tóm tắt: truyền mẫu một chiều [0,1,2,3,4] vào hàm tối ưu MLE và kiểm chứng bằng trung bình 2, phương sai 2.
- Kết quả AI chưa tốt: bản đầu dùng atleast_2d, tạo một hàng có năm cột thay vì năm quan sát của một biến. Pytest báo hàm tối ưu Gaussian không hội tụ.
- Chỉnh sửa: chuyển vector thành cột và báo lỗi khi số mẫu hoặc hạng dữ liệu không đủ để ước lượng Gaussian không suy biến.
- Kiểm chứng: test một chiều và hai chiều chạy qua. Bài học là cần mô tả trục quan sát ngay từ đặc tả và kiểm tra cả kiểu đầu vào 1D lẫn 2D.
