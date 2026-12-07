# A7. Pilot: chạy thử flow trên bài "trung bình và phương sai"

> **Lưu ý trung thực:** bản này là **bản dựng mẫu** để minh họa cách ghi chép một vòng lặp đầy đủ. Các số liệu ở mục Bước 6 và Bước 7 là **kết quả chạy thật** (xem `run_pilot.py`). Nhưng nhóm nên **tự chạy lại pilot với công cụ AI và prompt thật của nhóm**, rồi thay phần "Prompt/Kết quả AI" bằng nhật ký thật vào `PROMPT_LOG.md`. Đề bài yêu cầu minh chứng quá trình làm việc thực của nhóm, không nộp bản mẫu này nguyên xi.

Mục tiêu pilot: chứng minh flow 9 bước + 4 cổng vận hành được, kể cả vòng gỡ lỗi.

---

## Bước 1. Đặc tả (spec)

- **Hàm:** `mean(x)`, `variance(x, ddof)`.
- **Đầu vào:** `x`: vector 1 chiều `(n,)`, số thực, không NaN; `ddof ∈ {0, 1}`.
- **Đầu ra:** số thực (float).
- **Công thức:**
  - x̄ = (1/n) Σ xᵢ
  - ddof = 0: S² = (1/n) Σ (xᵢ − x̄)²
  - ddof = 1: S′² = (1/(n−1)) Σ (xᵢ − x̄)²
- **Ràng buộc:** không dùng `np.mean`, `np.var`, `np.std` trong phần tự cài; dùng vòng lặp thuần.
- **Ca biên:** n = 1 (ddof = 0 cho 0; ddof = 1 báo lỗi), mẫu rỗng, NaN/inf, mảng 2 chiều, dữ liệu có trung bình rất lớn.

## Bước 2. Oracle (viết TRƯỚC khi sinh mã)

| Oracle | Nội dung |
|---|---|
| Tính tay | x = [2, 4, 4, 4, 5, 5, 7, 9]: x̄ = 5; Σ(x−5)² = 32; S² = 4; S′² = 32/7 ≈ 4.5714 |
| Thư viện | `np.mean`, `np.var(x, ddof=0/1)` |
| Tính chất | Var(X + c) = Var(X); Var(aX) = a²·Var(X); S′² = S²·n/(n−1) |
| Ca biên | Các ca nêu ở Bước 1 |

**→ Cổng G1: đạt** (đã có spec và oracle, chưa có dòng mã AI nào).

## Bước 3. Prompt (mẫu T1)

```
Vai trò: trợ giảng lập trình toán cho ML.
Bối cảnh: tôi cài mean và variance từ đầu bằng NumPy. KHÔNG dùng np.mean, np.var, np.std.
Bài toán: x: (n,), S² = (1/n)Σ(xᵢ−x̄)², S'² = (1/(n−1))Σ(xᵢ−x̄)², tham số ddof ∈ {0,1}.
Ca biên: mẫu rỗng, n=1, NaN.
Yêu cầu: type hint, docstring nêu công thức. Chỉ viết hàm variance(x, ddof).
Trước khi viết mã nêu các bước thuật toán; sau đó đề xuất 5 test (≥2 ca biên).
```

## Bước 4. Sinh mã (lần 1, đại diện cho lỗi điển hình của AI)

AI trả về cách "một lượt" quen thuộc (`variance_naive` trong `src/stats_basic.py`):

```
Var = E[X²] − (E[X])²   →   (Σx²/n − (Σx/n)²) · n/(n−ddof)
```

Trông gọn, đúng về đại số, và **đúng trên ví dụ tính tay** (cho 4.0).

## Bước 5. Đọc – hiểu – giải thích (cổng G2)

Ghi chú tự giải thích (viết bằng lời của sinh viên): "Công thức này đúng vì Var(X) = E[X²] − (E[X])². Nhưng nó trừ hai số rất gần nhau khi trung bình lớn so với độ lệch chuẩn, nên có thể mất hết chữ số có nghĩa (triệt tiêu hệ số). Cần kiểm tra bằng dữ liệu có trung bình lớn."

→ Nhờ giải thích (mẫu T2) và đặt câu hỏi "3 chỗ dễ sai nhất" nên nghi ngờ ổn định số. **G2: đạt** (hiểu mã, và nhận ra điểm yếu).

## Bước 6. Kiểm chứng (cổng G3): **phát hiện lỗi**

