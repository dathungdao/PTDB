# Hướng dẫn học & ôn tập — Dự báo trên chuỗi thời gian (Đề tài 1)

Tài liệu này giúp bạn nắm vững lý thuyết từ bài giảng môn **Phân tích dự báo** (*Chương: Chuỗi thời gian và dự báo trên chuỗi thời gian*), biết cách tính tay từng bước, hiểu rõ cách ánh xạ công thức toán sang mã nguồn Python thuần trong dự án `PTDB`, và chuẩn bị sẵn cho buổi vấn đáp bảo vệ đề tài.

---

## 1. Lộ trình học khuyến nghị

1. **Bước 1 — Hiểu bản chất chuỗi thời gian (15 phút):** Nắm khái niệm, 4 thành phần cấu thành ($T, S, C, U$) và lý do vì sao chuỗi có xu hướng khác với chuỗi ổn định.
2. **Bước 2 — Thuộc công thức & tự tính tay (30 phút):** Làm lại 3 ví dụ mẫu từ slide bài giảng và tự tính 6 năm đầu bộ dữ liệu Đại học Alabama rồi đối chiếu với `output/alabama_forecasts.csv`.
3. **Bước 3 — Đọc hiểu mã nguồn theo luồng chạy (30 phút):** Đọc lần lượt `data_loader.py` → `models.py` → `metrics.py` → `main.py` → `plot.py` → `tests/test_models.py`.
4. **Bước 4 — Hiểu cách chọn tham số & luyện vấn đáp (20 phút):** Đọc thêm [GIAI_THICH_TRONG_SO.md](GIAI_THICH_TRONG_SO.md) và tự trả lời bộ câu hỏi vấn đáp ở Mục 6.

---

## 2. Kiến thức nền tảng về chuỗi thời gian

### 2.1. Khái niệm (Slide 2–5)
- **Chuỗi thời gian** (*Time Series*) là tập hợp các giá trị của một chỉ tiêu thống kê được sắp xếp theo thứ tự thời gian, ký hiệu $A_1, A_2, \dots, A_N$ (hoặc $Y_1, Y_2, \dots, Y_N$).
- Gồm 2 thành phần:
  - **Thời gian ($t$):** ngày, tuần, tháng, quý, năm... (Alabama & Bỉ tính theo năm; TAIFEX theo phiên/kỳ 1..47).
  - **Mức độ ($A_t$):** trị số thực tế tại thời kỳ $t$.
- Dạng tổng quát phân rã:
  $$F_t = f(T_t, S_t, C_t, U_t)$$
  Trong đó:
  - **$T_t$ (Xu thế — Trend):** sự tăng hoặc giảm dài hạn (ví dụ: sinh viên Alabama có xu thế tăng; số người chết vì TNGT tại Bỉ có xu thế giảm).
  - **$S_t$ (Mùa vụ — Seasonal):** biến động lặp lại đều đặn theo chu kỳ ngắn (tháng, quý...).
  - **$C_t$ (Chu kỳ — Cyclical):** dao động lên xuống kéo dài nhiều năm.
  - **$U_t$ (Ngẫu nhiên — Irregular/Noise):** biến động bất thường, không theo quy luật.

> **Điểm mấu chốt để học phần sau:** Cả 3 mô hình trong Đề tài 1 đều là các phương pháp dự báo đơn giản dựa trên trung bình lịch sử. Chúng làm trơn nhiễu $U_t$ tốt, nhưng **không có tham số xu thế tường minh** và **không thích hợp cho dữ liệu có tính mùa vụ mạnh**.

---

## 3. Ba mô hình dự báo cốt lõi & Ví dụ tính tay

Trong toàn bộ dự án, ta quy ước:
- $A_t$: giá trị **thực tế** ở kỳ $t$.
- $F_t$: giá trị **dự báo** cho kỳ $t$, chỉ được tính từ các giá trị thực tế đã biết ở quá khứ ($A_1, \dots, A_{t-1}$).
- Kỳ tương lai $N+1$ được dự báo là $F_{N+1}$.

### 3.1. Trung bình số học (Arithmetic Average — Slide 10–11, 20–21)

