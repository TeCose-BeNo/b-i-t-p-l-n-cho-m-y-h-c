"""Pilot A7: trung bình và phương sai tự cài (không dùng np.mean/np.var/np.linalg)."""
from __future__ import annotations

import numpy as np


def _as_1d(x) -> np.ndarray:
    a = np.asarray(x, dtype=np.float64)
    if a.ndim != 1:
        raise ValueError(f"Cần vector 1 chiều, nhận shape={a.shape}")
    if a.size == 0:
        raise ValueError("Mẫu rỗng")
    if not np.all(np.isfinite(a)):
        raise ValueError("Mẫu chứa NaN hoặc vô cùng")
    return a


def mean(x) -> float:
    """Trung bình mẫu: x̄ = (1/n) Σ xᵢ.  Độ phức tạp O(n)."""
    a = _as_1d(x)
    s = 0.0
    for v in a:
        s += v
    return s / a.size


def variance_naive(x, ddof: int = 0) -> float:
    """CÁCH SAI VỀ SỐ HỌC (giữ lại làm bản tham chiếu lỗi): Var = E[X²] − (E[X])²."""
    a = _as_1d(x)
    n = a.size
    s1 = s2 = 0.0
    for v in a:
        s1 += v
        s2 += v * v
    return (s2 / n - (s1 / n) ** 2) * n / (n - ddof)


def variance(x, ddof: int = 0) -> float:
    """Phương sai mẫu bằng thuật toán Welford (ổn định số).

    ddof=0: S²  = (1/n)·Σ(xᵢ − x̄)²      (chệch, = MLE)
    ddof=1: S'² = (1/(n−1))·Σ(xᵢ − x̄)²  (không chệch)
    Ngoại lệ: ValueError nếu mẫu rỗng/NaN, hoặc n − ddof <= 0.
    """
    a = _as_1d(x)
    n = a.size
    if ddof not in (0, 1):
        raise ValueError("ddof chỉ nhận 0 hoặc 1")
    if n - ddof <= 0:
        raise ValueError(f"Cần n > ddof (n={n}, ddof={ddof})")
    m = 0.0
    m2 = 0.0
    k = 0
    for v in a:
        k += 1
        d = v - m
        m += d / k
        m2 += d * (v - m)
    return m2 / (n - ddof)

