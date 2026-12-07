# A6. Danh mục rủi ro khi vibe coding trong toán/ML

Mỗi rủi ro gồm: **biểu hiện**, **ví dụ cụ thể**, **cách phát hiện** (bước nào của flow), **cách phòng ngừa**. Cột "Chương" cho biết nơi rủi ro dễ xuất hiện nhất.

## Bảng tổng hợp

| # | Rủi ro | Chương | Phát hiện ở | Mức độ |
|---|---|---|---|---|
| R1 | Sai công thức đạo hàm / sai dấu / thiếu hệ số | 3, 5, 6 | Bước 6 (gradient check) | Cao |
| R2 | Nhầm chiều ma trận, broadcasting ngầm | 1, 2, 3 | Bước 5, 6 | Cao |
| R3 | Bỏ qua ổn định số học | 1, 4, 5, 6 | Bước 6 (ca biên, ca gần suy biến) | Cao |
| R4 | "Tự bịa" API / tham số thư viện | Mọi chương | Bước 4–5, khi chạy | Trung bình |
| R5 | Test tự sinh chỉ kiểm tra điều hiển nhiên (test "cho có") | Mọi chương | Bước 2, G3 | Cao |
| R6 | Rò rỉ dữ liệu khi ước lượng / đánh giá | 4, 6, C1 | Bước 5, 6 | Cao |
| R7 | Lén dùng hàm thư viện bị cấm trong phần tự cài | 1, 2, 3 | Bước 5 (quét tĩnh AST) | Trung bình |
| R8 | Nhầm quy ước (đạo hàm dạng cột/hàng, P(B→S) vs P(S→B), ddof, P(A\|B) vs P(B\|A)) | 2, 3, 4, 6 | Bước 2, 5 | Cao |
| R9 | Không xử lý ca biên (pivot = 0, ma trận suy biến, n = 1, mẫu rỗng) | 1, 2, 5 | Bước 6 | Trung bình |
| R10 | Mù quáng tin AI vì mã "trông hợp lý" (automation bias), không hiểu mã | Mọi chương | G2 | Cao |
| R11 | Kết quả ngẫu nhiên không tái lập (thiếu seed), mô phỏng quá ít mẫu | 4, 6 | Bước 6 | Trung bình |
| R12 | AI "tự tin sai" về lý thuyết (khẳng định sai tính chất, ví dụ: hiệp phương sai 0 ⇒ độc lập) | 4, 5, 6 | Bước 5, phản biện | Trung bình |

---

## Chi tiết từng rủi ro

### R1. Sai công thức đạo hàm
- **Biểu hiện:** gradient sai dấu, thiếu chia cho n, thiếu hệ số 2, nhầm Aᵀ với A.
- **Ví dụ:** `grad_logistic` quên chia cho n, làm sai số tương đối với gradient số lên 3e-2 (đúng như mẫu trong đề, mục 9.1).
- **Phát hiện:** gradient checking (sai phân trung tâm), đối chiếu SymPy.
- **Phòng ngừa:** (1) bắt AI **viết công thức đạo hàm ra trước khi viết mã**; (2) mọi hàm gradient bắt buộc có test so với `numerical_gradient` (sai số tương đối < 1e-6); (3) tự suy ra đạo hàm bằng tay cho ít nhất một trường hợp nhỏ.

