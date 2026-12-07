"""Vẽ số liệu thực và các dự báo trên cùng một đồ thị, xuất ra file SVG.

Viết hoàn toàn bằng Python thuần (không dùng matplotlib hay thư viện vẽ nào):
tự tính tỉ lệ trục, vạch chia, nhãn, chú thích rồi ghi ra các thẻ SVG.
"""
import math
from xml.sax.saxutils import escape

# Kích thước và lề (pixel)
WIDTH, HEIGHT = 1200, 620
LEFT, RIGHT, TOP, BOTTOM = 90, 230, 60, 90
PLOT_W = WIDTH - LEFT - RIGHT
PLOT_H = HEIGHT - TOP - BOTTOM

FONT = "Segoe UI, Arial, Helvetica, sans-serif"
ACTUAL_COLOR = "#111111"
COLORS = ["#d62728", "#1f77b4", "#2ca02c", "#ff7f0e", "#9467bd", "#8c564b"]
DASHES = ["8,4", "10,3,2,3", "2,3", "12,4,2,4,2,4", "6,2", "1,0"]


# ---------------------------------------------------------------- trục số
def _nice_step(span, target_ticks):
    """Bước chia "đẹp" (1, 2, 2.5, 5 x 10^k) sao cho có khoảng target_ticks vạch."""
    raw = span / max(1, target_ticks)
    mag = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag:
            return m * mag
    return 10 * mag


def _nice_axis(lo, hi, target_ticks=7):
    if hi == lo:
        lo, hi = lo - 1, hi + 1
    pad = 0.03 * (hi - lo)
    lo, hi = lo - pad, hi + pad
    step = _nice_step(hi - lo, target_ticks)
    start = math.floor(lo / step) * step
    end = math.ceil(hi / step) * step
    ticks = []
    v = start
    while v <= end + step * 1e-9:
        ticks.append(round(v, 10))
        v += step
    return start, end, ticks, step


def _fmt(v, step):
    """Định dạng số kiểu Việt Nam: dấu chấm ngăn nghìn, dấu phẩy thập phân."""
    decimals = 0 if step >= 1 else min(4, -math.floor(math.log10(step)) + 1)
    s = f"{v:,.{decimals}f}"
    return s.replace(",", "\x00").replace(".", ",").replace("\x00", ".")


# ---------------------------------------------------------------- hình vẽ
def _star(cx, cy, r_out=9, r_in=4):
    pts = []
    for k in range(10):
        r = r_out if k % 2 == 0 else r_in
        a = -math.pi / 2 + k * math.pi / 5
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return " ".join(pts)


def _polyline(points, color, width, dash=None):
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{width}"'
            f' stroke-linejoin="round" stroke-linecap="round"{dash_attr}/>')


