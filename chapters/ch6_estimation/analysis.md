# Chương 6 — Phân tích

Với mẫu chuẩn phương sai 4 và n=24, trung bình hai ước lượng trên 20.000 lượt là 3,8398 (chia n) và 4,0068 (chia n−1), gần các giá trị lý thuyết 3,8333 và 4. Do phải ước lượng trung bình từ dữ liệu, tổng bình phương độ lệch quanh trung bình mẫu có kỳ vọng (n−1)σ². Vì vậy MLE của phương sai chuẩn chia n và có độ chệch −σ²/n. Phương sai hiệu chỉnh chia n−1.

| Khoảng 95% | Hai phía | Cận dưới | Cận trên |
|---|---:|---:|---:|
| Trung bình, biết σ | 95,08% | 95,03% | 95,05% |
| Trung bình, chưa biết σ | 95,00% | 95,08% | 95,09% |
| Phương sai | 95,31% | 95,00% | 95,34% |
| Tỷ lệ Wilson | 94,39% | 95,59% | 95,81% |

Khoảng χ² dựa vào giả định mẫu chuẩn. Độ phủ Wilson còn phụ thuộc n và p vì số thành công rời rạc. Các mức trên là kết quả mô phỏng tại một bộ tham số cụ thể.

Hồi quy bậc hai cho w_MLE=(0,87749; 0,70000; 0,56017) và w_MAP=(0,65066; 0,61765; 0,60952). Với nhiễu Gaussian, cực đại hợp lý theo w tương đương cực tiểu tổng sai số bình phương. Tiên nghiệm Gaussian bổ sung hình phạt L2. Chuẩn gradient OLS tại nghiệm khoảng 6,1×10⁻¹⁵. Phương trình chuẩn phù hợp để minh họa, nhưng làm số điều kiện bình phương nên cần bắt ma trận suy biến và đối chiếu với lstsq.

Đối chiếu số của MLE Gaussian dùng ma trận precision dương xác định. Dữ liệu một chiều được biểu diễn dưới dạng n hàng và một cột. MLE số và công thức đóng cho chuẩn, categorical và Poisson khớp trong dung sai 10⁻⁶ trên các mẫu kiểm tra.

**Câu hỏi phản biện.** MLE cực đại hàm hợp lý, còn MAP cực đại mật độ hậu nghiệm. Tiên nghiệm đều Beta(1,1) cho cùng mode với MLE của Bernoulli. Beta là tiên nghiệm liên hợp vì hậu nghiệm vẫn là Beta, với hai tham số tăng theo số lần thành công và thất bại. Beta(3,3) đưa 4/5 từ 0,8 về MAP 0,6667, nhưng với 400/500 thì MAP là 0,7976. Khi một tham số hậu nghiệm không lớn hơn 1, phải xét biên thay vì áp dụng công thức mode nội điểm.
