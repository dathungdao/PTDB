# BÁO CÁO BÀI TẬP LỚN — PHÂN TÍCH DỰ BÁO

## Đề tài 1: Xây dựng và so sánh các mô hình dự báo Trung bình số học, Trung bình dịch chuyển và Trung bình dịch chuyển có trọng số trên chuỗi thời gian

---

## 1. Giới thiệu và yêu cầu đề tài

**Nội dung đề tài:**
> Không sử dụng bất kỳ các framework, viết chương trình bằng Python/Java/C# xây dựng các mô hình dự báo **Trung bình số học**, **Trung bình dịch chuyển (di động)**, **Trung bình dịch chuyển có trọng số**. Ứng dụng cho bài toán dự báo **số lượng sinh viên nhập học của Đại học Alabama**, **dự báo số người chết do tai nạn giao thông tại Bỉ**, **dự báo chỉ số TAIFEX Đài Loan**. Vẽ đồ thị so sánh các giá trị dự báo của các mô hình so với số liệu thực trên cùng một đồ thị. Tính các chỉ số **MSE**, **MAE/MAD**, **MAPE** và so sánh các mô hình dự báo dựa trên các thông số này.

**Mục tiêu thực hiện:**
1. Cài đặt hoàn toàn bằng **Python 3 thuần** (không dùng bất kỳ framework hay thư viện bên ngoài nào, bao gồm cả phần vẽ biểu đồ vector SVG).
2. Kiểm chứng tính chính xác của các công thức dự báo và chỉ số sai số đối chiếu trực tiếp với bài giảng (*Chương: Chuỗi thời gian và dự báo trên chuỗi thời gian*).
3. Chạy thực nghiệm trên cả 3 bộ dữ liệu, trực quan hóa kết quả trên cùng một đồ thị cho từng bộ dữ liệu, và so sánh khách quan các mô hình dựa trên 3 chỉ số MSE, MAE/MAD, MAPE.

---

## 2. Cơ sở lý thuyết

Cho chuỗi thời gian thực tế $A_1, A_2, \dots, A_N$. Giá trị dự báo cho kỳ $t$ được ký hiệu là $F_t$ (tính từ các quan sát quá khứ trước kỳ $t$), và sai số dự báo tại kỳ $t$ là $e_t = A_t - F_t$.

### 2.1. Các mô hình dự báo

1. **Trung bình số học (Arithmetic Average):**
   $$F_t = \frac{1}{t - 1}\sum_{i=1}^{t-1} A_i$$
2. **Trung bình dịch chuyển / di động bậc $n$ (`MA(n)`):**
   $$F_t = \frac{A_{t-1} + A_{t-2} + \dots + A_{t-n}}{n} = \frac{1}{n}\sum_{i=1}^{n} A_{t-i} \qquad (t \ge n + 1)$$
3. **Trung bình dịch chuyển có trọng số (`WMA`):**
   $$F_t = w_0 A_{t-1} + w_1 A_{t-2} + \dots + w_{n-1} A_{t-n}, \qquad \sum_{k=0}^{n-1} w_k = 1 \quad (w_k \ge 0)$$

Trong chương trình ([main.py](../main.py)), 6 cấu hình đại diện cho 3 nhóm mô hình được triển khai:
- `Trung bình số học`
- `MA(2)`, `MA(3)`, `MA(5)` (3 mức cửa sổ ngắn – trung bình – dài)
- `WMA(0.5, 0.3, 0.2)` (bộ trọng số chuẩn theo slide 18 bài giảng) và `WMA(0.7, 0.2, 0.1)` (nhấn mạnh mạnh hơn vào kỳ gần nhất theo nhận xét slide 19)

### 2.2. Các chỉ số đánh giá sai số

Trên tập $m$ kỳ đánh giá hợp lệ:

$$\text{MSE} = \frac{1}{m}\sum_{t} (A_t - F_t)^2, \qquad \text{MAE/MAD} = \frac{1}{m}\sum_{t} |A_t - F_t|, \qquad \text{MAPE (\%)} = \frac{100}{m}\sum_{t} \left|\frac{A_t - F_t}{A_t}\right|$$

---

## 3. Mô tả 3 bộ dữ liệu thực nghiệm

Các đặc trưng thống kê dưới đây được trích xuất trực tiếp từ 3 tệp dữ liệu gốc trong thư mục `data/`:

