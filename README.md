# Phân tích dự báo — Đề tài 1: Các mô hình dự báo trung bình trên chuỗi thời gian

Chương trình Python thuần (**không sử dụng bất kỳ framework hay thư viện ngoài nào**) cài đặt và so sánh các mô hình dự báo chuỗi thời gian đơn giản theo bài giảng môn **Phân tích dự báo** (*Chương: Chuỗi thời gian và dự báo trên chuỗi thời gian*).

---

## 1. Yêu cầu đề tài

- **Ngôn ngữ & ràng buộc:** Viết bằng Python thuần, không dùng framework hoặc thư viện bên thứ ba (`numpy`, `pandas`, `matplotlib`, `scikit-learn`, ...). Kể cả phần vẽ đồ thị cũng được tự cài đặt để xuất trực tiếp ra file `.svg`.
- **Các mô hình dự báo:**
  1. **Trung bình số học** (*Arithmetic Average*)
  2. **Trung bình dịch chuyển / di động** (*Moving Average* — `MA(2)`, `MA(3)`, `MA(5)`)
  3. **Trung bình dịch chuyển có trọng số** (*Weighted Moving Average* — `WMA(0.5, 0.3, 0.2)` và `WMA(0.7, 0.2, 0.1)`)
- **3 bộ dữ liệu ứng dụng:**
  1. Số lượng sinh viên nhập học Đại học Alabama (`1971–1992`, 22 quan sát)
  2. Số người chết do tai nạn giao thông tại Bỉ (`1974–2004`, 31 quan sát)
  3. Chỉ số TAIFEX Đài Loan (`kỳ 1–47`, 47 quan sát)
- **Đầu ra:**
  - Đồ thị so sánh tất cả các mô hình dự báo với số liệu thực tế trên cùng một biểu đồ (`.svg`).
  - Các chỉ số đánh giá sai số **MSE**, **MAE/MAD**, **MAPE (%)** và so sánh lựa chọn mô hình tốt nhất trên từng bộ dữ liệu.

---

## 2. Cấu trúc thư mục

```text
PTDB/
├── main.py                      # Điểm chạy chính: nạp dữ liệu, chạy 6 mô hình, in bảng, xuất CSV & SVG
├── data/                        # 3 bộ dữ liệu đầu vào gốc của đề tài
│   ├── alabama.csv              # 22 quan sát (1971-1992)
│   ├── car-belgium.txt          # 31 quan sát (1974-2004, kèm khoảng gợi ý trục Y: 900..1700)
│   └── taifex.txt               # 47 quan sát (kỳ 1-47, kèm khoảng gợi ý trục Y: 6200..7600)
├── forecast/                    # Gói mã nguồn lõi (100% Python chuẩn)
│   ├── __init__.py
│   ├── data_loader.py           # Đọc và kiểm tra định dạng file chuỗi thời gian
│   ├── models.py                # Cài đặt Trung bình số học, MA(n), WMA(weights), Naive (kiểm thử)
│   ├── metrics.py               # Cài đặt MSE, MAE/MAD, MAPE (%)
│   └── plot.py                  # Tự vẽ biểu đồ SVG không dùng thư viện ngoài
├── tests/
│   └── test_models.py           # 9 unit test đối chiếu công thức với ví dụ trong slide bài giảng
├── output/                      # Kết quả tự động sinh ra khi chạy main.py
│   ├── results.csv              # Bảng tổng hợp MSE, MAE/MAD, MAPE và dự báo kỳ tiếp theo
│   ├── alabama_forecasts.csv    # Chi tiết dự báo từng kỳ - Đại học Alabama
│   ├── belgium_forecasts.csv    # Chi tiết dự báo từng kỳ - Tai nạn giao thông tại Bỉ
│   ├── taifex_forecasts.csv     # Chi tiết dự báo từng kỳ - Chỉ số TAIFEX Đài Loan
│   ├── alabama.svg              # Đồ thị so sánh các mô hình - Đại học Alabama
│   ├── belgium.svg              # Đồ thị so sánh các mô hình - Tai nạn giao thông tại Bỉ
│   └── taifex.svg               # Đồ thị so sánh các mô hình - Chỉ số TAIFEX Đài Loan
├── docs/                        # Tài liệu học tập, phân tích tham số, cấu trúc và báo cáo đề tài
│   ├── CAU_TRUC_PROJECT.md      # Giải thích cấu trúc thư mục và tác dụng từng file trong project
│   ├── HUONG_DAN_HOC.md         # Hướng dẫn học lý thuyết, tính tay và đọc hiểu mã nguồn
│   ├── GIAI_THICH_TRONG_SO.md   # Giải thích cách chọn và ý nghĩa của tham số n & trọng số WMA
│   └── BAO_CAO.md               # Báo cáo kết quả đầy đủ cho Đề tài 1
└── README.md
```