### R2. Nhầm chiều ma trận, broadcasting ngầm
- **Biểu hiện:** `(n,)` bị coi như `(n,1)` hoặc `(1,n)`; phép trừ `X - mu` broadcast sai; kết quả ra ma trận `(n,n)` thay vì vector.
- **Phát hiện:** test với ma trận **không vuông** và các kích thước khác nhau (n ≠ d); kiểm tra `shape` trong test.
- **Phòng ngừa:** ghi kích thước trong docstring và comment; **ưu tiên `raise ValueError` có thông điệp rõ để kiểm tra shape đầu vào**, không dùng `assert` (vì `assert` bị bỏ qua khi chạy `python -O` và không phải cách báo lỗi đầu vào đúng chuẩn; khớp `RULES.md` mục 2); luôn thử `n ≠ d`; tránh test chỉ với ma trận vuông 2×2.
  ```python
  if A.ndim != 2 or A.shape[0] != A.shape[1]:
      raise ValueError(f"Cần ma trận vuông, nhận shape={A.shape}")
  if b.shape != (A.shape[0],):
      raise ValueError(f"b phải có shape ({A.shape[0]},), nhận {b.shape}")
  ```
  Test tương ứng dùng `pytest.raises(ValueError)` cho từng đầu vào sai shape. `assert` chỉ dùng **trong `tests/`** để kiểm tra kết quả.

### R3. Bỏ qua ổn định số học
- **Biểu hiện:** dùng `E[X²] − (E[X])²` cho phương sai, `exp` tràn số khi softmax, chọn pivot 0 hoặc rất nhỏ trong Gauss–Jordan, tính `n!` trực tiếp.
- **Ví dụ thực tế đã tái hiện ở pilot (`pilot/`):** phương sai bằng công thức ngây thơ cho kết quả sai nghiêm trọng khi dữ liệu có trung bình lớn.
- **Phát hiện:** test dữ liệu có trung bình lớn, ma trận gần suy biến (ví dụ Hilbert, số điều kiện lớn), giá trị cực lớn/cực nhỏ.
- **Phòng ngừa:** quy tắc mục 5 của `RULES.md` (Welford/hai lượt, log-sum-exp, log-gamma, pivot từng phần); đo sai số tương đối so với oracle.

### R4. "Tự bịa" API / tham số thư viện
- **Biểu hiện:** gọi hàm không tồn tại, sai tên tham số, sai giá trị mặc định (ví dụ `ddof`, chiều trả về của `eigh`, thứ tự trị riêng).
- **Phát hiện:** chạy mã ngay; đọc tài liệu chính thức (`help(...)`, docs.scipy.org).
- **Phòng ngừa:** cho phép AI nói "tôi không chắc" (RULES mục 1.4); với mọi hàm thư viện dùng làm oracle, tự đọc tài liệu và ghi chú hành vi mặc định; không tin mô tả API chưa kiểm chứng.

### R5. Test "cho có" (test tự sinh chỉ kiểm tra điều hiển nhiên)
- **Biểu hiện:** test chỉ so hàm với chính nó, `assert result is not None`, hoặc oracle được suy ra từ chính mã AI vừa viết.
- **Hệ quả:** test luôn xanh nhưng mã vẫn sai; bị trừ 1 điểm/chương theo đề.
- **Phát hiện:** cổng G3 yêu cầu oracle **độc lập**; chạy "red team" (mẫu prompt T5); thử **đột biến** (cố ý sửa mã sai một chỗ, xem test có đỏ không).
- **Phòng ngừa:** viết oracle **trước** khi sinh mã (Bước 2); mỗi hàm đủ 4 nhóm test (tính tay, thư viện, tính chất toán học, ca biên).

### R6. Rò rỉ dữ liệu (data leakage)
- **Biểu hiện:** chuẩn hóa/PCA/ước lượng tham số trên toàn bộ dữ liệu trước khi tách train/test; dùng thông tin của tập kiểm tra khi ước lượng.
- **Phát hiện:** đọc mã ở Bước 5, hỏi "thống kê này tính từ tập nào?"; so kết quả khi tách đúng và sai.
- **Phòng ngừa:** quy tắc: mọi thống kê (trung bình, độ lệch chuẩn, ma trận chiếu PCA) chỉ được **fit trên tập huấn luyện** rồi áp dụng sang tập kiểm tra; dùng pattern `fit`/`transform` tách bạch; ghi rõ trong spec của C1.