def _text(x, y, s, size=13, anchor="start", weight="normal", color="#222", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" fill="{color}" {extra}>{escape(str(s))}</text>')


def plot_forecasts(title, labels, actual, forecasts, next_label, y_range, out_path, ylabel):
    """Vẽ đồ thị và lưu ra out_path (.svg).

    forecasts: dict tên_mô_hình -> danh sách dự báo dài len(actual)+1
               (phần tử cuối là dự báo cho kỳ tiếp theo next_label).
    y_range:   (ymin, ymax) gợi ý từ file dữ liệu, hoặc None.
    """
    n_pos = len(actual) + 1                      # các kỳ thực tế + 1 kỳ dự báo
    x_labels = list(labels) + [next_label]

    # Khoảng giá trị trục Y: bao trọn dữ liệu, dự báo và khoảng gợi ý trong file
    values = list(actual) + [f for F in forecasts.values() for f in F if f is not None]
    if y_range:
        values += list(y_range)
    y0, y1, y_ticks, y_step = _nice_axis(min(values), max(values))

    def sx(i):   # chỉ số kỳ -> toạ độ x
        return LEFT + (i + 0.5) * PLOT_W / n_pos

    def sy(v):   # giá trị -> toạ độ y
        return TOP + (y1 - v) * PLOT_H / (y1 - y0)

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
           f'viewBox="0 0 {WIDTH} {HEIGHT}" font-family="{FONT}">',
           f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#ffffff"/>',
           _text(LEFT + PLOT_W / 2, 34, title, size=20, anchor="middle", weight="bold")]

    # Lưới ngang và nhãn trục Y
    for v in y_ticks:
        y = sy(v)
        out.append(f'<line x1="{LEFT}" y1="{y:.1f}" x2="{LEFT + PLOT_W}" y2="{y:.1f}" '
                   f'stroke="#e3e3e3" stroke-width="1"/>')
        out.append(_text(LEFT - 8, y + 4, _fmt(v, y_step), size=12, anchor="end", color="#444"))

    # Vạch chia và nhãn trục X (giãn bớt nếu nhiều kỳ, luôn giữ kỳ dự báo cuối)
    step = max(1, math.ceil(n_pos / 24))
    shown = set(range(0, n_pos, step)) | {n_pos - 1}
    for i in range(n_pos):
        x = sx(i)
        if i in shown:
            out.append(f'<line x1="{x:.1f}" y1="{TOP}" x2="{x:.1f}" y2="{TOP + PLOT_H}" '
                       f'stroke="#f0f0f0" stroke-width="1"/>')
            yb = TOP + PLOT_H + 16
            out.append(_text(x, yb, x_labels[i], size=12, anchor="end", color="#444",
                             extra=f'transform="rotate(-45 {x:.1f} {yb:.1f})"'))
        out.append(f'<line x1="{x:.1f}" y1="{TOP + PLOT_H}" x2="{x:.1f}" y2="{TOP + PLOT_H + 5}" '
                   f'stroke="#666" stroke-width="1"/>')

    # Khung vùng vẽ
    out.append(f'<rect x="{LEFT}" y="{TOP}" width="{PLOT_W}" height="{PLOT_H}" '
               f'fill="none" stroke="#666" stroke-width="1"/>')

    # Đường ngăn giữa dữ liệu thực và kỳ dự báo tương lai
    xs = (sx(n_pos - 2) + sx(n_pos - 1)) / 2
    out.append(f'<line x1="{xs:.1f}" y1="{TOP}" x2="{xs:.1f}" y2="{TOP + PLOT_H}" '
               f'stroke="#888" stroke-width="1" stroke-dasharray="3,3"/>')
    out.append(_text(xs - 4, TOP + 14, "Dự báo →", size=11, anchor="end", color="#888"))

    # Tiêu đề trục
    cy = TOP + PLOT_H / 2
    out.append(_text(22, cy, ylabel, size=14, anchor="middle",
                     extra=f'transform="rotate(-90 22 {cy:.1f})"'))
    out.append(_text(LEFT + PLOT_W / 2, HEIGHT - 12, "Thời kỳ", size=14, anchor="middle"))

    # Các đường dự báo (vẽ trước để đường thực tế nằm trên cùng)
    legend = [("Thực tế", ACTUAL_COLOR, None, 2.6)]
    for k, (name, F) in enumerate(forecasts.items()):
        color, dash = COLORS[k % len(COLORS)], DASHES[k % len(DASHES)]
        pts = [(sx(i), sy(f)) for i, f in enumerate(F) if f is not None]
        out.append(_polyline(pts, color, 2, dash))
        for x, y in pts[:-1]:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="{color}"/>')
        # dự báo cho kỳ tiếp theo: ngôi sao
        out.append(f'<polygon points="{_star(*pts[-1])}" fill="{color}" stroke="#fff" stroke-width="0.8"/>')
        legend.append((name, color, dash, 2))

    # Đường thực tế
    pts = [(sx(i), sy(a)) for i, a in enumerate(actual)]
    out.append(_polyline(pts, ACTUAL_COLOR, 2.6))
    for x, y in pts:
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="{ACTUAL_COLOR}" '
                   f'stroke="#fff" stroke-width="1"/>')

    # Chú thích (bên phải vùng vẽ)
    lx, ly = LEFT + PLOT_W + 20, TOP + 10
    box_h = 26 * len(legend) + 40
    out.append(f'<rect x="{lx - 10}" y="{ly - 8}" width="{RIGHT - 25}" height="{box_h}" '
               f'fill="#fafafa" stroke="#ccc" rx="4"/>')
    for j, (name, color, dash, w) in enumerate(legend):
        y = ly + 12 + 26 * j
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<line x1="{lx}" y1="{y}" x2="{lx + 36}" y2="{y}" stroke="{color}" '
                   f'stroke-width="{w}"{dash_attr}/>')
        out.append(f'<circle cx="{lx + 18}" cy="{y}" r="3" fill="{color}"/>')
        out.append(_text(lx + 44, y + 4, name, size=13))
    y = ly + 12 + 26 * len(legend)
    out.append(f'<polygon points="{_star(lx + 18, y, 7, 3)}" fill="#777"/>')
    out.append(_text(lx + 44, y + 4, f"Dự báo kỳ {next_label}", size=13))

    out.append("</svg>")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