---

## 3. Yêu cầu môi trường & Cách chạy

- **Yêu cầu:** Python 3.8+ (chỉ sử dụng thư viện chuẩn: `csv`, `os`, `math`, `xml.sax.saxutils`, `unittest`). Không cần `pip install`.

### Chạy chương trình chính

Từ thư mục gốc `PTDB`:

```bash
python main.py
```

Chương trình sẽ:
1. In bảng so sánh `MSE`, `MAE/MAD`, `MAPE (%)`, giá trị dự báo cho kỳ tiếp theo và mô hình tốt nhất trên từng bộ dữ liệu ra terminal.
2. Ghi kết quả tổng hợp vào `output/results.csv` và bảng chi tiết từng kỳ vào `output/*_forecasts.csv`.
3. Vẽ 3 đồ thị so sánh tại `output/alabama.svg`, `output/belgium.svg` và `output/taifex.svg` (mở trực tiếp bằng trình duyệt Chrome, Edge, Firefox hoặc VS Code).

### Chạy bộ kiểm thử (Unit Tests)

```bash
python -m unittest discover -v tests
```

Bộ kiểm thử xác minh các công thức cài đặt trong `forecast/` khớp hoàn toàn với các bài ví dụ trong slide bài giảng (slide 14, 16, 18, 20–21).

---

## 4. Tóm tắt kết quả nổi bật

Tất cả 6 mô hình được đánh giá công bằng trên **cùng khoảng thời gian chung** (bắt đầu từ kỳ thứ 6, khi `MA(5)` đã có dự báo):

| Bộ dữ liệu | Khoảng đánh giá | Mô hình tốt nhất (cả MSE, MAE, MAPE) | MSE | MAE/MAD | MAPE (%) | Dự báo kỳ tiếp theo |
|---|---|---|---:|---:|---:|---:|
| Đại học Alabama | 1976–1992 (17 điểm) | `WMA(0.7, 0.2, 0.1)` | 597,992.71 | 634.20 | 3.72% | 19,013.40 (năm 1993) |
| Tai nạn giao thông tại Bỉ | 1979–2004 (26 điểm) | `WMA(0.7, 0.2, 0.1)` | 8,428.77 | 80.67 | 6.33% | 988.60 (năm 2005) |
| Chỉ số TAIFEX Đài Loan | Kỳ 6–47 (42 điểm) | `WMA(0.7, 0.2, 0.1)` | 14,247.18 | 87.24 | 1.28% | 6,796.10 (kỳ 48) |

Xem chi tiết toàn bộ bảng số liệu và phân tích trong [docs/BAO_CAO.md](docs/BAO_CAO.md).

---

## 5. Tài liệu kèm theo

- [docs/CAU_TRUC_PROJECT.md](docs/CAU_TRUC_PROJECT.md) — Giải thích chi tiết cấu trúc thư mục, luồng dữ liệu và tác dụng/nhiệm vụ của từng file trong project.
- [docs/HUONG_DAN_HOC.md](docs/HUONG_DAN_HOC.md) — Hướng dẫn tự học lý thuyết chuỗi thời gian, công thức các mô hình, ví dụ tính tay từng bước theo slide bài giảng, đối chiếu mã nguồn và câu hỏi ôn tập vấn đáp.
- [docs/GIAI_THICH_TRONG_SO.md](docs/GIAI_THICH_TRONG_SO.md) — Giải thích bản chất toán học, cách chọn và ý nghĩa của tham số cửa sổ `n` (trong `MA`) và bộ trọng số `w` (trong `WMA`), phân tích đánh đổi độ trễ – nhiễu trên 3 bộ dữ liệu.
- [docs/BAO_CAO.md](docs/BAO_CAO.md) — Báo cáo tổng hợp Đề tài 1 với số liệu và đồ thị lấy trực tiếp từ kết quả chạy chương trình.

---

## 6. Tùy chỉnh cấu hình mô hình

Để thử nghiệm thêm độ dài cửa sổ `MA` hoặc bộ trọng số `WMA` khác, chỉnh trực tiếp hai hằng số trong `main.py`:

```python
MA_N = [2, 3, 5]
WMA_WEIGHTS = [
    (0.5, 0.3, 0.2),  # trọng số kỳ gần nhất 0.5, cách 2 kỳ 0.3, cách 3 kỳ 0.2
    (0.7, 0.2, 0.1),  # nhấn mạnh hơn vào kỳ gần nhất
]
```

> Lưu ý: Tổng các phần tử trong mỗi bộ trọng số `WMA_WEIGHTS` phải bằng `1` (chương trình sẽ báo lỗi `ValueError` nếu vi phạm).