| Bộ dữ liệu | Tệp nguồn | Số quan sát ($N$) | Khoảng thời gian | Giá trị đầu → cuối (Biến động ròng) | Min (kỳ) | Max (kỳ) | Trung bình | $\overline{\lvert\Delta A_t\rvert}$ giữa 2 kỳ | Bước nhảy lớn nhất |
|---|---|---:|---|---|---:|---:|---:|---:|---|
| **Sinh viên nhập học ĐH Alabama** | `data/alabama.csv` | 22 | 1971–1992 | 13,055 → 18,876 (**+44.59%**) | 13,055 (1971) | 19,337 (1991) | 16,194.18 | 510.33 | +1,291.00 (1987→1988) |
| **Người chết vì TNGT tại Bỉ** | `data/car-belgium.txt` | 31 | 1974–2004 | 1,574 → 953 (**-39.45%**) | 953 (2004) | 1,644 (1978) | 1,377.61 | 78.10 | -187.00 (1994→1995) |
| **Chỉ số TAIFEX Đài Loan** | `data/taifex.txt` | 47 | Kỳ 1–47 | 7,552 → 6,787 (**-10.13%**) | 6,200 (kỳ 26) | 7,560 (kỳ 2) | 6,964.67 | 80.54 | +294.30 (kỳ 27→28) |

**Nhận xét đặc trưng dữ liệu:**
- **Đại học Alabama:** Xu thế tăng dài hạn khá mạnh (+44.59% trong 22 năm), xen kẽ nhịp điều chỉnh giảm nhẹ giai đoạn 1981–1985 rồi tăng tốc mạnh 1986–1991.
- **Tai nạn giao thông tại Bỉ:** Xu thế giảm dài hạn rõ rệt (-39.45% trong 31 năm), nhưng dao động qua từng năm khá thất thường (tỷ lệ biến động trung bình giữa 2 năm liên tiếp khoảng `5.7%` mức trung bình, cao hơn hẳn 2 bộ còn lại).
- **Chỉ số TAIFEX Đài Loan:** Giảm liên tục từ đỉnh `7,560` (kỳ 2) xuống đáy `6,200` (kỳ 26), sau đó bật tăng hồi phục mạnh (kỳ 27–30) và đi ngang dao động trong vùng `6,700–7,039` ở nửa sau chuỗi.

---

## 4. Thiết kế chương trình và kiểm thử

### 4.1. Kiến trúc không dùng framework
Chương trình được tổ chức thành các module độc lập, chỉ dùng thư viện chuẩn của Python (`csv`, `os`, `math`, `xml.sax.saxutils`, `unittest`):

- **`forecast/data_loader.py`:** Nạp file chuỗi thời gian, tự động nhận diện dòng gợi ý trục Y (`900,1700` ở Bỉ và `6200,7600` ở TAIFEX) và kiểm tra đủ số dòng khai báo.
- **`forecast/models.py`:** Cài đặt `arithmetic_average`, `moving_average`, `weighted_moving_average` (có kiểm tra điều kiện $\sum w_k = 1$), trả về chuỗi dự báo độ dài $N+1$ gồm cả dự báo cho kỳ tương lai $N+1$.
- **`forecast/metrics.py`:** Cài đặt `mse`, `mae`, `mape` với tham số `start` chung để đánh giá trên cùng một tập quan sát.
- **`forecast/plot.py`:** Tự tính bước chia trục đẹp, chuyển đổi tọa độ và xuất trực tiếp đồ thị chuẩn SVG gồm lưới, nhãn xoay 45°, đường thực tế, 6 đường dự báo với màu & kiểu nét phân biệt, đường phân tách vùng dự báo và ký hiệu ngôi sao cho kỳ tương lai.
- **`main.py`:** Chạy toàn bộ quy trình cho 3 bộ dữ liệu, in bảng so sánh ra console, xuất `output/results.csv`, `output/*_forecasts.csv` và `output/*.svg`.

### 4.2. Quy tắc đánh giá công bằng và kiểm thử đơn vị
- **Khoảng đánh giá chung (`start = 5`):** Do `MA(5)` là mô hình cần nhiều dữ liệu lịch sử nhất (bắt đầu dự báo từ kỳ thứ 6), chương trình đánh giá **tất cả 6 mô hình từ kỳ thứ 6 đến hết chuỗi** để đảm bảo mọi mô hình được so sánh công bằng trên đúng cùng một tập quan sát thực tế (Alabama: 17 điểm `1976–1992`; Bỉ: 26 điểm `1979–2004`; TAIFEX: 42 điểm `kỳ 6–47`).
- **Kiểm thử tự động (`tests/test_models.py`):** Chạy `python -m unittest discover -v tests` đạt **9/9 bài test pass** (khớp chính xác các ví dụ ở slide 14, 16, 18, 20–21 của bài giảng và kiểm tra nạp đúng cả 3 bộ dữ liệu).