**Công thức:** Dự báo cho kỳ $t$ bằng trung bình cộng của **tất cả** các kỳ thực tế trước đó:
$$F_t = \frac{A_1 + A_2 + \dots + A_{t-1}}{t - 1} = \frac{1}{t - 1}\sum_{i=1}^{t-1} A_i$$

**Đặc điểm:**
- **Ưu điểm:** Rất đơn giản, san phẳng tốt các biến động ngẫu nhiên.
- **Nhược điểm:** Mỗi kỳ quá khứ (dù rất cũ) đều có trọng số ngang bằng kỳ mới nhất ($\frac{1}{t-1}$). Khi chuỗi có xu hướng tăng/giảm dài hạn, giá trị dự báo luôn bị kéo lùi về mức trung bình cũ → **độ trễ rất lớn**.
- **Thích hợp:** Dữ liệu ổn định quanh một hằng số, biến động ngẫu nhiên, không có xu hướng hay mùa vụ.

**Ví dụ tính tay trên dữ liệu Đại học Alabama (1971–1975):**
- 1971 ($A_1 = 13055$): Chưa có dữ liệu trước đó → chưa dự báo (`None`).
- 1972 ($A_2 = 13563$): $F_2 = 13055 / 1 = 13055.00$
- 1973 ($A_3 = 13867$): $F_3 = (13055 + 13563) / 2 = 13309.00$
- 1974 ($A_4 = 14696$): $F_4 = (13055 + 13563 + 13867) / 3 = 13495.00$
- 1975 ($A_5 = 15460$): $F_5 = (13055 + 13563 + 13867 + 14696) / 4 = 13795.25$

> **Lưu ý khi đối chiếu slide 21:** Ở ví dụ bảng slide 21 (24 tháng), cột Trung bình số học bỏ trống cả tháng 1 và tháng 2, bắt đầu tính từ tháng 3 ($F_3 = (34+44)/2 = 39$), nhờ đó tổng sai số tuyệt đối trên 22 tháng là `166.57` (làm tròn `167`) và `MAD = 7.57`. Trong code `forecast/models.py`, `arithmetic_average` tính từ kỳ 2 theo công thức tổng quát; khi so sánh mô hình ở `main.py`, tất cả mô hình đều đánh giá chung từ kỳ thứ 6 (`start = 5`) nên không ảnh hưởng đến bảng xếp hạng.

---

### 3.2. Trung bình dịch chuyển / di động (Moving Average — `MA(n)`, Slide 12–16)

**Công thức:** Chỉ lấy trung bình cộng của **$n$ kỳ gần nhất** trước kỳ $t$:
$$F_t = \frac{A_{t-1} + A_{t-2} + \dots + A_{t-n}}{n} = \frac{1}{n}\sum_{i=1}^{n} A_{t-i} \qquad (t \ge n + 1)$$

**Đặc điểm:**
- **Ưu điểm:** Loại bỏ ảnh hưởng của dữ liệu quá cũ, dung hòa giữa mô hình Thô ($n=1$) và Trung bình số học (dùng toàn bộ quá khứ).
- **Nhược điểm:** Vẫn bị trễ pha khi dữ liệu có xu hướng tăng/giảm mạnh ($n$ càng lớn càng trễ, nhưng $n$ quá nhỏ thì dễ bị nhiễu). Slide 13 nhấn mạnh: *khi có giá trị đột biến, nên dùng $n$ ở mức thấp*.

**Ví dụ tính tay khớp slide 14 (`MA(3)`):**
- Dữ liệu doanh thu 2003–2007: `20, 24, 22, 26, 25`.
- $F_{2006} = (20 + 24 + 22)/3 = 22.00$
- $F_{2007} = (24 + 22 + 26)/3 = 24.00$
- $F_{2008} = (22 + 26 + 25)/3 = 24.33$

**Ví dụ tính tay `MA(2)` trên dữ liệu Alabama:**
- 1971, 1972: chưa đủ 2 kỳ trước đó → `None`.
- 1973: $F_{1973} = (13055 + 13563)/2 = 13309.00$
- 1974: $F_{1974} = (13563 + 13867)/2 = 13715.00$
- 1993 (dự báo tương lai): $F_{1993} = (19337 + 18876)/2 = 19106.50$

---

### 3.3. Trung bình dịch chuyển có trọng số (Weighted Moving Average — `WMA`, Slide 17–19)