Chạy bộ test (ví dụ tính tay, đối chiếu `np.var`, tính chất, ca biên) → bản lần 1 **pass** ví dụ tính tay, nhưng với dữ liệu `x = 1e9 + N(0,1)`, n = 1000, seed 42:

| Cách tính | Kết quả | Sai số tương đối so với `np.var` |
|---|---|---|
| `np.var` (oracle) | 0.97757 | – |
| **`variance_naive` (lần 1)** | **768.0** | **≈ 785 (tức sai hàng trăm lần)** |
| `variance` (Welford, lần 2) | 0.977571901 | 8.4e-9 |

→ **G3: không đạt**, chuyển sang Bước 7. (Đây là rủi ro **R3** trong `risks.md`; chú ý test chỉ có ví dụ tính tay sẽ **không bắt được** lỗi này, đó là lý do cần đủ 4 nhóm test.)

## Bước 7. Gỡ lỗi và lặp (mẫu T3)

- **Đầu vào tối thiểu:** `x = 1e9 + rng.normal(0, 1, 1000)` với `rng = np.random.default_rng(42)`.
- **Thực tế:** 768.0. **Kỳ vọng:** ≈ 0.9776 (oracle `np.var`).
- **Nguyên nhân gốc:** triệt tiêu số học (catastrophic cancellation). Σx²/n ≈ 1e18, (Σx/n)² ≈ 1e18; hai số này khác nhau ở khoảng 1e0, nhỏ hơn độ phân giải của `float64` ở độ lớn 1e18 (khoảng 128), nên hiệu bị nhiễu hoàn toàn.
- **Prompt sửa (quay lại Bước 3):** "Công thức E[X²]−(E[X])² mất chính xác khi trung bình lớn (ví dụ dữ liệu quanh 1e9). Hãy cài thuật toán ổn định (Welford hoặc hai lượt). Giải thích vì sao ổn định hơn trước khi viết mã."
- **Sửa:** dùng thuật toán Welford (`variance`), cập nhật trung bình và tổng bình phương lệch từng bước, không bao giờ trừ hai số lớn gần nhau.
- **Test hồi quy thêm:** `test_regression_large_mean_stability`, và `test_naive_formula_is_actually_wrong_here` để giữ bằng chứng.

→ Chạy lại Bước 5, 6: **G2 đạt, G3 đạt** (8/8 test pass, xem `run_pilot.py`).

## Bước 8. Tái cấu trúc và tài liệu

Thêm `_as_1d` kiểm tra đầu vào dùng chung; docstring nêu công thức, ngoại lệ; ví dụ chạy ở dưới.

```python
from stats_basic import mean, variance
x = [2, 4, 4, 4, 5, 5, 7, 9]
print(mean(x), variance(x, 0), variance(x, 1))
```

→ **G4:** đạt (xem checklist: spec ✔, oracle ✔, test 4 nhóm ✔, gỡ lỗi có test hồi quy ✔, docstring ✔).

## Bước 9. Phản tư

- **AI sai ở đâu?** Chọn công thức "gọn" đúng đại số nhưng không ổn định số học; AI không tự nhắc đến rủi ro này.
- **Điều gì bắt được lỗi?** Không phải test ví dụ tính tay mà là **test dữ liệu có trung bình lớn** do cổng G3 đòi hỏi ca biên số học, và so với oracle độc lập.
- **Bài học đưa vào flow:**
  1. Thêm quy tắc ổn định số học vào `RULES.md` mục 5 (đã có).
  2. Thêm "ca trung bình lớn" thành test bắt buộc cho mọi hàm thống kê.
  3. Test có "đột biến": cố ý để cách tính ngây thơ, xác nhận test **đỏ**.

---

## Thống kê pilot (phục vụ báo cáo C2)

| Chỉ số | Giá trị |
|---|---|
| Số prompt | 2 (T1 sinh hàm, T3 gỡ lỗi), chưa tính T2 |
| Mã đúng ngay lần đầu | Không (0/1): đúng ví dụ nhỏ, sai ổn định số |
| Loại lỗi | Lỗi số học (1) |
| Phát hiện ở bước | Bước 6 (kiểm chứng, cổng G3) |
| Kết quả cuối | 8/8 test pass; sai số tương đối so với `np.var` ≈ 8.4e-9 |

## Cách chạy lại

```bash
cd flow/pilot
python run_pilot.py
```
