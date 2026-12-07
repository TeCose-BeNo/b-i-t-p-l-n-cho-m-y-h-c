# Chương 5 — Đặc tả

| Nhóm hàm | Đầu vào và đầu ra | Oracle và trường hợp biên |
|---|---|---|
| Kiểm tra lồi | Hàm vô hướng trên hộp trong ℝᵈ hoặc hàm Hessian và tập điểm. Trả kết quả kiểm tra Jensen hoặc dấu trị riêng nhỏ nhất. Dung sai cho phép 1e-10 khi so sánh Jensen. | Hàm affine, bình phương một tọa độ, toàn phương dương, tổng hàm mũ, hàm yên ngựa và âm của tổng lũy thừa bốn. |
| LP dạng chuẩn | Chi phí c, ma trận A, vế phải b. Trả x tối thiểu hóa cᵀx với Ax=b và x≥0. Biến dư biểu diễn các giới hạn dạng ≤. | Nghiệm tính tay cho sản xuất và vận tải. Kiểm tra cả tính khả thi của nghiệm và bài toán vô nghiệm. |
| GD và Newton | Hàm mục tiêu, gradient, điểm xuất phát và Hessian cho Newton. Trả quỹ đạo, số vòng lặp và trạng thái đạt ngưỡng gradient. | Nghiệm toàn phương biết trước và nghiệm logistic từ SciPy. Kiểm tra bước quá lớn và bắt đầu ngoài miền hữu hạn của hàm. |
| Nhân tử Lagrange | H đối xứng xác định dương, hạng tuyến tính q và ràng buộc Cx=d có các hàng độc lập. Trả x và λ từ hệ KKT. | Với H=I, q=0 và x₁+2x₂=5, nghiệm là (1,2), λ=−1. |
| Chiếu lên đa diện | Điểm p, các hàng của G và chặn h. Giải min ½‖x−p‖² với Gx≤h bằng CVXOPT. | Chiếu (2,2) lên tam giác x≥0, y≥0, x+y≤1 cho (½,½). |

## Bài cơ bản tự đặt

Xưởng làm hai loại sản phẩm với số lượng x,y liên tục. Một ca làm tối đa 4 đơn vị, máy chuyên dụng làm tối đa 2 đơn vị loại x. Lãi trên mỗi đơn vị lần lượt là 3 và 2. Tìm phương án tối đa hóa lãi, vẽ vùng khả thi và đổi sang dạng chuẩn bằng hai biến dư. Các đỉnh là (0,0), (2,0), (2,2), (0,4). Lãi tương ứng 0, 6, 10, 8 nên nghiệm là (2,2).

## Bài ứng dụng ML tự đặt

Huấn luyện logistic L2 với X=[(−2,0),(−1,−1),(0,−1),(0,1),(1,1),(2,0)], y=[0,0,1,0,1,1], λ=0,2 và w₀=(−2,2). Hàm mất mát là trung bình của log(1+exp(Xw))−y·Xw, cộng λ‖w‖²/2. So sánh ba lịch bước GD, mỗi lịch có và không momentum 0,5, với Newton. Đáp án đối chiếu bằng SciPy với sai số tuyệt đối 1e-6. Vẽ đường đồng mức, quỹ đạo và hàm mất mát theo vòng lặp.

Gradient và Hessian logistic được viết trực tiếp theo công thức vì repo chưa có API Chương 3. Kiểm tra Hessian dùng trị riêng NumPy, một trong các cách được đề nêu. Hai demo LP và QP dùng bộ giải được đề cho phép.
