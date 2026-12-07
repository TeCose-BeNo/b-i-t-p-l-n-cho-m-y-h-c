# Chương 5 — Phân tích

Kiểm tra Jensen trên các cặp điểm ngẫu nhiên tìm được phản ví dụ cho hàm yên ngựa và âm của tổng lũy thừa bốn. Hàm affine và hàm bình phương một trục có Hessian bán xác định dương. Hai hàm còn lại có Hessian xác định dương tại các điểm kiểm tra. Để suy ra tính lồi từ đạo hàm bậc hai, điều kiện Hessian phải đúng trên toàn miền lồi. Muốn kết luận lồi chặt cũng có thể dùng định nghĩa, vì Hessian xác định dương là điều kiện đủ.

Với bài nhà xuất bản, chi phí nhỏ nhất vào A là 50 nghìn/cuốn và vào B là 40 nghìn/cuốn. Hai tuyến rẻ nhất còn đủ sức chứa nên cận dưới 800·50+600·40=64.000 nghìn đồng đạt được. Mỗi kho dư 200 cuốn. Vận tải mở cho phép tổng cung và cầu khác nhau, có thể mô hình bằng biến dư hoặc một điểm giả phù hợp với ý nghĩa chi phí của phần dư. Bài sản xuất cho lãi 10 ở đỉnh (2,2). Nghiệm nhân tử Lagrange là (1,2), λ=−1. Hình chiếu lên đa diện trùng với nghiệm hình học (0,5; 0,5).

Bài logistic dùng L2 nên Hessian có dạng XᵀDX/n + λI với D không âm và λ>0. Hàm mất mát được tính bằng logaddexp để giữ ổn định khi trị tuyệt đối của logit lớn. Nghiệm đối chiếu là (0,960593; −0,210939).

| Phương pháp | Không momentum | Momentum 0,5 |
|---|---:|---:|
| GD bước cố định | 44 | 47 |
| GD bước giảm dần | 681 | 135 |
| GD backtracking | 44 | 38 |
| Newton có giảm bước | 5 | — |

Bước cố định 20 chưa đạt chuẩn gradient sau 100 vòng. Với backtracking, điều kiện Armijo giả định hàm hữu hạn tại điểm hiện tại và hướng tìm kiếm là hướng giảm. Kiểm thử đã bắt trường hợp điểm ngoài miền khiến phép so sánh với vô cực mất ý nghĩa.

**Câu hỏi phản biện.** Nếu một cực tiểu địa phương của hàm lồi có giá trị lớn hơn một điểm khác thì trên đoạn nối hai điểm sẽ có điểm gần cực tiểu hơn và có giá trị nhỏ hơn, dẫn đến mâu thuẫn. Newton dùng thông tin độ cong nên cần ít vòng trong ví dụ này. Mỗi vòng phải lập và giải hệ Hessian, thường tốn O(d³) cho hệ đặc kích thước d. Việc chọn biến dư hay điểm giả trong vận tải mở cần phản ánh chi phí lưu kho hoặc xử lý thiếu hàng.