---

## 5. Kết quả thực nghiệm và phân tích so sánh

Toàn bộ số liệu trong phần này được lấy trực tiếp từ kết quả chạy `python main.py` (lưu tại [output/results.csv](../output/results.csv) và các file `output/*_forecasts.csv`).

---

### 5.1. Bộ dữ liệu 1: Số lượng sinh viên nhập học Đại học Alabama

- **Khoảng đánh giá:** 1976–1992 (17 điểm) | **Kỳ dự báo tương lai:** Năm 1993

| Mô hình | MSE | MAE/MAD | MAPE (%) | Dự báo 1993 | Sai lệch lớn nhất (năm) |
|---|---:|---:|---:|---:|---|
| Trung bình số học | 4,129,702.73 | 1,660.24 | 9.38% | 16,194.18 | 3,605.32 (1990) |
| `MA(5)` | 1,917,841.26 | 1,204.47 | 7.02% | 18,932.20 | 2,709.80 (1989) |
| `MA(3)` | 1,105,022.22 | 880.73 | 5.15% | 19,180.33 | 2,148.00 (1988) |
| `WMA(0.5, 0.3, 0.2)` | 825,466.15 | 759.89 | 4.45% | 19,104.70 | 1,892.70 (1988) |
| `MA(2)` | 710,977.99 | 695.50 | 4.08% | 19,106.50 | 1,728.50 (1988) |
| **`WMA(0.7, 0.2, 0.1)` ★** | **597,992.71** | **634.20** | **3.72%** | **19,013.40** | **1,635.60 (1988)** |

**Trích bảng dự báo các năm gần nhất (1988–1993)** (*nguồn: [output/alabama_forecasts.csv](../output/alabama_forecasts.csv)*):

| Năm | Thực tế | Trung bình số học | MA(2) | MA(3) | MA(5) | WMA(0.5, 0.3, 0.2) | WMA(0.7, 0.2, 0.1) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1988 | 18,150 | 15,388.88 | 16,421.50 | 16,002.00 | 15,729.60 | 16,257.30 | 16,514.40 |
| 1989 | 18,970 | 15,542.28 | 17,504.50 | 16,997.67 | 16,260.20 | 17,329.50 | 17,675.20 |
| 1990 | 19,328 | 15,722.68 | 18,560.00 | 17,993.00 | 17,025.20 | 18,301.80 | 18,594.90 |
| 1991 | 19,337 | 15,902.95 | 19,149.00 | 18,816.00 | 17,858.20 | 18,985.00 | 19,138.60 |
| 1992 | 18,876 | 16,066.48 | 19,332.50 | 19,211.67 | 18,528.80 | 19,260.90 | 19,298.50 |
| **1993 (Dự báo)** | — | **16,194.18** | **19,106.50** | **19,180.33** | **18,932.20** | **19,104.70** | **19,013.40** |

![Đồ thị so sánh các mô hình dự báo - Đại học Alabama](../output/alabama.svg)

**Nhận xét:**
- **`WMA(0.7, 0.2, 0.1)` đạt kết quả tốt nhất trên cả 3 chỉ số:** giảm **85.52% MSE**, **61.80% MAE** và **60.36% MAPE** so với Trung bình số học; đồng thời giảm **15.89% MSE** và **8.81% MAE** so với mô hình đứng thứ hai là `MA(2)`.
- Đường `Trung bình số học` nằm thấp hơn hẳn đường thực tế từ năm 1986 trở đi (năm 1990 lệch tới `3,605.32` sinh viên) do vẫn kéo nặng mặt bằng cũ giai đoạn 1971–1975.
- Năm 1988 có cú nhảy tăng mạnh nhất (`+1,291` sinh viên) nên là năm gây sai số lớn nhất cho hầu hết các mô hình MA/WMA; `WMA(0.7, 0.2, 0.1)` bám lại đà tăng nhanh nhất. Dự báo cho năm 1993 là **`19,013.40` sinh viên** (phản ánh nhịp chững/giảm nhẹ của năm 1992 so với 1991).