### R7. Lén dùng hàm thư viện bị cấm
- **Biểu hiện:** mã "tự cài" thực ra gọi `np.linalg.inv`, `@`, `np.dot`, `scipy.linalg.cholesky`, hoặc viết `A@B` (không khoảng trắng) để lọt qua kiểm tra bằng mắt/regex.
- **Phát hiện:** test quét tĩnh bằng `ast` (xem dưới), review ở Bước 5.
- **Phòng ngừa:** thêm test tự động quét mã tự cài. Đường dẫn quét phải **khớp cấu trúc repo thực tế** (`repo_structure.md`): thư mục `mlmath/` ở gốc repo, cộng `chapters/*/src/` nếu chương để mã riêng. **Không quét `tests/`** vì oracle được phép dùng hàm thư viện. Nếu nhóm đổi tên thư mục mã tự cài (ví dụ dùng `src/`), sửa `SCAN_DIRS` cho khớp.
- **Vì sao dùng `ast` thay cho regex `\s@\s`:** regex yêu cầu khoảng trắng hai bên nên **bỏ lọt `A@B`, `A@(B+C)`**; ngược lại regex lỏng hơn (`@` bất kỳ) sẽ báo nhầm **decorator** (`@pytest.fixture`, `@dataclass`), chuỗi và comment. `ast.MatMult` chỉ bắt đúng toán tử nhân ma trận, bất kể cách viết khoảng trắng.

```python
"""Quét mã tự cài, báo lỗi nếu dùng toán tử/hàm bị cấm (RULES.md mục 3).

Phạm vi quét khớp cấu trúc repo: mlmath/ ở gốc repo và chapters/*/src/ (nếu có).
KHÔNG quét tests/ (oracle được phép dùng).
"""
import ast
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCAN_DIRS = [ROOT / "mlmath", *sorted((ROOT / "chapters").glob("*/src"))]
FORBIDDEN_MODULES = ("numpy.linalg", "scipy.linalg", "sklearn", "torch", "jax")
ALLOWED = set()


def _dotted(node):
    """a.b.c -> 'a.b.c' (trả về None nếu không phải chuỗi thuộc tính thuần)."""
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr); node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return None


def _violations(path: pathlib.Path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for n in ast.walk(tree):
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.MatMult):
            yield n.lineno, "toán tử @"
        if isinstance(n, ast.AugAssign) and isinstance(n.op, ast.MatMult):
            yield n.lineno, "toán tử @="
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name.startswith(FORBIDDEN_MODULES):
                    yield n.lineno, f"import {a.name}"
        if isinstance(n, ast.ImportFrom) and n.module and n.module.startswith(FORBIDDEN_MODULES):
            yield n.lineno, f"from {n.module} import ..."
        if isinstance(n, ast.Attribute):
            name = _dotted(n) or ""
            root, _, rest = name.partition(".")
            if root in ("np", "numpy") and (rest.startswith("linalg") or rest in ("dot", "matmul")):
                yield n.lineno, name
            if root == "scipy" and rest.startswith("linalg"):
                yield n.lineno, name
            if n.attr == "dot" and root not in ("np", "numpy"):
                yield n.lineno, ".dot(...)"


def test_scan_dirs_exist():
    """Tránh test 'xanh giả' khi quét nhầm đường dẫn: phải có ít nhất 1 file .py để quét."""
    files = [f for d in SCAN_DIRS if d.exists() for f in d.rglob("*.py")]
    assert files, f"Không tìm thấy mã tự cài trong {[str(d) for d in SCAN_DIRS]}"


def test_no_forbidden_calls():
    bad = []
    for d in SCAN_DIRS:
        for f in d.rglob("*.py"):
            if str(f.relative_to(ROOT)).replace("\\", "/") in ALLOWED:
                continue
            bad += [f"{f.relative_to(ROOT)}:{ln}: {what}" for ln, what in _violations(f)]
    assert not bad, "Dùng hàm/toán tử bị cấm trong phần tự cài:\n" + "\n".join(bad)
```

