"""Đọc file dữ liệu chuỗi thời gian.

Định dạng file:
    Dòng 1: n,c           (n = số quan sát, c = số cột)
    Dòng 2 (tuỳ chọn): ymin,ymax  (khoảng trục Y gợi ý khi vẽ)
    n dòng tiếp theo: thời_gian,giá_trị
"""


def load_series(path):
    with open(path, encoding="utf-8") as f:
        lines = [ln.strip() for ln in f if ln.strip()]

    n = int(lines[0].split(",")[0])
    rest = lines[1:]

    y_range = None
    if len(rest) == n + 1:          # có dòng khoảng trục Y
        lo, hi = rest[0].split(",")
        y_range = (float(lo), float(hi))
        rest = rest[1:]
    elif len(rest) != n:
        raise ValueError(f"{path}: khai báo {n} dòng nhưng có {len(rest)} dòng dữ liệu")

    labels, values = [], []
    for ln in rest:
        t, v = ln.split(",")
        labels.append(t)
        values.append(float(v))
    return labels, values, y_range
