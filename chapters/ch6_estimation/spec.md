# Chương 6 — Đặc tả

| Nhóm hàm | Đầu vào và đầu ra | Oracle và trường hợp biên |
|---|---|---|
| Đặc trưng mẫu | Mẫu thô hoặc các giá trị đại diện và tần số nguyên không âm. Trả trung bình, phương sai với mẫu số n và n−1, tần suất tương đối. Với vector mẫu, trả vector trung bình và ma trận hiệp phương sai. | NumPy với ddof tương ứng. Phương sai hiệu chỉnh cần n≥2. |
| Khoảng tin cậy | Mẫu, mức tin cậy, phía trái/phải/hai phía. Khoảng trung bình dùng chuẩn hoặc Student, tỷ lệ dùng Wilson, phương sai dùng χ² với mẫu chuẩn. | Phân vị và khoảng của SciPy. Xét số lần thành công bằng 0 hoặc n và các đầu mút mở theo miền tham số. |
| OLS | Dãy x,y hoặc ma trận thiết kế X và y. Trả hệ số đường thẳng hoặc nghiệm phương trình chuẩn. | np.polyfit và np.linalg.lstsq. Báo lỗi khi ma trận thiết kế suy biến hoặc gần suy biến. |
| MLE | Mẫu chuẩn một hoặc nhiều chiều, số đếm categorical hoặc mẫu Poisson. Trả trung bình, phương sai/hiệp phương sai, xác suất hạng mục, hoặc tốc độ Poisson. | Công thức đóng so với tối ưu log-hợp lý và SciPy. Cho phép số đếm bằng 0 ở nghiệm giải tích. Bản đối chiếu số dùng dữ liệu có nghiệm nội điểm. |
| MAP | Số thành công m trong n phép thử và α,β>0. Trả các mode Beta hậu nghiệm, hoặc tuple rỗng nếu mật độ phẳng. | Công thức mode khi hai tham số hậu nghiệm >1. Kiểm tra mode ở biên và trường hợp nhiều mode. |

## Bài cơ bản tự đặt

Sinh 20.000 mẫu kích thước 24 với seed 6. Dùng phân phối N(3,4) để kiểm tra khoảng trung bình và phương sai, cùng các mẫu Bernoulli(p=0,35) cho khoảng tỷ lệ. Đo độ phủ hai phía, cận dưới và cận trên ở mức 95%. So sánh trung bình của hai ước lượng phương sai với 4·23/24 và 4. Dùng sai số tuyệt đối 0,025 cho kiểm thử Monte Carlo, bao gồm ảnh hưởng của tính rời rạc của khoảng Wilson.

## Bài ứng dụng ML tự đặt

Hồi quy bậc hai trên x cách đều từ −2 đến 2, gồm 9 điểm, với y=[1,8; 1,0; 0,7; 0,5; 1,2; 1,3; 2,2; 3,0; 4,6]. Giả sử nhiễu Gaussian có phương sai đã biết. So sánh MLE với MAP có tiên nghiệm Gaussian tâm 0, chọn tỷ số phương sai nhiễu và tiên nghiệm bằng 2. Ma trận thiết kế là [1,x,x²]. Đối chiếu MLE bằng lstsq và MAP bằng nghiệm hệ (XᵀX+2I)w=Xᵀy. Vẽ hai đường dự đoán và kiểm tra chuẩn gradient tại nghiệm MLE.

Kho Git ban đầu trống. Bản OLS dùng hàm Gauss–Jordan có chọn pivot trong Chương 6 để có thể chạy riêng, và kiểm tra gradient OLS bằng công thức viết trực tiếp. Khi nhóm có API Chương 1 và Chương 3 thì có thể nối vào hai điểm này. Đối chiếu MLE bằng tối ưu số đã tái sử dụng GD của Chương 5 bằng cách tối thiểu hóa âm log-hợp lý.
