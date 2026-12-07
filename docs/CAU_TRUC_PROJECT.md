# Cấu trúc thư mục & Nhiệm vụ của từng file trong dự án `PTDB`

Tài liệu này mô tả chi tiết tổ chức thư mục của dự án **Phân tích dự báo — Đề tài 1**, luồng xử lý dữ liệu giữa các thành phần, cũng như tác dụng, đầu vào/đầu ra và các hàm cốt lõi của **từng file** trong project.

---

## 1. Sơ đồ cây thư mục tổng thể

```text
PTDB/
├── main.py                      # Điểm vào (entry point) điều phối toàn bộ chương trình
├── README.md                    # Tài liệu giới thiệu chung & hướng dẫn chạy nhanh
│
├── data/                        # Dữ liệu đầu vào (3 bộ chuỗi thời gian gốc của đề tài)
│   ├── alabama.csv              # Số sinh viên nhập học Đại học Alabama (1971–1992)
│   ├── car-belgium.txt          # Số người chết do tai nạn giao thông tại Bỉ (1974–2004)
│   └── taifex.txt               # Chỉ số TAIFEX Đài Loan (kỳ 1–47)
│
├── forecast/                    # Gói mã nguồn lõi (100% Python thuần, không framework)
│   ├── __init__.py              # Đánh dấu thư mục forecast là một Python package
│   ├── data_loader.py           # Đọc và kiểm tra tính hợp lệ của file dữ liệu
│   ├── models.py                # Cài đặt các mô hình dự báo (AA, MA, WMA, Naive)
│   ├── metrics.py               # Cài đặt các chỉ số đánh giá sai số (MSE, MAE/MAD, MAPE)
│   └── plot.py                  # Tự vẽ biểu đồ so sánh xuất ra định dạng vector SVG
│
├── tests/                       # Bộ kiểm thử tự động (unit test)
│   └── test_models.py           # 9 bài test đối chiếu công thức với slide bài giảng & dữ liệu
│
├── output/                      # Kết quả tự động sinh ra sau khi chạy main.py
│   ├── results.csv              # Bảng tổng hợp MSE, MAE/MAD, MAPE và dự báo kỳ tiếp theo
│   ├── alabama_forecasts.csv    # Chi tiết giá trị thực tế & dự báo từng năm - Alabama
│   ├── belgium_forecasts.csv    # Chi tiết giá trị thực tế & dự báo từng năm - Bỉ
│   ├── taifex_forecasts.csv     # Chi tiết giá trị thực tế & dự báo từng kỳ - TAIFEX
│   ├── alabama.svg              # Đồ thị so sánh các mô hình - Đại học Alabama
│   ├── belgium.svg              # Đồ thị so sánh các mô hình - Tai nạn giao thông tại Bỉ
│   └── taifex.svg               # Đồ thị so sánh các mô hình - Chỉ số TAIFEX Đài Loan
│
└── docs/                        # Tài liệu báo cáo, học tập và giải thích kỹ thuật
    ├── BAO_CAO.md               # Báo cáo hoàn chỉnh Đề tài 1 (số liệu & đồ thị từ code)
    ├── HUONG_DAN_HOC.md         # Hướng dẫn học lý thuyết, tính tay và ôn tập vấn đáp
    ├── GIAI_THICH_TRONG_SO.md   # Giải thích cách chọn và ý nghĩa tham số n & trọng số WMA
    └── CAU_TRUC_PROJECT.md      # Tài liệu này: mô tả cấu trúc thư mục và nhiệm vụ từng file
```

> **Lưu ý về thư mục `__pycache__/`:** Khi chạy Python, trình thông dịch tự động tạo thư mục `forecast/__pycache__/` và `tests/__pycache__/` chứa bytecode (`.pyc`) để nạp nhanh hơn ở các lần chạy sau. Đây là file tạm sinh tự động, **không phải mã nguồn** và có thể xóa bất cứ lúc nào.

---

## 2. Luồng hoạt động giữa các file (Data Flow)

```text
  data/*.csv, *.txt
         │
         ▼
  forecast/data_loader.py   ──▶  trả về (labels, A, y_range)
         │
         ▼
  forecast/models.py        ──▶  tính dự báo F[0..N] cho 6 mô hình
         │
         ├──────────────────────────┐
         ▼                          ▼
  forecast/metrics.py       forecast/plot.py
  (MSE, MAE/MAD, MAPE)      (vẽ SVG thuần)
         │                          │
         └────────────┬─────────────┘
                      ▼
                   main.py
                      │
         ┌────────────┼────────────┐
         ▼            ▼            ▼
  Console log   output/*.csv   output/*.svg
```