**Công thức:** Gán trọng số $w_0, w_1, \dots, w_{n-1}$ cho $n$ kỳ gần nhất, sao cho kỳ càng gần có trọng số càng lớn và tổng các trọng số bằng 1:
$$F_t = w_0 A_{t-1} + w_1 A_{t-2} + \dots + w_{n-1} A_{t-n}, \qquad \sum_{k=0}^{n-1} w_k = 1 \quad (w_k \ge 0)$$

> **Cẩn thận thứ tự trọng số!** $w_0$ luôn nhân với kỳ **gần nhất** $A_{t-1}$, còn $w_{n-1}$ nhân với kỳ **xa nhất** trong cửa sổ $A_{t-n}$. Đây là lỗi sinh viên hay viết ngược nhất!

**Ví dụ tính tay khớp slide 18 (`WMA(0.5, 0.3, 0.2)`):**
- Tuần 1 = `650`, Tuần 2 = `678`, Tuần 3 = `720`.
- $F_4 = 0.5 \times 720 + 0.3 \times 678 + 0.2 \times 650 = 360 + 203.4 + 130 = 693.4$

**Ví dụ tính tay `WMA(0.7, 0.2, 0.1)` trên dữ liệu Alabama:**
- Năm 1974 (từ 1971=`13055`, 1972=`13563`, 1973=`13867`):
  $$F_{1974} = 0.7 \times 13867 + 0.2 \times 13563 + 0.1 \times 13055 = 9706.9 + 2712.6 + 1305.5 = 13725.00$$
- Năm 1993 (dự báo tương lai, từ 1990=`19328`, 1991=`19337`, 1992=`18876`):
  $$F_{1993} = 0.7 \times 18876 + 0.2 \times 19337 + 0.1 \times 19328 = 13213.2 + 3867.4 + 1932.8 = 19013.40$$

---

## 4. Các chỉ số đánh giá sai số dự báo

Gọi sai số tại kỳ $t$ là $e_t = A_t - F_t$, và $m$ là số kỳ được dùng để đánh giá:

| Chỉ số | Công thức | Đơn vị | Ý nghĩa & Lưu ý khi so sánh |
|---|---|---|---|
| **MSE** (*Mean Squared Error*) | $\displaystyle \text{MSE} = \frac{1}{m}\sum_{t} (A_t - F_t)^2$ | $(\text{đơn vị } A)^2$ | Bình phương sai số → **phạt rất nặng các sai số lớn (điểm đột biến)**. Giá trị càng nhỏ càng tốt. |
| **MAE / MAD** (*Mean Absolute Error / Deviation*) | $\displaystyle \text{MAE} = \frac{1}{m}\sum_{t} \lvert A_t - F_t\rvert$ | Cùng đơn vị với $A$ | Sai lệch tuyệt đối trung bình, dễ hiểu trực quan (ví dụ: sai trung bình `634.20` sinh viên). |
| **MAPE** (*Mean Absolute Percentage Error*) | $\displaystyle \text{MAPE} = \frac{100\%}{m}\sum_{t} \left\lvert\frac{A_t - F_t}{A_t}\right\rvert$ | `%` | Sai số tương đối theo phần trăm, **không phụ thuộc đơn vị đo**, dùng để so sánh độ chính xác giữa các bài toán khác nhau (Alabama ~`3.72%`, Bỉ ~`6.33%`, TAIFEX ~`1.28%`). Yêu cầu $A_t \neq 0$. |

### Nguyên tắc so sánh công bằng (`start = 5`)
Trong dự án, `MA(2)` có dự báo từ kỳ 3, `MA(3)` và `WMA` có từ kỳ 4, còn `MA(5)` chỉ có từ kỳ 6. Nếu mỗi mô hình tính sai số trên một tập kỳ khác nhau thì sự so sánh sẽ thiếu công bằng (vì các kỳ đầu có thể dễ hoặc khó dự báo hơn). Do đó `main.py` lấy mốc chung:
```python
start = max(MA_N + [len(w) for w in WMA_WEIGHTS])  # = 5 (0-based, tức kỳ thứ 6)
```
Mọi mô hình đều được chấm điểm trên **cùng một tập quan sát thực tế** (`len(A) - 5` điểm).