- **Đã kiểm thử bộ quét** trên repo giả: bắt được `A@B`, `A @ B`, `A@(B+B)`, `np.linalg.inv`, `from scipy.linalg import ...`, `A.dot(B)`; không báo nhầm decorator, comment hay chuỗi chứa `@`.
- `ALLOWED` dùng cho **ngoại lệ sau Chương 1** (RULES.md mục 3): chỉ thêm file được phép khi đề chương cho phép và nhóm đã tự cài xong phép toán đó ở Chương 1.

### R8. Nhầm quy ước ký hiệu
- **Biểu hiện:** gradient dạng cột vs dạng hàng; `P(B→S)` vs `P(S→B)`; `S²` (chia n) vs `S'²` (chia n−1, `ddof=1`); `P(A|B)` vs `P(B|A)`; thứ tự nhân trong quy tắc chuỗi.
- **Phát hiện:** test với ví dụ tính tay có đáp án khác nhau giữa hai quy ước; đọc spec.
- **Phòng ngừa:** **chốt quy ước trong `spec.md`** ngay từ Bước 1 và đưa nguyên văn vào prompt; thêm test kiểm tra shape (vector cột `(n,1)` hay `(n,)`) và ví dụ phân biệt.

### R9. Bỏ qua ca biên
- **Biểu hiện:** chia cho 0 khi pivot = 0; không báo "không khả nghịch"; lỗi với ma trận 1×1, mẫu rỗng, n = 1 khi chia n−1.
- **Phát hiện:** test nhóm (d) trong checklist.
- **Phòng ngừa:** yêu cầu AI **liệt kê ca biên trước khi viết mã**; hàm phải `raise ValueError` rõ ràng với đầu vào không hợp lệ.

### R10. Mù quáng tin AI (automation bias)
- **Biểu hiện:** mã trông gọn và chạy được nên chấp nhận mà không đọc; không giải thích được khi bị hỏi.
- **Hệ quả:** −50% điểm phần liên quan khi vấn đáp.
- **Phát hiện/phòng ngừa:** cổng **G2** bắt buộc từng thành viên tự giải thích; mỗi hàm có người khác trong nhóm duyệt (peer review); luyện nói thử trước khi nộp.

### R11. Kết quả ngẫu nhiên không tái lập
- **Biểu hiện:** mô phỏng Monte Carlo mỗi lần chạy ra số khác; test thỉnh thoảng đỏ; chỉ mô phỏng vài trăm mẫu rồi kết luận.
- **Phòng ngừa:** seed cố định `np.random.default_rng(42)`; dung sai theo lý thuyết (sai số ~ 1/√N); độ phủ khoảng tin cậy chạy ≥ 10 000 mẫu như đề yêu cầu.

### R12. AI tự tin nhưng sai về lý thuyết
- **Biểu hiện:** AI khẳng định "hiệp phương sai bằng 0 thì độc lập", "Newton luôn hội tụ", "MLE của phương sai không chệch".
- **Phát hiện:** đối chiếu bài giảng/sách giáo trình; trả lời các **câu hỏi phản biện** của chương; mô phỏng kiểm tra bằng số.
- **Phòng ngừa:** coi AI như gia sư có thể sai; khẳng định lý thuyết quan trọng phải được kiểm tra bằng nguồn thứ hai (giáo trình, mô phỏng, chứng minh tay).

---

## Cách dùng file này

1. Đầu mỗi chương: đọc lại các rủi ro gắn với chương đó (cột "Chương") và biến thành test case.
2. Khi gặp lỗi mới ở bất kỳ chương nào: **thêm một mục R13, R14...** vào file này kèm biểu hiện, cách phát hiện, cách phòng ngừa (nuôi vòng lặp học ở Bước 9).
3. Số liệu cho báo cáo phản tư C2: đối chiếu `PROMPT_LOG.md` với bảng này để thống kê loại lỗi nào xuất hiện nhiều nhất và phát hiện ở bước nào.
