"""Đề tài 1 - Dự báo bằng Trung bình số học, Trung bình dịch chuyển,
Trung bình dịch chuyển có trọng số cho 3 bộ dữ liệu:
  - Số sinh viên nhập học Đại học Alabama
  - Số người chết do tai nạn giao thông tại Bỉ
  - Chỉ số TAIFEX Đài Loan
"""
import csv
import os

from forecast.data_loader import load_series
from forecast.metrics import mae, mape, mse
from forecast.models import arithmetic_average, moving_average, weighted_moving_average
from forecast.plot import plot_forecasts

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "output")

DATASETS = [
    # (mã, file, tiêu đề, nhãn trục Y, nhãn kỳ tiếp theo)
    ("alabama", "alabama.csv", "Số sinh viên nhập học Đại học Alabama", "Sinh viên", "1993"),
    ("belgium", "car-belgium.txt", "Số người chết do tai nạn giao thông tại Bỉ", "Người", "2005"),
    ("taifex", "taifex.txt", "Chỉ số TAIFEX Đài Loan", "Điểm", "48"),
]

MA_N = [2, 3, 5]
# Mỗi bộ trọng số: phần tử đầu là trọng số của kỳ gần nhất
WMA_WEIGHTS = [
    (0.5, 0.3, 0.2),  # theo slide 18
    (0.7, 0.2, 0.1),  # nhấn mạnh hơn vào kỳ gần nhất
]


def build_models(A):
    models = {"Trung bình số học": arithmetic_average(A)}
    for n in MA_N:
        models[f"MA({n})"] = moving_average(A, n)
    for w in WMA_WEIGHTS:
        models["WMA(" + ", ".join(str(x) for x in w) + ")"] = weighted_moving_average(A, w)
    return models


def main():
    os.makedirs(OUT, exist_ok=True)
    # So sánh công bằng: mọi mô hình được đánh giá từ kỳ mà mô hình cần nhiều dữ liệu nhất đã có dự báo
    start = max(MA_N + [len(w) for w in WMA_WEIGHTS])
    summary = []

    for code, fname, title, ylabel, next_label in DATASETS:
        labels, A, y_range = load_series(os.path.join(ROOT, "data", fname))
        models = build_models(A)

        print("=" * 78)
        print(f"{title}  ({len(A)} quan sát, đánh giá từ kỳ {labels[start]} đến {labels[-1]}, "
              f"{len(A) - start} điểm)")
        print(f"{'Mô hình':<24}{'MSE':>16}{'MAE/MAD':>12}{'MAPE (%)':>10}{'Dự báo ' + next_label:>15}")
        rows = []
        for name, F in models.items():
            r = (name, mse(A, F, start), mae(A, F, start), mape(A, F, start), F[-1])
            rows.append(r)
            print(f"{r[0]:<24}{r[1]:>16.2f}{r[2]:>12.2f}{r[3]:>10.2f}{r[4]:>15.2f}")
            summary.append((title,) + r)

        for idx, label in ((1, "MSE"), (2, "MAE"), (3, "MAPE")):
            best = min(rows, key=lambda r: r[idx])
            print(f"  -> Tốt nhất theo {label}: {best[0]}")

        # Bảng chi tiết dự báo từng kỳ
        with open(os.path.join(OUT, f"{code}_forecasts.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["Kỳ", "Thực tế"] + list(models))
            for i in range(len(A) + 1):
                w.writerow([labels[i] if i < len(A) else next_label, A[i] if i < len(A) else ""]
                           + ["" if F[i] is None else round(F[i], 2) for F in models.values()])

        plot_forecasts(title, labels, A, models, next_label, y_range,
                       os.path.join(OUT, f"{code}.svg"), ylabel)

    with open(os.path.join(OUT, "results.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Bộ dữ liệu", "Mô hình", "MSE", "MAE/MAD", "MAPE (%)", "Dự báo kỳ tiếp theo"])
        for r in summary:
            w.writerow([r[0], r[1]] + [round(v, 4) for v in r[2:]])
    print("=" * 78)
    print(f"Đã lưu đồ thị và bảng kết quả vào: {OUT}")


if __name__ == "__main__":
    main()