---

### 5.2. Bộ dữ liệu 2: Số người chết do tai nạn giao thông tại Bỉ

- **Khoảng đánh giá:** 1979–2004 (26 điểm) | **Kỳ dự báo tương lai:** Năm 2005

| Mô hình | MSE | MAE/MAD | MAPE (%) | Dự báo 2005 | Sai lệch lớn nhất (năm) |
|---|---:|---:|---:|---:|---|
| Trung bình số học | 39,198.08 | 159.05 | 13.27% | 1,377.61 | 438.77 (2004) |
| `MA(5)` | 15,105.74 | 100.41 | 8.04% | 1,134.80 | 246.00 (1996) |
| `MA(3)` | 11,516.15 | 89.41 | 7.16% | 1,044.33 | 207.67 (1996) |
| `WMA(0.5, 0.3, 0.2)` | 9,740.04 | 84.42 | 6.70% | 1,016.00 | 185.70 (1996) |
| `MA(2)` | 9,917.87 | 83.77 | 6.63% | 994.00 | 199.50 (1996) |
| **`WMA(0.7, 0.2, 0.1)` ★** | **8,428.77** | **80.67** | **6.33%** | **988.60** | **169.70 (1995)** |

**Trích bảng dự báo các năm gần nhất (2000–2005)** (*nguồn: [output/belgium_forecasts.csv](../output/belgium_forecasts.csv)*):

| Năm | Thực tế | Trung bình số học | MA(2) | MA(3) | MA(5) | WMA(0.5, 0.3, 0.2) | WMA(0.7, 0.2, 0.1) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2000 | 1,253 | 1,424.31 | 1,198.50 | 1,182.33 | 1,179.40 | 1,183.70 | 1,180.90 |
| 2001 | 1,288 | 1,417.96 | 1,213.00 | 1,216.67 | 1,184.40 | 1,223.20 | 1,234.10 |
| 2002 | 1,145 | 1,413.32 | 1,270.50 | 1,238.00 | 1,217.60 | 1,254.50 | 1,269.50 |
| 2003 | 1,035 | 1,404.07 | 1,216.50 | 1,228.67 | 1,216.60 | 1,209.50 | 1,184.40 |
| 2004 | 953 | 1,391.77 | 1,090.00 | 1,156.00 | 1,178.80 | 1,118.60 | 1,082.30 |
| **2005 (Dự báo)** | — | **1,377.61** | **994.00** | **1,044.33** | **1,134.80** | **1,016.00** | **988.60** |

![Đồ thị so sánh các mô hình dự báo - Tai nạn giao thông tại Bỉ](../output/belgium.svg)

**Nhận xét:**
- **`WMA(0.7, 0.2, 0.1)` tiếp tục đứng đầu tuyệt đối trên cả 3 tiêu chí:** giảm **78.50% MSE**, **49.28% MAE** và **52.31% MAPE** so với Trung bình số học; giảm **13.46% MSE** và **4.45% MAE** so với `WMA(0.5, 0.3, 0.2)`.
- Giai đoạn 2001–2004 số người chết giảm rất nhanh (`1,288 → 953`), khiến `Trung bình số học` lệch tới `438.77` người ở năm 2004 và dự báo năm 2005 ở mức phi thực tế (`1,377.61`). Trong khi đó, `WMA(0.7, 0.2, 0.1)` bám sát đà giảm và dự báo năm 2005 là **`988.60` người**.
- **Điểm đáng chú ý giữa `MA(2)` và `WMA(0.5, 0.3, 0.2)`:** `MA(2)` tốt hơn nhẹ về `MAE` (`83.77` vs `84.42`) và `MAPE` (`6.63%` vs `6.70%`), nhưng `WMA(0.5, 0.3, 0.2)` lại có `MSE` thấp hơn (`9,740.04` vs `9,917.87`) do phân tán trọng số trên 3 năm giúp làm dịu các cú sụt giảm đột ngột (như năm 1995–1996) vốn bị MSE phạt bình phương rất mạnh.

---

### 5.3. Bộ dữ liệu 3: Chỉ số TAIFEX Đài Loan

- **Khoảng đánh giá:** Kỳ 6–47 (42 điểm) | **Kỳ dự báo tương lai:** Kỳ 48

