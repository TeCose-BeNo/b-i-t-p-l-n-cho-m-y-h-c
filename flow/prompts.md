## 1. Nhật ký Phần A (Flow)
## [A-01] Đọc và hiểu đề bài
 Mục tiêu: để AI đọc file đề `.docx` và xác nhận đã nắm nội dung.
Prompt (kèm file đề tải lên): "hiểu tài liệu này chứ"
Kết quả AI: đọc toàn bộ file bằng `extract-text`; tóm tắt cấu trúc đề (Phần A/B/C, trọng số 20/60/20), nguyên tắc cốt lõi, quy định chung, quy định trừ điểm, sản phẩm nộp.
Kiểm chứng: AI đối chiếu bản tóm tắt với nội dung file vừa đọc. Người duyệt đọc lại đề để xác nhận: ☐
Đúng ngay lần đầu? Có (chưa phát hiện sai lệch với đề; chờ xác nhận)
Phát hiện ở bước nào của flow: không có lỗi
Bài học: để AI đọc file thật thay vì suy đoán từ tên file.
## [A-02] Tổng hợp quy định và nhiệm vụ
Mục tiêu: có bản tổng hợp quy định và nhiệm vụ của cả đề.
Prompt: "các thứ và quy định cũng như là nhiệm vụ cần làm"
Kết quả AI: bản tổng hợp gồm quy định bắt buộc, bảng mức trừ điểm, nhiệm vụ Phần A (A1–A7), bảng 6 chương, Phần C, sản phẩm nộp, mốc tiến độ 8 tuần.
Kiểm chứng: đối chiếu từng mục với đề. Người duyệt: ☐
Đúng ngay lần đầu? Có (chưa phát hiện sai lệch; chờ xác nhận)
Phát hiện ở bước nào của flow: không có lỗi
Bài học: prompt ngắn vẫn cho kết quả dùng được khi AI đã có ngữ cảnh là file đề ở A-01.
## [A-03] Tạo toàn bộ Phần A (flow, rules, template, checklist, risks, pilot)
Mục tiêu: sinh các file trong thư mục `flow/` theo ảnh cây thư mục đề bài.
Prompt (kèm ảnh chụp cây thư mục `flow/`): "ok phần của tôi  là phần flow và đây là những yêu cầu của nó hãy làm giúp tôi"
Kết quả AI: `flow.png`, `flow.mmd`, `flow.dot`, `RULES.md`, `prompt\_templates.md`, `checklist.md`, `risks.md` (12 rủi ro), cùng các file bổ sung `flow\_explained.md` (A1), `repo\_structure.md` (A5), `pilot/` (A7: mã, test, `pilot.md`).
Kiểm chứng đã làm:
xem lại ảnh sơ đồ sau khi vẽ;
chạy test pilot: 8/8 pass bằng bộ chạy dự phòng `run\_pilot.py`;
tái hiện lỗi số học của công thức `E\[X²] − (E\[X])²`: kết quả 768.0 so với 0.97757 của `np.var`; bản Welford sai số tương đối 8.4e-9.
Đúng ngay lần đầu? Không. Về sau phát hiện các lỗi ở `risks.md` (xem A-06):
R7 quét sai đường dẫn (`src/` trong khi chữ nói `mlmath/`);
R7 dùng regex bỏ lọt `A@B`;
R2 ghi "assert/raise", mâu thuẫn với `RULES.md` mục 2 (cấm `assert` để kiểm tra đầu vào).
Sự cố công cụ trong lúc làm (không phải lỗi toán):
lệnh tạo nhiều file bằng heredoc bị lỗi một lần, phải tạo lại từng file;
Mermaid CLI không chạy được (thiếu trình duyệt), nên PNG xuất bằng Graphviz;
không cài được `pytest` (không có mạng), nên chạy bằng bộ dự phòng.
Lưu ý trung thực: phần "lần 1 của AI" trong `pilot/pilot.md` là bản dựng mẫu để minh họa vòng lặp, không phải nhật ký thật. Nhóm cần chạy lại pilot với prompt thật.
Phát hiện ở bước nào của flow: các lỗi R2/R7 do người dùng duyệt ở Bước 5 (đọc hiểu) và phát hiện sau.
Nguyên nhân lỗi: regex chỉ bắt `@` có khoảng trắng hai bên; đường dẫn quét viết cứng `src` trong khi tài liệu mô tả `mlmath/`; R2 và `RULES.md` được viết riêng nên không kiểm tra chéo.
Prompt sửa lỗi: xem A-06 (nguyên văn).
Kết quả cuối: `risks.md` đã sửa ở A-06; R2 dùng `raise ValueError`, R7 quét `ast` đúng thư mục và bắt được `A@B` (đã thử trên repo giả).
Bài học: đường dẫn trong mã kiểm tra phải đối chiếu với `repo\_structure.md`; các file trong cùng bộ tài liệu phải kiểm tra chéo để không mâu thuẫn nhau.
## [A-04] Giải thích thứ tự bước và cổng ngay cạnh sơ đồ
Mục tiêu: thêm đoạn giải thích ngắn cạnh sơ đồ flow.
Prompt (kèm `flow.png`):
> giải thích lý do đứng sau/trước của từng bước viết thêm một đoạn giải thích ngắn ngay bên cạnh/dưới sơ đồ  tập trung vào 3 ý
  > Lý do thứ tự bước: Làm Đặc tả + Oracle trước Prompt + Sinh mã để có thước đo đúng/sai khách quan trước khi AI viết code; làm Đọc–hiểu trước khi chốt/mở rộng để tránh "mù code"; làm Kiểm chứng trước Tài liệu để không viết mô tả cho code sai; làm Phản tư cuối vòng để cập nhật `RULES.md`/`spec` cho lần sau.
  > Cổng không được bỏ qua: Nhấn mạnh Cổng 1 (không có spec \& oracle thì dễ prompt lan man, AI tự bịa), Cổng 2 (không hiểu mã thì vi phạm nguyên tắc cốt lõi và rớt vấn đáp), và Cổng 3 (không qua kiểm chứng độc lập thì dễ dính lỗi số học/sai công thức)
