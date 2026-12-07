# A3. Mẫu prompt (Prompt Templates)

Cách dùng: copy mẫu, thay phần trong `[...]`, dán **cùng với `RULES.md`** ở đầu phiên. Sau mỗi lượt có ý nghĩa, ghi vào `PROMPT_LOG.md` (mẫu ở cuối file này).

---

## T1. Sinh hàm mới

```
Vai trò: trợ giảng lập trình toán cho ML.

Bối cảnh: tôi đang cài đặt [tên phương pháp] từ đầu bằng NumPy cho Chương [n].
KHÔNG được dùng: [np.linalg.inv, np.dot, @, ...]. Các hàm đã có trong mlmath/: [danh sách].

Bài toán:
- Công thức: [công thức toán]
- Ký hiệu và kích thước: [A: (n, n), b: (n,), ...]
- Đầu vào / đầu ra: [mô tả]
- Ca biên cần xử lý: [ma trận suy biến, pivot = 0, n = 1, ...]

Yêu cầu:
- Python 3.10+, type hint, docstring nêu công thức, tham số kèm kích thước, ngoại lệ, độ phức tạp.
- Chỉ viết MỘT hàm: [tên_hàm(...)].

Trước khi viết mã: nêu các bước thuật toán và các giả định.
Sau khi viết mã: đề xuất 5 test case (ít nhất 2 ca biên) và nêu oracle độc lập để đối chiếu.
Nếu không chắc về điểm nào, hãy nói rõ thay vì đoán.
```

**Khi nào dùng:** Bước 3 và 4 của flow. **Điều kiện:** đã qua G1 (có spec và oracle).

---

## T2. Giải thích mã (phục vụ Bước 5, cổng G2)

```
Dưới đây là mã tôi nhận được cho hàm [tên_hàm], thực hiện [công thức/thuật toán]:

[dán mã]

Hãy:
1. Giải thích TỪNG DÒNG, chỉ rõ dòng nào ứng với bước/công thức toán nào.
2. Nêu kích thước của mọi mảng trung gian.
3. Chỉ ra 3 chỗ dễ sai nhất (chiều ma trận, dấu, chỉ số, ổn định số) và tại sao.
4. Mã có dùng giả định ngầm nào chưa được kiểm tra không (ví dụ ma trận vuông, khả nghịch)?
5. Hỏi lại tôi 2 câu để kiểm tra tôi đã hiểu mã chưa.

Sau đó tôi sẽ tự giải thích lại bằng lời của mình; hãy chỉ ra chỗ tôi hiểu sai.
```

**Khi nào dùng:** Bước 5. Sinh viên phải **tự viết lại** lời giải thích vào ghi chú, không chép nguyên từ AI.

---

## T3. Gỡ lỗi (Bước 7)

```
Hàm [tên_hàm] cho kết quả sai.

Đầu vào TỐI THIỂU tái hiện lỗi:
[mã/ma trận nhỏ nhất gây lỗi]

Kết quả thực tế: [in ra / traceback đầy đủ]
Kết quả kỳ vọng: [giá trị đúng] (lấy từ oracle: [tính tay / numpy / tính chất toán học])
Mã hiện tại: [dán mã]

Yêu cầu:
1. Trước hết chẩn đoán NGUYÊN NHÂN GỐC (không sửa vội), giải thích vì sao lỗi xảy ra.
2. Nêu giả thuyết khác nếu có và cách phân biệt chúng.
3. Rồi mới đề xuất bản sửa nhỏ nhất.
4. Đề xuất một test hồi quy (regression test) để lỗi này không quay lại.
```

**Khi nào dùng:** Bước 7. Ghi nguyên nhân gốc vào nhật ký lỗi.

---

## T4. Tối ưu / tái cấu trúc (Bước 8)

```
Hàm [tên_hàm] sau đã pass toàn bộ test (đính kèm test):

[dán mã]

Hãy tái cấu trúc để [dễ đọc hơn / nhanh hơn / ổn định số hơn] với các ràng buộc:
- Giữ nguyên chữ ký hàm và hành vi (mọi test hiện có vẫn pass).
- Vẫn tuân thủ danh sách thư viện bị cấm trong RULES.md.
- Giải thích từng thay đổi và đánh đổi (độ phức tạp, độ chính xác).
Không thay đổi nhiều hơn một việc mỗi lần. Chạy lại test sau mỗi thay đổi.
```

**Khi nào dùng:** Bước 8, chỉ sau khi qua G3.

---

## T5 (bổ sung). Phản biện mã / "red team"

```
Hãy đóng vai người phản biện khó tính. Với hàm [tên_hàm] và bộ test hiện tại:
1. Liệt kê 5 đầu vào có thể làm hàm sai hoặc sinh lỗi số học mà test hiện tại KHÔNG bắt được.
2. Test nào hiện có thực chất chỉ kiểm tra điều hiển nhiên?
3. Đề xuất property-based test (tính chất toán học luôn đúng).
```

## T6 (bổ sung). Sinh test từ oracle (khi đã có oracle, trước khi có mã)

```
Cho spec sau: [dán spec]. Chưa có mã cài đặt.
Hãy viết bộ test pytest dùng oracle độc lập [numpy/scipy/tính tay], gồm: ví dụ tính tay, đối chiếu thư viện,
tính chất toán học, ca biên. Giải thích vì sao oracle đó đáng tin.
```

---

## Mẫu một mục trong `PROMPT_LOG.md`

```markdown
### [Ch<số>-<thứ tự>] <Tiêu đề ngắn>
- Mục tiêu: <hàm/việc cần làm>
- Công cụ / phiên bản AI: <ví dụ Claude Sonnet 5.5, ngày>
- Mẫu prompt dùng: <T1/T2/T3/T4/T5/T6>
- Prompt: "..."
- Kết quả AI: (tóm tắt / đoạn mã)
- Kiểm chứng: <test/oracle nào, kết quả>
- Đúng ngay lần đầu? <Có/Không>
- Nguyên nhân lỗi (nếu có): ...
- Phát hiện ở bước nào của flow: <5/6/...>
- Prompt sửa lỗi: "..."
- Kết quả cuối: ...
- Bài học: ...
```

> Các trường "Đúng ngay lần đầu?" và "Phát hiện ở bước nào" giúp thống kê nhanh cho báo cáo phản tư C2 (tỷ lệ mã đúng lần đầu, số lỗi theo loại, bước phát hiện).
