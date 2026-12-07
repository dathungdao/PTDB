"""Các mô hình dự báo đơn giản, viết bằng Python thuần.

Quy ước chung: với chuỗi thực tế A[0..N-1], mỗi hàm trả về danh sách F có
độ dài N+1, trong đó F[i] là dự báo cho kỳ i (tính từ dữ liệu A[0..i-1]).
F[N] là dự báo cho kỳ tiếp theo (tương lai). Kỳ chưa đủ dữ liệu -> None.
"""


def naive(A):
    """Mô hình thô: F_t = A_{t-1}. (Chỉ dùng để kiểm thử với bài giảng.)"""
    return [None] + list(A)


def arithmetic_average(A):
    """Trung bình số học: F_t = (A_1 + ... + A_{t-1}) / (t-1)."""
    F = [None]
    total = 0.0
    for i, a in enumerate(A):
        total += a
        F.append(total / (i + 1))
    return F


def moving_average(A, n):
    """Trung bình dịch chuyển n kỳ: F_t = (A_{t-1} + ... + A_{t-n}) / n."""
    if n < 1:
        raise ValueError("n phải >= 1")
    F = [None] * (len(A) + 1)
    for i in range(n, len(A) + 1):
        F[i] = sum(A[i - n:i]) / n
    return F


def weighted_moving_average(A, weights):
    """Trung bình dịch chuyển có trọng số.

    weights[0] là trọng số của kỳ gần nhất (A_{t-1}), weights[1] của A_{t-2}, ...
    F_t = w0*A_{t-1} + w1*A_{t-2} + ... ; tổng trọng số phải bằng 1.
    """
    if abs(sum(weights) - 1.0) > 1e-9:
        raise ValueError(f"Tổng trọng số phải bằng 1 (đang là {sum(weights)})")
    n = len(weights)
    F = [None] * (len(A) + 1)
    for i in range(n, len(A) + 1):
        F[i] = sum(w * A[i - 1 - k] for k, w in enumerate(weights))
    return F