| Mô hình | MSE | MAE/MAD | MAPE (%) | Dự báo kỳ 48 | Sai lệch lớn nhất (kỳ) |
|---|---:|---:|---:|---:|---|
| Trung bình số học | 126,109.65 | 278.28 | 4.14% | 6,964.67 | 925.68 (kỳ 26) |
| `MA(5)` | 30,114.80 | 131.69 | 1.94% | 6,838.80 | 368.80 (kỳ 30) |
| `MA(3)` | 20,060.36 | 105.80 | 1.56% | 6,811.00 | 353.10 (kỳ 28) |
| `WMA(0.5, 0.3, 0.2)` | 16,590.13 | 96.08 | 1.41% | 6,803.30 | 349.90 (kỳ 28) |
| `MA(2)` | 15,272.09 | 91.03 | 1.34% | 6,796.50 | 395.90 (kỳ 28) |
| **`WMA(0.7, 0.2, 0.1)` ★** | **14,247.18** | **87.24** | **1.28%** | **6,796.10** | **332.26 (kỳ 28)** |

**Trích bảng dự báo vùng đảo chiều đáy (kỳ 26–29) và giai đoạn cuối (kỳ 44–48)** (*nguồn: [output/taifex_forecasts.csv](../output/taifex_forecasts.csv)*):

| Kỳ | Thực tế | Trung bình số học | MA(2) | MA(3) | MA(5) | WMA(0.5, 0.3, 0.2) | WMA(0.7, 0.2, 0.1) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 26 | 6,200.00 | 7,125.68 | 6,419.50 | 6,468.33 | 6,565.60 | 6,450.90 | 6,439.40 |
| 27 | 6,403.20 | 7,090.08 | 6,315.00 | 6,346.33 | 6,466.60 | 6,310.80 | 6,266.90 |
| 28 | 6,697.50 | 7,064.64 | 6,301.60 | 6,344.40 | 6,401.64 | 6,347.60 | 6,365.24 |
| 29 | 6,722.30 | 7,051.53 | 6,550.35 | 6,433.57 | 6,427.94 | 6,509.71 | 6,588.89 |
| … | … | … | … | … | … | … | … |
| 44 | 6,871.00 | 6,977.57 | 6,871.00 | 6,889.33 | 6,913.60 | 6,885.80 | 6,886.00 |
| 45 | 6,840.00 | 6,975.15 | 6,880.50 | 6,871.00 | 6,880.00 | 6,872.90 | 6,872.90 |
| 46 | 6,806.00 | 6,972.15 | 6,855.50 | 6,867.00 | 6,875.80 | 6,859.30 | 6,851.20 |
| 47 | 6,787.00 | 6,968.53 | 6,823.00 | 6,839.00 | 6,851.80 | 6,829.20 | 6,819.30 |
| **48 (Dự báo)** | — | **6,964.67** | **6,796.50** | **6,811.00** | **6,838.80** | **6,803.30** | **6,796.10** |

![Đồ thị so sánh các mô hình dự báo - Chỉ số TAIFEX Đài Loan](../output/taifex.svg)

**Nhận xét:**
- **`WMA(0.7, 0.2, 0.1)` dẫn đầu trên cả 3 chỉ số** với `MAPE` chỉ **`1.28%`** (`MAE = 87.24` điểm), giảm **88.70% MSE** và **68.65% MAE** so với Trung bình số học, và giảm **14.12% MSE** so với `WMA(0.5, 0.3, 0.2)`.
- Tại nhịp đảo chiều mạnh từ đáy `6,200` (kỳ 26) tăng vọt lên `6,697.5` (kỳ 28, nhảy `+294.3` điểm), `WMA(0.7, 0.2, 0.1)` có sai lệch đỉnh thấp nhất (`332.26` điểm so với `395.90` của `MA(2)`) và tiến sát lên `6,588.89` ngay kỳ 29 — sát giá trị thực tế (`6,722.30`) nhất trong tất cả các mô hình.
- Dự báo kỳ 48 của `WMA(0.7, 0.2, 0.1)` là **`6,796.10` điểm** (rất sát `MA(2)` là `6,796.50`), phản ánh đúng chuỗi giảm nhẹ liên tiếp từ kỳ 44 đến kỳ 47 (`6,871 → 6,787`).

---

## 6. Tổng hợp so sánh chéo giữa các mô hình và bộ dữ liệu