- Mọi luồng chạy thực tế được điều phối tập trung tại `main.py`.
- `tests/test_models.py` gọi trực tiếp các module trong `forecast/` (`data_loader`, `models`, `metrics`) để kiểm tra độc lập từng đơn vị mã nguồn mà không cần chạy `main.py`.

---

## 3. Chi tiết tác dụng và nhiệm vụ của từng file

### 3.1. Thư mục gốc `PTDB/`

| File | Nhiệm vụ chính | Chi tiết bên trong |
|---|---|---|
| `main.py` | **File chạy chính của chương trình** (`python main.py`). Điều phối toàn bộ quy trình từ đọc dữ liệu đến xuất kết quả. | - Khai báo cấu hình `DATASETS` (3 bộ dữ liệu), `MA_N = [2, 3, 5]`, `WMA_WEIGHTS = [(0.5, 0.3, 0.2), (0.7, 0.2, 0.1)]`.<br>- Hàm `build_models(A)`: dựng đồng loạt 6 mô hình dự báo cho 1 chuỗi.<br>- Hàm `main()`: xác định mốc đánh giá công bằng chung `start = 5`, tính MSE/MAE/MAPE, tìm mô hình tốt nhất theo từng chỉ số, in bảng ra màn hình, xuất `output/results.csv`, `output/*_forecasts.csv` và gọi `plot_forecasts()` vẽ 3 file `.svg`. |
| `README.md` | **Trang giới thiệu tổng quan dự án** (tài liệu đầu tiên nên đọc khi mở project). | Tóm tắt yêu cầu Đề tài 1, cây thư mục, hướng dẫn chạy chương trình & kiểm thử, bảng kết quả nổi bật, cách thay đổi tham số `MA_N`/`WMA_WEIGHTS` và liên kết tới các tài liệu trong `docs/`. |

---

### 3.2. Thư mục `data/` — Dữ liệu đầu vào

Tất cả các file dữ liệu đều lưu dạng văn bản thuần phân tách bằng dấu phẩy (CSV-like), có dòng đầu tiên ghi `n,c` (`n` là số quan sát, `c` là số cột). Một số file có thêm dòng thứ 2 ghi khoảng gợi ý trục Y `ymin,ymax`.

| File | Số quan sát | Dòng gợi ý trục Y | Nhiệm vụ / Ý nghĩa dữ liệu |
|---|---:|---|---|
| `data/alabama.csv` | 22 (`1971–1992`) | Không có | Chuỗi số lượng sinh viên nhập học hằng năm của Đại học Alabama (từ `13,055` năm `1971`, cao nhất `19,337` năm `1991`, kết thúc `18,876` năm `1992`). Dùng để dự báo cho năm `1993`. |
| `data/car-belgium.txt` | 31 (`1974–2004`) | `900,1700` | Chuỗi số người chết do tai nạn giao thông hằng năm tại Bỉ (từ `1,574` năm `1974`, cao nhất `1,644` năm `1978`, giảm xuống `953` năm `2004`). Dùng để dự báo cho năm `2005`. |
| `data/taifex.txt` | 47 (`kỳ 1–47`) | `6200,7600` | Chuỗi chỉ số chứng khoán phái sinh TAIFEX Đài Loan (có giá trị thập phân như `6403.2`, `6709.75`). Dùng để dự báo cho `kỳ 48`. |

---

### 3.3. Thư mục `forecast/` — Gói mã nguồn lõi (Python thuần)

Được tách rõ thành 4 module chuyên biệt theo nguyên tắc **mỗi file làm tốt một nhiệm vụ** (*Separation of Concerns*), không phụ thuộc bất kỳ thư viện ngoài nào:

| File | Nhiệm vụ chính | Hàm / Thành phần cốt lõi |
|---|---|---|
| `forecast/__init__.py` | File rỗng đánh dấu `forecast/` là một Python package để `main.py` và `tests/test_models.py` có thể `from forecast.models import ...`. | Không chứa mã lệnh. |
| `forecast/data_loader.py` | **Đọc, phân tích và kiểm tra định dạng** các file chuỗi thời gian trong `data/`. | - `load_series(path)`: đọc số dòng khai báo `n`, tự phát hiện có dòng `ymin,ymax` hay không (`len(rest) == n + 1`), kiểm tra khớp số dòng (báo `ValueError` nếu sai), trả về bộ 3 `(labels, values, y_range)`. |
| `forecast/models.py` | **Cài đặt toán học các mô hình dự báo.** Quy ước chung: nhận mảng `A` dài `N`, trả về mảng dự báo `F` dài `N + 1` (`F[i]` dự báo kỳ `i`, `F[N]` là kỳ tương lai, kỳ chưa đủ dữ liệu là `None`). | - `arithmetic_average(A)`: Trung bình số học $F_t = \frac{1}{t-1}\sum_{i=1}^{t-1} A_i$.<br>- `moving_average(A, n)`: Trung bình dịch chuyển $n$ kỳ (kiểm tra `n >= 1`).<br>- `weighted_moving_average(A, weights)`: Trung bình dịch chuyển có trọng số (`weights[0]` cho kỳ gần nhất $A_{t-1}$; kiểm tra tổng trọng số phải bằng `1`, nếu không báo `ValueError`).<br>- `naive(A)`: Mô hình thô $F_t = A_{t-1}$, chỉ dùng để đối chiếu kiểm thử với ví dụ slide 21. |
| `forecast/metrics.py` | **Cài đặt các thước đo sai số dự báo** với sai số $e_t = A_t - F_t$. | - `_pairs(A, F, start=0)`: lọc các cặp `(A[i], F[i])` hợp lệ từ chỉ số `start` đến hết dữ liệu thực tế (tự bỏ qua `None` và bỏ qua kỳ tương lai `F[N]`).<br>- `mse(A, F, start=0)`: Trung bình bình phương sai số.<br>- `mae(A, F, start=0)`: Sai số tuyệt đối trung bình (`MAE/MAD`).<br>- `mape(A, F, start=0)`: Sai số phần trăm tuyệt đối trung bình (`%`). |
| `forecast/plot.py` | **Tự vẽ đồ thị bằng Python thuần xuất ra SVG** (thay thế hoàn toàn `matplotlib`), chỉ dùng thư viện chuẩn `math` và `xml.sax.saxutils.escape`. | - `_nice_step`, `_nice_axis`: tự động tính bước chia trục Y đẹp (`1, 2, 2.5, 5 × 10^k`).<br>- `_fmt`: định dạng số trục Y theo chuẩn Việt Nam (dấu chấm ngăn nghìn).<br>- `_star`, `_polyline`, `_text`: dựng các thẻ đồ họa SVG (ngôi sao kỳ tương lai, đường gấp khúc, nhãn chữ).<br>- `plot_forecasts(...)`: vẽ trục, lưới, đường phân tách vùng dự báo, 6 đường mô hình (màu & kiểu nét đứt riêng), đường `Thực tế` nổi trên cùng và hộp chú thích bên phải, rồi ghi ra file `.svg`. |

---

### 3.4. Thư mục `tests/` — Kiểm thử tự động

| File | Nhiệm vụ chính | Các nhóm test bên trong |
|---|---|---|
| `tests/test_models.py` | **Kiểm chứng độ chính xác thuật toán và bộ nạp dữ liệu** bằng thư viện chuẩn `unittest` (`python -m unittest discover -v tests`). | Gồm 2 lớp test với **9 test case**:<br>1. `TestModels` (8 test): đối chiếu `MA(3)` (slide 14 & 16), `MA(6)` (slide 16), `WMA(0.5, 0.3, 0.2)` (slide 18), từ chối trọng số có tổng ≠ 1, `Trung bình số học` & `MAD` của `Naive`/`MA(2)` (slide 20–21), và kiểm tra công thức `MSE`, `MAE`, `MAPE`.<br>2. `TestLoader` (1 test): xác nhận 3 file dữ liệu trong `data/` nạp đủ đúng số quan sát (`22`, `31`, `47`) và đúng trạng thái có/không có `y_range`. |

---

### 3.5. Thư mục `output/` — Kết quả đầu ra (tự sinh bởi `main.py`)

Mọi file trong `output/` đều được `main.py` tự động tạo/ghi đè mỗi khi chạy (các file CSV dùng mã hóa `utf-8-sig` để mở trực tiếp trên Microsoft Excel không bị lỗi font tiếng Việt):