Kết quả AI: `flow\_with\_explanation.png` (sơ đồ + khung giải thích bên phải) và mục 6 trong `flow\_explained.md`.
Kiểm chứng đã làm: xem lại ảnh ghép sau khi tạo, kiểm tra chữ không bị cắt.
Đúng ngay lần đầu? Có (chờ xác nhận). Ghi chú: yêu cầu nói "3 ý" nhưng nội dung gồm 2 khối (thứ tự, ba cổng); AI giữ đúng nội dung và nêu rõ chỗ này trong câu trả lời.
Phát hiện ở bước nào của flow: không có lỗi
Bài học: khi yêu cầu có số lượng ý không khớp nội dung, nêu rõ cách hiểu thay vì tự thêm ý.
## [A-05] Cập nhật RULES.md theo 3 ý
Mục tiêu: sửa đúng 3 chỗ trong `RULES.md`, giữ nguyên các phần còn lại.
Prompt: "Hãy cập nhật `RULES.md` theo 3 ý sau: (1) ở mục 2, dùng `lam` thay `lambda` và ghi chú thống nhất với ký hiệu $\lambda$ trong docstring; (2) ở mục 3, cho phép dùng toán tử/hàm ma trận chuẩn khi đề chương cho phép sau khi đã tự cài ở Chương 1; (3) ở mục 4, nêu rõ ca biên mảng rỗng và `NaN` cần bám theo quy định raise/xử lý trong `spec.md`. Giữ nguyên cấu trúc và các phần còn lại của `RULES.md`"
Kết quả AI: thêm 1 gạch đầu dòng ở mục 2; thêm đoạn "Ngoại lệ có điều kiện (sau Chương 1)" với 3 điều kiện kèm theo ở mục 3; thêm 2 gạch con dưới ca biên (d) ở mục 4.
Kiểm chứng đã làm: thay thế bằng mã có kiểm tra chuỗi gốc tồn tại trước khi sửa; in lại các đoạn đã sửa để đối chiếu.
Đúng ngay lần đầu? Có (chờ xác nhận)
Điểm cần người duyệt: ngoại lệ ở mục 3 là quy định do nhóm đặt, không có sẵn trong đề; cần xác nhận với giảng viên. Hậu tố `lam\_reg`/`lam\_eig` và 3 điều kiện kèm theo do AI thêm, người duyệt quyết định giữ hay bỏ: ☐
Phát hiện ở bước nào của flow: không có lỗi
Bài học: ghi rõ phần AI tự thêm so với yêu cầu gốc để người duyệt cân nhắc.
## [A-06] Sửa R2 và R7 trong risks.md
Mục tiêu: R2 ưu tiên `raise ValueError`; R7 sửa đường dẫn quét và bắt được `A@B`.
Prompt (người dùng gửi hai lần, lần đầu chưa có chữ "sửa" và chưa được xử lý; bản sau là bản được dùng):
> sửa Ở `R2`, ưu tiên `raise ValueError` để kiểm tra shape đầu vào thay vì dùng `assert` 
  > và Ở `R7`, kiểm tra lại đường dẫn thư mục mã tự cài cho khớp cấu trúc repo thực tế (`src/` hoặc `mlmath/`) và bắt cả trường hợp viết `A@B` không có khoảng trắng hai bên cho file risk