| Thứ hạng chung | Mô hình | Alabama MAPE | Bỉ MAPE | TAIFEX MAPE | Đánh giá tổng quan |
|---:|---|---:|---:|---:|---|
| **1** | **`WMA(0.7, 0.2, 0.1)`** | **3.72%** | **6.33%** | **1.28%** | **Tốt nhất tuyệt đối** trên cả 3 bộ dữ liệu và cả 3 chỉ số MSE, MAE, MAPE. |
| **2** | **`MA(2)`** | 4.08% | 6.63% | 1.34% | Rất cạnh tranh nhờ cửa sổ ngắn; đứng thứ 2 về MAE/MAPE ở cả 3 tập (riêng MSE ở Bỉ nhường `WMA(0.5, 0.3, 0.2)`). |
| **3** | **`WMA(0.5, 0.3, 0.2)`** | 4.45% | 6.70% | 1.41% | Cân bằng tốt; vượt trội rõ rệt so với `MA(3)` trên cùng cửa sổ 3 kỳ (giảm 15–25% MSE). |
| **4** | **`MA(3)`** | 5.15% | 7.16% | 1.56% | Ổn định nhưng bị trễ hơn rõ rệt so với `MA(2)` và 2 mô hình `WMA`. |
| **5** | **`MA(5)`** | 7.02% | 8.04% | 1.94% | Làm trơn mạnh nên độ trễ lớn (3 kỳ), kém phù hợp khi chuỗi có xu hướng tăng/giảm. |
| **6** | **Trung bình số học** | 9.38% | 13.27% | 4.14% | Sai số cao nhất ở mọi bộ dữ liệu vì không thích nghi với sự dịch chuyển xu thế. |

**So sánh giữa 3 bài toán (qua chỉ số MAPE không phụ thuộc đơn vị):**
- **TAIFEX dễ dự báo ngắn hạn nhất** (`MAPE = 1.28%`) vì mức giá trị lớn (~`6,965`) trong khi biến động tương đối giữa 2 phiên liên tiếp khá nhỏ (~`1.16%`).
- **Đại học Alabama** có mức sai số trung bình (`MAPE = 3.72%`) do xu hướng tăng khá mượt nhưng tốc độ tăng mạnh ở giai đoạn 1986–1990.
- **Tai nạn giao thông tại Bỉ** có sai số tương đối cao nhất (`MAPE = 6.33%`) vì biên độ dao động ngẫu nhiên giữa các năm lớn so với giá trị nền (~`5.7%` mỗi năm) kết hợp xu hướng giảm mạnh về cuối chuỗi.

---

## 7. Kết luận và hướng phát triển

### 7.1. Kết luận
1. Dự án đã hoàn thành đầy đủ mọi yêu cầu của Đề tài 1 bằng **100% Python thuần không dùng framework**, từ đọc dữ liệu, cài đặt mô hình, tính chỉ số sai số, kiểm thử tự động đến vẽ đồ thị vector SVG.
2. Kết quả thực nghiệm trên cả 3 bộ dữ liệu chứng minh tính nhất quán với lý thuyết bài giảng:
   - Nhóm **WMA** (đặc biệt là `WMA(0.7, 0.2, 0.1)`) cho hiệu quả dự báo tốt nhất khi chuỗi có xu hướng và biến động dịch chuyển theo thời gian.
   - Trong nhóm **MA**, cửa sổ nhỏ (`MA(2)`) cho sai số thấp hơn nhiều so với cửa sổ lớn (`MA(3)`, `MA(5)`).
   - **Trung bình số học** chỉ phù hợp với chuỗi ổn định quanh mức trung bình cố định và không nên dùng cho các chuỗi có xu thế rõ rệt như 3 bộ dữ liệu của đề tài.

### 7.2. Hạn chế và hướng phát triển
- Cả 3 mô hình trong Đề tài 1 đều thuộc nhóm **trung bình đơn giản**, nên khi chuỗi đang tăng hoặc giảm đều vẫn luôn tồn tại một độ trễ nhất định (giá trị dự báo luôn nằm trong khoảng của các kỳ trước, chưa ngoại suy được độ dốc xu hướng).
- **Hướng mở rộng:** Cài đặt thêm các mô hình có thành phần xu thế trong các phần tiếp theo của bài giảng như **Trung bình di động kép (`DMA`)**, **San bằng số mũ bậc 2 / Holt**, hoặc kết hợp tối ưu hóa tự động bộ trọng số WMA bằng tìm kiếm lưới (*Grid Search*) trên tập kiểm định chuỗi thời gian.