| File | Do hàm/module nào tạo | Nhiệm vụ / Nội dung chứa bên trong |
|---|---|---|
| `output/results.csv` | `main.py` | **Bảng tổng hợp kết quả toàn dự án** (18 dòng = 3 bộ dữ liệu × 6 mô hình), gồm 6 cột: `Bộ dữ liệu`, `Mô hình`, `MSE`, `MAE/MAD`, `MAPE (%)`, `Dự báo kỳ tiếp theo` (làm tròn 4 chữ số thập phân). |
| `output/alabama_forecasts.csv` | `main.py` | Bảng chi tiết từng năm `1971–1993` của Đại học Alabama: cột `Kỳ`, `Thực tế` và giá trị dự báo của cả 6 mô hình (làm tròn 2 chữ số thập phân; dòng cuối `1993` để trống cột `Thực tế`). |
| `output/belgium_forecasts.csv` | `main.py` | Bảng chi tiết từng năm `1974–2005` của số người chết vì TNGT tại Bỉ (cùng cấu trúc cột như trên; dòng cuối là dự báo năm `2005`). |
| `output/taifex_forecasts.csv` | `main.py` | Bảng chi tiết từng kỳ `1–48` của chỉ số TAIFEX Đài Loan (dòng cuối là dự báo `kỳ 48`). |
| `output/alabama.svg` | `forecast/plot.py` | Biểu đồ vector so sánh đường `Thực tế` và 6 đường dự báo cho Đại học Alabama (kèm mốc ngôi sao dự báo năm `1993`). |
| `output/belgium.svg` | `forecast/plot.py` | Biểu đồ vector so sánh đường `Thực tế` và 6 đường dự báo cho tai nạn giao thông tại Bỉ (kèm mốc ngôi sao dự báo năm `2005`). |
| `output/taifex.svg` | `forecast/plot.py` | Biểu đồ vector so sánh đường `Thực tế` và 6 đường dự báo cho chỉ số TAIFEX Đài Loan (kèm mốc ngôi sao dự báo `kỳ 48`). |

---

### 3.6. Thư mục `docs/` — Tài liệu học tập, phân tích và báo cáo

| File | Nhiệm vụ chính | Đối tượng / Thời điểm sử dụng |
|---|---|---|
| `docs/BAO_CAO.md` | **Báo cáo hoàn chỉnh Đề tài 1** với toàn bộ bảng thống kê dữ liệu, bảng kết quả MSE/MAE/MAPE, bảng trích dự báo từng kỳ, 3 biểu đồ SVG nhúng trực tiếp và phần nhận xét so sánh – kết luận. | Dùng để nộp báo cáo môn học hoặc chuyển đổi sang Word/PDF. |
| `docs/HUONG_DAN_HOC.md` | **Tài liệu tự học & ôn tập vấn đáp:** tóm tắt lý thuyết từ bài giảng, hướng dẫn tính tay từng bước, cách ánh xạ công thức 1-based sang chỉ số 0-based trong Python và bộ câu hỏi vấn đáp kèm gợi ý trả lời. | Dùng để học hiểu sâu lý thuyết và ôn thi / bảo vệ đề tài. |
| `docs/GIAI_THICH_TRONG_SO.md` | **Phân tích chuyên sâu về tham số `n` và trọng số `WMA`:** giải thích điều kiện tổng trọng số = 1, độ trễ hiệu dụng $\bar{\tau}$, hệ số truyền nhiễu $V = \sum w_k^2$ và lý giải thực nghiệm trên 3 bộ dữ liệu. | Dùng khi cần trả lời câu hỏi về lý do chọn `MA(2), MA(3), MA(5)` và `WMA(0.5, 0.3, 0.2)`, `WMA(0.7, 0.2, 0.1)`. |
| `docs/CAU_TRUC_PROJECT.md` | **Tài liệu kiến trúc & giải thích từng file** (chính tài liệu này). | Dùng để nắm nhanh cấu trúc dự án, trình bày thiết kế hệ thống hoặc tìm đúng file cần sửa. |

---

## 4. Tra cứu nhanh: Muốn thay đổi gì thì mở file nào?

| Nhu cầu chỉnh sửa / mở rộng | File cần mở | Ghi chú nhanh |
|---|---|---|
| Thêm/đổi giá trị `n` của `MA` hoặc bộ trọng số `WMA` | `main.py` | Sửa `MA_N` và `WMA_WEIGHTS`, sau đó chạy lại `python main.py`. |
| Thêm một bộ dữ liệu chuỗi thời gian mới | `data/` + `main.py` | Đặt file vào `data/` theo định dạng `n,c` và thêm 1 dòng vào danh sách `DATASETS` trong `main.py`. |
| Thêm mô hình dự báo mới (ví dụ DMA, San bằng số mũ) | `forecast/models.py` + `main.py` | Viết hàm mới trả về mảng dài `N + 1` trong `models.py`, đăng ký trong `build_models()` ở `main.py`. |
| Thêm chỉ số đánh giá mới (ví dụ RMSE) | `forecast/metrics.py` + `main.py` | Thêm hàm dùng `_pairs(A, F, start)` trong `metrics.py` và bổ sung cột in/xuất ở `main.py`. |
| Chỉnh màu sắc, kiểu nét đứt, kích thước đồ thị SVG | `forecast/plot.py` | Chỉnh các hằng số `WIDTH`, `HEIGHT`, `COLORS`, `DASHES` ở đầu file `plot.py`. |
| Thêm bài kiểm thử tự động | `tests/test_models.py` | Thêm phương thức `test_*` mới và chạy `python -m unittest discover -v tests`. |