Kết quả AI: R2 có ví dụ `raise ValueError` và lý do không dùng `assert`; R7 viết lại bằng quét `ast` (bắt `ast.MatMult`) trên `mlmath/` và `chapters/\*/src/`, có test chống "xanh giả" (`test\_scan\_dirs\_exist`) và biến `ALLOWED` cho ngoại lệ sau Chương 1.
Kiểm chứng đã làm: chạy bộ quét trên một repo giả gồm file đúng và file vi phạm. Bắt được `A@B`, `A @ B`, `A@(B+B)`, `np.linalg.inv`, `from scipy.linalg import ...`, `A.dot(B)`. Không báo nhầm decorator, comment hay chuỗi chứa `@`. Khối mã trong `risks.md` được kiểm tra cú pháp bằng `ast.parse`.
Chưa kiểm chứng: chưa chạy bằng `pytest` thật (môi trường không cài được); cần chạy khi có repo thật: ☐
Đúng ngay lần đầu? Có (bản sửa đúng yêu cầu; lỗi gốc nằm ở A-03)
Phát hiện ở bước nào của flow: lỗi gốc do người dùng duyệt (Bước 5); bản sửa được kiểm bằng Bước 6.
Nguyên nhân lỗi gốc: regex yêu cầu khoảng trắng hai bên `@`; đường dẫn quét viết cứng `src` trong khi tài liệu mô tả `mlmath/`.
Bài học: dùng phân tích cú pháp (`ast`) thay cho regex để bắt cú pháp; luôn kiểm thử bộ quét trên cả mẫu đúng lẫn mẫu sai.
## [A-07] Xuất file và gỡ comment (lần 1)
Mục tiêu: xuất các file cần nộp và gỡ comment trong từng file.
Prompt (kèm ảnh danh sách file; người dùng gửi hai lần, lần đầu ghi "4 file", lần sau sửa thành "5 cái"):
> tôi chỉ cần 5 cái  này hãy export ra file (hãy gở bỏ tất cả command có trong từng cái)
Kết quả AI: thư mục `export/` gồm `RULES.md`, `checklist.md`, `prompt\_templates.md`, `risks.md`, `flow\_with\_explanation.png` và `flow\_5files.zip`. AI giả định "command" nghĩa là "comment" và nêu rõ giả định đó. Chỉ `risks.md` có comment (6 chỗ trong khối mã Python).
Kiểm chứng đã làm: `diff` với bản gốc, chỉ khác đúng các dòng comment; 3 file còn lại giống bản gốc từng byte; khối mã còn lại được `ast.parse` thành công.
Đúng ngay lần đầu? Không. AI không đưa thư mục `pilot/` vào bản xuất vì hiểu "5 cái" là 5 file, trong khi người dùng muốn có cả `pilot`.
Phát hiện ở bước nào của flow: người dùng phát hiện khi nhận kết quả (xem A-09).
Nguyên nhân: hiểu sai phạm vi yêu cầu (ảnh có 5 file và 1 thư mục).
Prompt sửa lỗi: "thiếu pilot rồi" (xem A-09).
Kết quả cuối: `flow\_export.zip` gồm 9 file, có đủ `pilot/`; chạy lại pilot 8/8 test pass.
Bài học: khi số lượng người dùng nói không khớp ảnh, hỏi lại hoặc xuất cả mục nghi vấn.
## [A-08] Làm rõ mục đích gỡ comment
Mục tiêu: người dùng làm rõ rằng chỉ gỡ comment và không đổi cấu trúc.
Prompt: "gỡ comment (nhằm mục đích chống AI) thôi đừng đụng gì tới cấu trúc như cũ"
Kết quả AI: xác nhận bản xuất trước đã đúng yêu cầu; không thay đổi file. AI nói rõ: gỡ comment không đảm bảo qua công cụ phát hiện AI, và đề bài yêu cầu khai báo dùng AI cùng prompt log.
Kiểm chứng: dựa vào kết quả `diff` đã chạy ở A-07.
Đúng ngay lần đầu? Có (chờ xác nhận)
Phát hiện ở bước nào của flow: không có lỗi
Bài học: prompt log này phải ghi trung thực các prompt, kể cả prompt A-08; đề bài coi việc giấu hoặc không khai báo prompt log là vi phạm.
## [A-09] Bổ sung pilot vào bản xuất
Mục tiêu: sửa lỗi thiếu `pilot` ở A-07.
Prompt: "thiếu pilot rồi"
Kết quả AI: thêm `export/pilot/` (`pilot.md`, `run\_pilot.py`, `src/stats\_basic.py`, `tests/test\_stats\_basic.py`), gỡ comment ở các file Python và các khối mã trong `pilot.md`; tạo `flow\_export.zip` (9 file) thay cho `flow\_5files.zip`.
Kiểm chứng đã làm: chạy lại `run\_pilot.py` trên bản đã gỡ comment, 8/8 test pass; kiểm tra không còn dấu `#` trong các file `.py`; `diff` của `pilot.md` chỉ khác ở 2 chỗ comment trong khối mã.
Lưu ý: gỡ comment làm mất dòng `PYTHONPATH=src pytest tests -v` (nằm trong comment) ở mục "Cách chạy lại": ☐ người duyệt quyết định có thêm lại không.
Đúng ngay lần đầu? Có (chờ xác nhận)
Phát hiện ở bước nào của flow: Bước 6 (chạy lại test)
Bài học: sau khi sửa phải chạy lại test của bản đã sửa, vì gỡ comment cũng có thể làm hỏng mã.
## [A-10] Tạo PROMPT_LOG.md
Mục tiêu: tạo file nhật ký prompt theo yêu cầu của đề.
Prompt: "tạo cho tôi một file prompt_log theo yêu cầu của tài liệu này"
Kết quả AI: file này. Dùng cấu trúc mẫu mục 9.1 của đề, bổ sung các trường từ `prompt\_templates.md` (đúng ngay lần đầu, bước phát hiện), chỉ ghi các prompt đã thực sự xảy ra, để trống các ô cần người duyệt.
Kiểm chứng: người duyệt đối chiếu từng mục với lịch sử chat: ☐
Đúng ngay lần đầu? Chưa đánh giá
Bài học: nhật ký chỉ có giá trị khi chép nguyên văn và không thêm bớt.