---

## 5. Bản đồ đọc hiểu mã nguồn `PTDB`

### 5.1. Ánh xạ chỉ số toán học (1-based) sang Python (0-based)
Đây là phần quan trọng nhất khi đọc code chuỗi thời gian:

| Khái niệm | Ký hiệu toán học | Trong Python (`A` dài `N`, `F` dài `N + 1`) |
|---|---|---|
| Kỳ đầu tiên | $A_1, F_1$ | `A[0]`, `F[0]` (luôn là `None`) |
| Kỳ thứ $k$ ($1 \le k \le N$) | $A_k, F_k$ | `A[k - 1]`, `F[k - 1]` |
| $n$ kỳ ngay trước kỳ $i$ (0-based) | $A_{t-n}, \dots, A_{t-1}$ | Slice `A[i - n : i]` (gồm đúng `n` phần tử) |
| Kỳ cách $k+1$ bước về trước | $A_{t-1-k}$ | `A[i - 1 - k]` (với `k = 0, 1, ..., n-1`) |
| Dự báo kỳ tương lai | $F_{N+1}$ | `F[N]` hay `F[-1]` |

### 5.2. Vai trò từng file mã nguồn

1. **`forecast/data_loader.py` — Đọc dữ liệu:**
   - Dòng 1 của file dữ liệu là `n,c` (`n` = số dòng quan sát).
   - Nếu sau dòng 1 còn `n + 1` dòng thì dòng 2 là khoảng gợi ý trục Y `ymin,ymax` (áp dụng cho `car-belgium.txt` và `taifex.txt`); nếu còn đúng `n` dòng thì không có `y_range` (`alabama.csv`).
   - Trả về `(labels, values, y_range)`.
2. **`forecast/models.py` — Cài đặt các mô hình:**
   - `arithmetic_average(A)`: dùng biến cộng dồn `total` để tính $O(N)$ thay vì cộng lại từ đầu mỗi bước.
   - `moving_average(A, n)`: duyệt `i` từ `n` đến `len(A)`, tính `sum(A[i - n : i]) / n`.
   - `weighted_moving_average(A, weights)`: kiểm tra `abs(sum(weights) - 1.0) <= 1e-9`, sau đó tính `sum(w * A[i - 1 - k] for k, w in enumerate(weights))`.
   - `naive(A)`: giữ lại để kiểm thử chéo với slide 21.
3. **`forecast/metrics.py` — Tính MSE, MAE/MAD, MAPE:**
   - Hàm trợ giúp `_pairs(A, F, start)` lọc các cặp `(A[i], F[i])` hợp lệ từ `start` đến `len(A) - 1` (tự động bỏ qua `F[-1]` là kỳ tương lai chưa có giá trị thực, và bỏ qua các giá trị `None`).
4. **`forecast/plot.py` — Vẽ đồ thị SVG không dùng framework:**
   - Tự tính bước chia trục Y "đẹp" (`1, 2, 2.5, 5 × 10^k` trong `_nice_step`, `_nice_axis`).
   - Chuyển tọa độ dữ liệu $(i, v)$ sang tọa độ pixel $(x, y)$ bằng phép ánh xạ tuyến tính `sx(i)`, `sy(v)` (lưu ý trục Y trong SVG hướng xuống dưới nên `sy(v) = TOP + (y1 - v) * PLOT_H / (y1 - y0)`).
   - Vẽ các đường dự báo trước, đường `Thực tế` sau để đường thực tế nổi rõ trên cùng; đánh dấu kỳ dự báo tương lai bằng ngôi sao (`_star`).
5. **`main.py` — Điều phối toàn bộ chương trình:**
   - Định nghĩa danh sách `DATASETS`, `MA_N`, `WMA_WEIGHTS`.
   - Chạy lần lượt 3 bộ dữ liệu, in bảng so sánh, tìm mô hình tốt nhất theo từng chỉ số bằng `min(rows, key=...)`, ghi `output/*_forecasts.csv`, `output/results.csv` và vẽ `output/*.svg`.
6. **`tests/test_models.py` — Kiểm thử tự động:**
   - 9 bài test kiểm tra lại toàn bộ ví dụ trong slide 14, 16, 18, 20–21 và kiểm tra bộ nạp dữ liệu cho 3 file gốc.

