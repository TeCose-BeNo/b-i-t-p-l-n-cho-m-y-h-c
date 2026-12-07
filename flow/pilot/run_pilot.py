"""Chạy test không cần pytest (fallback) + in kết quả pilot. Dùng `pytest` nếu đã cài."""
import sys, pathlib, inspect, traceback
sys.path.insert(0, str(pathlib.Path(__file__).parent / "src"))
sys.path.insert(0, str(pathlib.Path(__file__).parent / "tests"))
try:
    import pytest
    sys.exit(pytest.main([str(pathlib.Path(__file__).parent / "tests"), "-v"]))
except ModuleNotFoundError:
    pass

import types, math, numpy as np
class _Approx:
    def __init__(s, v, rel=1e-6, abs=1e-12): s.v, s.rel, s.abs = v, rel, abs
    def __eq__(s, o): return math.isclose(o, s.v, rel_tol=s.rel, abs_tol=s.abs)
class _Raises:
    def __init__(s, e): s.e = e
    def __enter__(s): return s
    def __exit__(s, t, v, tb):
        if t is None: raise AssertionError("không có ngoại lệ")
        return issubclass(t, s.e)
class _Mark:
    @staticmethod
    def parametrize(name, vals):
        def deco(f): f._params = (name, vals); return f
        return deco
fake = types.ModuleType("pytest"); fake.approx = _Approx; fake.raises = _Raises; fake.mark = _Mark
sys.modules["pytest"] = fake
import test_stats_basic as T
ok = bad = 0
for name, fn in inspect.getmembers(T, inspect.isfunction):
    if not name.startswith("test_"): continue
    calls = [((v,), v) for v in fn._params[1]] if hasattr(fn, "_params") else [((), None)]
    for args, label in calls:
        tag = f"{name}[{label}]" if label is not None else name
        try: fn(*args); print("PASS", tag); ok += 1
        except Exception: print("FAIL", tag); traceback.print_exc(); bad += 1
print(f"\n{ok} passed, {bad} failed (fallback runner, pytest chưa cài trong môi trường này)")
sys.exit(1 if bad else 0)

