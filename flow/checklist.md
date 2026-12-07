# A4. Checklist "Definition of Done"

Một hàm hoặc bài tập chỉ được coi là **xong** khi tick đủ mọi mục bắt buộc (🔴). Mục 🟡 là khuyến nghị. Mỗi mục cần có **bằng chứng** (đường dẫn file, tên test, commit).

Bản sao để điền cho từng hàm/bài: chép phần "Mẫu điền" ở cuối file vào `analysis.md` của chương.

## Nhóm 1. Đặc tả và oracle (cổng G1)

- [ ] 🔴 Có `spec.md`: đầu vào, đầu ra, ký hiệu toán, **kích thước**, ràng buộc, ca biên.
- [ ] 🔴 Đã xác định **oracle độc lập** (tính tay / công thức đóng / hàm thư viện / tính chất toán học) **trước khi** sinh mã.
- [ ] 🔴 Đề bài có dữ liệu/đầu vào cụ thể và đáp án đối chiếu được.

## Nhóm 2. Sinh mã và quy tắc (Bước 3–4)

- [ ] 🔴 Có prompt trong `prompts.md` và đã ghi vào `PROMPT_LOG.md` đúng mẫu (kể cả lần sai).
- [ ] 🔴 Có khai báo công cụ AI và phiên bản.
- [ ] 🔴 Không dùng hàm thư viện bị cấm trong phần tự cài (kiểm tra bằng `grep`/lint, xem `RULES.md` mục 3).
- [ ] 🔴 Có type hint và docstring (công thức, kích thước, ngoại lệ, độ phức tạp).
- [ ] 🔴 Commit nhỏ, thông điệp rõ ràng.

## Nhóm 3. Hiểu mã (cổng G2)

- [ ] 🔴 **Từng thành viên** giải thích được từng dòng bằng lời của mình (có ghi chú giải thích, không chép nguyên văn AI).
- [ ] 🔴 Chỉ ra được dòng mã nào ứng với công thức nào.
- [ ] 🔴 Biết kích thước mọi mảng trung gian và các giả định ngầm của hàm.

## Nhóm 4. Kiểm chứng (cổng G3)

- [ ] 🔴 `pytest` chạy bằng một lệnh và **pass toàn bộ**.
- [ ] 🔴 Có test **ví dụ tính tay**.
- [ ] 🔴 Có test **đối chiếu thư viện** (NumPy/SciPy/scikit-learn/SymPy) với dung sai `rtol`/`atol` nêu rõ.
- [ ] 🔴 Có test **tính chất toán học** (A·A⁻¹≈I, QᵀQ=I, gradient giải tích≈gradient số...).
- [ ] 🔴 Có test **ca biên**: suy biến/gần suy biến, kích thước nhỏ nhất (1×1), đầu vào không hợp lệ (phải báo lỗi đúng).
- [ ] 🔴 Test dùng seed cố định, **không** chỉ kiểm tra điều hiển nhiên.
- [ ] 🟡 Đã đánh giá sai số số học (số điều kiện, sai số tương đối) và ổn định số.
- [ ] 🟡 Đã chạy "red team" (mẫu T5) và bổ sung test từ kết quả.

## Nhóm 5. Gỡ lỗi (nếu có lỗi, Bước 7)

- [ ] 🔴 Mỗi lỗi đã ghi: đầu vào tối thiểu, kết quả thực tế, kỳ vọng, **nguyên nhân gốc**, cách sửa.
- [ ] 🔴 Có test hồi quy cho lỗi đã sửa.

## Nhóm 6. Tài liệu và hoàn thiện (cổng G4)

- [ ] 🔴 Có ví dụ chạy (README hoặc notebook), chạy lại được từ môi trường sạch.
- [ ] 🔴 `requirements.txt` đủ thư viện, ghi phiên bản.
- [ ] 🔴 Trả lời đủ các **câu hỏi phản biện** của chương trong `analysis.md`.
- [ ] 🔴 Có mục **phản tư**: AI sai ở đâu, prompt nào hiệu quả, bài học gì.
- [ ] 🟡 Có hình/đồ thị minh họa (nếu phù hợp, ví dụ sai số theo δ, quỹ đạo hội tụ).

---

## Mẫu điền (copy vào `analysis.md`)

```markdown
## Definition of Done – <tên hàm / bài tập>

| Nhóm | Hoàn thành | Bằng chứng (file / test / commit) |
|---|---|---|
| 1. Đặc tả, oracle | ☐ | |
| 2. Sinh mã, quy tắc | ☐ | |
| 3. Hiểu mã | ☐ | |
| 4. Kiểm chứng | ☐ | |
| 5. Gỡ lỗi | ☐ / không có lỗi | |
| 6. Tài liệu | ☐ | |

Người duyệt (không phải người viết hàm): ____________  Ngày: ________
```

> 💡 **Gợi ý quy trình:** người này viết hàm thì **người khác trong nhóm** là người duyệt checklist (peer review), vừa chia việc vừa tăng độ tin cậy.