---

## 6. Bài tập tự luyện & Câu hỏi vấn đáp thường gặp

### Bài tập tự kiểm tra
1. Tự tính bằng tay dự báo cho **năm 2005** của dữ liệu tai nạn giao thông tại Bỉ (`2002: 1145`, `2003: 1035`, `2004: 953`) bằng `MA(2)`, `MA(3)`, `WMA(0.5, 0.3, 0.2)`, `WMA(0.7, 0.2, 0.1)` và đối chiếu với dòng cuối của `output/belgium_forecasts.csv` (`994.0`, `1044.33`, `1016.0`, `988.6`).
2. Thử thêm `MA(4)` vào `MA_N` trong `main.py`, chạy lại `python main.py` và kiểm tra xem sai số của `MA(4)` có nằm đúng giữa `MA(3)` và `MA(5)` hay không.
3. Thử truyền một bộ trọng số có tổng khác 1 (ví dụ `(0.6, 0.3, 0.2)`) vào `weighted_moving_average` để quan sát ngoại lệ `ValueError`.

### Câu hỏi vấn đáp bảo vệ đề tài (kèm gợi ý trả lời)

- **Câu 1: Tại sao không dùng `matplotlib` mà vẫn vẽ được đồ thị?**
  > Vì đề tài yêu cầu *không sử dụng bất kỳ framework nào*. Dự án tự cài đặt module `forecast/plot.py` bằng Python thuần để sinh trực tiếp mã XML của chuẩn đồ họa vector **SVG** (trục, lưới, nhãn, đường gấp khúc, ngôi sao dự báo, chú thích), có thể mở trên mọi trình duyệt mà không vỡ nét.
- **Câu 2: Tại sao trên cả 3 bộ dữ liệu, mô hình Trung bình số học luôn có sai số cao nhất?**
  > Vì Trung bình số học chỉ phù hợp với chuỗi ổn định quanh một mức trung bình không đổi (slide 11). Trong khi đó, cả 3 bộ dữ liệu đều có xu hướng rõ rệt (Alabama tăng `+44.59%`, Bỉ giảm `-39.45%`, TAIFEX giảm sâu từ `7560` xuống `6200` rồi hồi phục quanh `6800`). Việc cộng dồn toàn bộ lịch sử với trọng số bằng nhau khiến dự báo bị trễ rất nặng.
- **Câu 3: Tại sao `WMA(0.7, 0.2, 0.1)` tốt hơn `MA(2)`, `MA(3)`, `MA(5)` và `WMA(0.5, 0.3, 0.2)`?**
  > Vì nó đặt tới `70%` trọng số vào kỳ gần nhất nên có độ trễ trung bình nhỏ nhất (`1.4` kỳ, thấp hơn cả `MA(2)` là `1.5` kỳ), giúp bám sát xu hướng nhanh hơn, đồng thời vẫn giữ `30%` trọng số cho 2 kỳ trước (`0.2` và `0.1`) để lọc bớt nhiễu ngẫu nhiên. (Xem phân tích chi tiết tại [GIAI_THICH_TRONG_SO.md](GIAI_THICH_TRONG_SO.md).)
- **Câu 4: Tại sao trong `main.py` đánh giá sai số từ kỳ thứ 6 (`start = 5`) thay vì từ kỳ đầu tiên có dự báo của từng mô hình?**
  > Để đảm bảo **so sánh công bằng** trên đúng cùng một tập quan sát thực tế (Alabama: 17 năm 1976–1992; Bỉ: 26 năm 1979–2004; TAIFEX: 42 kỳ 6–47), tránh việc mô hình có độ trễ khởi động ngắn hơn bị đánh giá trên tập điểm khác mô hình `MA(5)`.
- **Câu 5: Khi nào nên nhìn vào MSE, MAE và MAPE?**
  > Dùng **MAE** để hiểu sai lệch trung bình thực tế theo đúng đơn vị bài toán; dùng **MSE** khi muốn phạt nặng các dự báo lệch lớn bất thường; dùng **MAPE** khi muốn đánh giá độ chính xác theo % và so sánh chéo giữa nhiều bộ dữ liệu có thang đo khác nhau.
