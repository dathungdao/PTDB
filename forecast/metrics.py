"""Các chỉ số đánh giá sai số dự báo. e_t = A_t - F_t.

start: chỉ số kỳ bắt đầu đánh giá (để mọi mô hình được so sánh trên cùng
một khoảng thời gian). Các kỳ có dự báo None bị bỏ qua.
"""


def _pairs(A, F, start=0):
    return [(A[i], F[i]) for i in range(start, len(A)) if F[i] is not None]


def mse(A, F, start=0):
    p = _pairs(A, F, start)
    return sum((a - f) ** 2 for a, f in p) / len(p)


def mae(A, F, start=0):
    """MAE, còn gọi là MAD."""
    p = _pairs(A, F, start)
    return sum(abs(a - f) for a, f in p) / len(p)


def mape(A, F, start=0):
    """MAPE tính theo %."""
    p = _pairs(A, F, start)
    return 100.0 * sum(abs((a - f) / a) for a, f in p) / len(p)
