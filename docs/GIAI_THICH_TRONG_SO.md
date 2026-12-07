# Giải thích cách chọn và ý nghĩa của các tham số & trọng số trong các thuật toán dự báo

Tài liệu này phân tích bản chất toán học của **trọng số** và **độ dài cửa sổ ($n$)** trong cả 3 mô hình của Đề tài 1, lý giải vì sao dự án lựa chọn các cấu hình `MA(2)`, `MA(3)`, `MA(5)`, `WMA(0.5, 0.3, 0.2)`, `WMA(0.7, 0.2, 0.1)`, và đối chiếu trực tiếp với kết quả thực nghiệm trên 3 bộ dữ liệu.

---

## 1. Góc nhìn thống nhất: Cả 3 thuật toán đều là mô hình gán trọng số cho quá khứ

Mọi mô hình dự báo trung bình trong Đề tài 1 đều có thể viết dưới cùng một dạng tổng quát — **tổ hợp tuyến tính lồi của các giá trị quá khứ**:

$$F_t = \sum_{k=1}^{t-1} w_{t,k}\, A_{t-k}, \qquad \text{với } w_{t,k} \ge 0 \text{ và } \sum_{k=1}^{t-1} w_{t,k} = 1$$

Điểm khác biệt duy nhất giữa 3 thuật toán chính là **cách phân bổ trọng số $w$ cho quá khứ**:

| Thuật toán | Cách phân bổ trọng số | Ký ức quá khứ sử dụng |
|---|---|---|
| **Trung bình số học (AA)** | $w_1 = w_2 = \dots = w_{t-1} = \dfrac{1}{t-1}$ | Toàn bộ lịch sử từ kỳ đầu tiên, coi kỳ cũ nhất quan trọng ngang kỳ mới nhất. |
| **Trung bình dịch chuyển `MA(n)`** | $w_1 = \dots = w_n = \dfrac{1}{n}$; các kỳ cũ hơn $= 0$ | Chỉ giữ $n$ kỳ gần nhất, gán trọng số **bằng nhau** trong cửa sổ $n$. |
| **Trung bình dịch chuyển có trọng số `WMA(w)`** | $w_0 > w_1 > \dots > w_{n-1} > 0$; các kỳ cũ hơn $= 0$ | Chỉ giữ $n$ kỳ gần nhất, nhưng **ưu tiên trọng số lớn hơn** cho các kỳ càng gần hiện tại. |

> **Liên hệ mở rộng trong bài giảng:**
> - Khi `MA(1)` (hoặc `WMA(1.0)`), ta thu được **mô hình Thô (Naïve)**: $F_t = A_{t-1}$ (Slide 6).
> - Khi cho trọng số giảm dần theo hàm mũ vô hạn $w_k = \alpha(1-\alpha)^{k-1}$, ta thu được **San bằng số mũ đơn** ở phần sau của bài giảng (Slide 60–62).

---

## 2. Ý nghĩa toán học của các ràng buộc trọng số

### 2.1. Tại sao tổng trọng số bắt buộc phải bằng 1 ($\sum w_i = 1$)?
Giả sử chuỗi dữ liệu đứng yên ở mức hằng số $A_t = C$ với mọi $t$. Khi đó:
$$F_t = \sum_{k=0}^{n-1} w_k C = C \sum_{k=0}^{n-1} w_k$$
- Nếu $\sum w_k = 1 \Rightarrow F_t = C$: mô hình **không bị chệch thang đo (unbiased)**.
- Nếu $\sum w_k < 1$ (ví dụ `0.8`), dự báo sẽ luôn bị hụt đi `20%` dù dữ liệu không hề thay đổi.
- Nếu $\sum w_k > 1$ (ví dụ `1.2`), dự báo sẽ luôn phóng đại thêm `20%`.

Đó là lý do trong `forecast/models.py`, hàm `weighted_moving_average` bắt buộc kiểm tra `abs(sum(weights) - 1.0) <= 1e-9` trước khi tính toán.

### 2.2. Tại sao trọng số nên không âm ($w_k \ge 0$) và giảm dần ($w_0 \ge w_1 \ge \dots \ge w_{n-1}$)?
- **$w_k \ge 0$:** Đảm bảo giá trị dự báo $F_t$ luôn nằm giữa giá trị nhỏ nhất và lớn nhất của $n$ kỳ gần nhất (tính chất bao lồi), tránh hiện tượng ngoại suy quá đà hoặc sinh ra giá trị âm vô lý (ví dụ số sinh viên nhập học âm).
- **$w_0 \ge w_1 \ge \dots \ge w_{n-1}$:** Phản ánh trực giác kinh tế – thống kê ở Slide 19 & 59: **quan sát càng gần thời điểm hiện tại càng phản ánh sát trạng thái và xu hướng mới nhất của hệ thống**; quan sát càng xa về quá khứ càng ít thông tin cập nhật.

---

## 3. Hai đại lượng đo lường bản chất của một bộ trọng số

Để hiểu sâu vì sao bộ trọng số này tốt hơn bộ trọng số kia, ta xét hai đại lượng toán học đặc trưng của mọi bộ trọng số $w = (w_0, w_1, \dots, w_{n-1})$:

### 3.1. Độ trễ hiệu dụng trung bình ($\bar{\tau}$ — *Effective Lag*)
$$\bar{\tau} = \sum_{k=0}^{n-1} (k + 1)\, w_k$$

- **Ý nghĩa:** Cho biết giá trị dự báo $F_t$ thực chất đang "đại diện" cho mức độ của dữ liệu cách hiện tại trung bình bao nhiêu kỳ về quá khứ.
- Nếu chuỗi có xu hướng tuyến tính $A_t = a + b\,t$ (tăng/giảm đều $b$ đơn vị mỗi kỳ), sai số hệ thống do trễ xu hướng sẽ đúng bằng:
  $$A_t - F_t = b \cdot \bar{\tau}$$
- **Kết luận:** **$\bar{\tau}$ càng nhỏ ⇒ độ trễ càng ít ⇒ mô hình bám xu hướng càng nhanh.**

### 3.2. Hệ số truyền nhiễu ($V$ — *Noise Variance Factor*)
$$V = \sum_{k=0}^{n-1} w_k^2$$

- **Ý nghĩa:** Giả sử chuỗi có thành phần nhiễu ngẫu nhiên độc lập với phương sai $\sigma^2$. Phương sai của dự báo $F_t$ bằng:
  $$\text{Var}(F_t) = \left(\sum_{k=0}^{n-1} w_k^2\right) \sigma^2 = V \cdot \sigma^2$$
- **Kết luận:** **$V$ càng nhỏ ⇒ khả năng san bằng nhiễu ngẫu nhiên càng mạnh** (nhưng đổi lại $\bar{\tau}$ thường tăng lên).

### 3.3. Bảng so sánh $\bar{\tau}$ và $V$ của 6 mô hình trong `main.py`

| Mô hình | Véc-tơ trọng số $w$ (từ gần nhất → cũ dần) | Độ trễ hiệu dụng $\bar{\tau}$ (kỳ) | Hệ số truyền nhiễu $V = \sum w_k^2$ | Tính chất nổi bật |
|---|---|---:|---:|---|
| **`WMA(0.7, 0.2, 0.1)`** | `(0.70, 0.20, 0.10)` | **1.40** | 0.540 | Nhạy xu hướng nhất, vẫn giữ 30% cho 2 kỳ trước để giảm nhiễu |
| **`MA(2)`** | `(0.50, 0.50)` | **1.50** | 0.500 | Rất nhạy xu hướng, chỉ nhìn 2 kỳ gần nhất |
| **`WMA(0.5, 0.3, 0.2)`** | `(0.50, 0.30, 0.20)` | **1.70** | 0.380 | Cân bằng tốt giữa bám xu hướng và lọc nhiễu (chuẩn slide 18) |
| **`MA(3)`** | `(0.333, 0.333, 0.333)` | **2.00** | 0.333 | Dung hòa cơ bản, trễ trung bình 2 kỳ |
| **`MA(5)`** | `(0.20, 0.20, 0.20, 0.20, 0.20)` | **3.00** | 0.200 | Làm trơn mạnh, nhưng trễ nặng khi chuỗi có xu hướng |
| **Trung bình số học** | `(1/(t-1), ..., 1/(t-1))` | **$t / 2$** (tăng dần) | $1/(t-1)$ | Triệt nhiễu cực mạnh nhưng trễ cực lớn nếu chuỗi có xu hướng |

> **Sự đánh đổi cốt lõi (Bias–Variance Tradeoff):**
> - Dữ liệu **có xu hướng mạnh, ít nhiễu**: sai số do trễ ($\bar{\tau}$) chiếm ưu thế ⇒ cần chọn $n$ nhỏ hoặc trọng số $w_0$ lớn.
> - Dữ liệu **ít xu hướng, nhiễu ngẫu nhiên lớn**: sai số do nhiễu ($V$) chiếm ưu thế ⇒ cần chọn $n$ lớn hơn hoặc phân bổ trọng số đều hơn.

---

## 4. Cách chọn tham số $n$ và trọng số $w$ trong dự án `PTDB`

### 4.1. Tại sao chọn `MA_N = [2, 3, 5]`?
Trong `main.py`, ba giá trị `n = 2, 3, 5` được chọn có chủ đích để đại diện cho 3 mức cửa sổ:
- **`n = 2` (cửa sổ ngắn):** Bám sát sự thay đổi và các bước nhảy đột biến (phù hợp với lưu ý ở Slide 13: *"khi có những giá trị đột biến trong chuỗi thời gian, ta nên sử dụng $n$ ở mức thấp"* và ví dụ `MA(2)` ở Slide 20–21).
- **`n = 3` (cửa sổ trung bình):** Giá trị kinh điển thường dùng trong bài giảng (Slide 14, Slide 16), đồng thời trùng độ dài cửa sổ với `WMA` 3 kỳ để so sánh trực tiếp hiệu quả giữa **chia đều trọng số `(1/3, 1/3, 1/3)`** và **trọng số giảm dần**.
- **`n = 5` (cửa sổ dài hơn):** Minh họa tác động của việc tăng $n$ lên độ mượt và độ trễ. Với dữ liệu Alabama chỉ có 22 năm, không nên chọn $n$ quá lớn (như $n=10$) vì sẽ làm mất gần nửa số quan sát đầu khi đánh giá.

### 4.2. Tại sao chọn 2 bộ trọng số `WMA(0.5, 0.3, 0.2)` và `WMA(0.7, 0.2, 0.1)`?
- **`WMA(0.5, 0.3, 0.2)`:** Là bộ trọng số chuẩn trong **Slide 18** của bài giảng (kỳ gần nhất `0.5`, cách 2 kỳ `0.3`, cách 3 kỳ `0.2`). Độ dốc trọng số vừa phải, giúp so sánh trực tiếp với `MA(3)` trên cùng cửa sổ 3 kỳ: chỉ cần chuyển từ `(0.333, 0.333, 0.333)` sang `(0.5, 0.3, 0.2)`, độ trễ giảm từ `2.0` xuống `1.7` kỳ.
- **`WMA(0.7, 0.2, 0.1)`:** Là cấu hình mở rộng nhằm kiểm chứng nhận xét ở **Slide 19**: *"Trọng số của kỳ gần nhất càng lớn thì xu hướng của các biến động càng dễ thấy."* Khi tăng trọng số kỳ gần nhất từ `0.5` lên `0.7`, độ trễ giảm tiếp xuống `1.4` kỳ (thậm chí ngắn hơn cả `MA(2)` là `1.5` kỳ) trong khi vẫn duy trì thông tin của 3 kỳ lịch sử.

### 4.3. Các phương pháp chọn trọng số WMA trong thực tế (khi áp dụng bài toán mới)
1. **Theo kinh nghiệm miền nghiệp vụ:** Dựa vào đồ thị dữ liệu để ước lượng tốc độ biến động và chọn bộ trọng số giảm dần đơn giản (như `0.5, 0.3, 0.2` hoặc `0.7, 0.2, 0.1`).
2. **Trọng số giảm tuyến tính (*Sum-of-digits*):** Với cửa sổ $n$, đặt $w_k = \dfrac{n - k}{n(n+1)/2}$. Ví dụ:
   - $n = 3 \Rightarrow (3/6,\; 2/6,\; 1/6) \approx (0.500,\; 0.333,\; 0.167)$
   - $n = 4 \Rightarrow (4/10,\; 3/10,\; 2/10,\; 1/10) = (0.4,\; 0.3,\; 0.2,\; 0.1)$
3. **Thử–sai / Tìm kiếm lưới (*Grid Search*) tối thiểu hóa MSE hoặc MAPE:** Thử nhiều bộ $(w_0, w_1, \dots, w_{n-1})$ thỏa $\sum w_k = 1, w_0 \ge w_1 \ge \dots \ge 0$ trên tập huấn luyện/kiểm định lịch sử và chọn bộ cho sai số nhỏ nhất.

---

## 5. Đối chiếu lý thuyết trọng số với kết quả thực tế từ mã nguồn

Kết quả chạy `python main.py` (đánh giá công bằng từ kỳ thứ 6, `start = 5`) kiểm chứng cực kỳ chính xác phân tích về $\bar{\tau}$ và $V$ ở Mục 3:

| Xếp hạng độ trễ $\bar{\tau}$ | Mô hình ($\bar{\tau}$, $V$) | Alabama MAPE | Bỉ MAPE | Bỉ MSE | TAIFEX MAPE |
|---:|---|---:|---:|---:|---:|
| 1 | **`WMA(0.7, 0.2, 0.1)`** ($\bar{\tau}=1.40,\; V=0.54$) | **3.72%** | **6.33%** | **8,428.77** | **1.28%** |
| 2 | **`MA(2)`** ($\bar{\tau}=1.50,\; V=0.50$) | 4.08% | 6.63% | 9,917.87 | 1.34% |
| 3 | **`WMA(0.5, 0.3, 0.2)`** ($\bar{\tau}=1.70,\; V=0.38$) | 4.45% | 6.70% | **9,740.04** | 1.41% |
| 4 | **`MA(3)`** ($\bar{\tau}=2.00,\; V=0.33$) | 5.15% | 7.16% | 11,516.15 | 1.56% |
| 5 | **`MA(5)`** ($\bar{\tau}=3.00,\; V=0.20$) | 7.02% | 8.04% | 15,105.74 | 1.94% |
| 6 | **Trung bình số học** ($\bar{\tau}=t/2$) | 9.38% | 13.27% | 39,198.08 | 4.14% |

### Ba bài học quan trọng rút ra từ bảng trên

1. **Thứ tự MAPE khớp 100% với thứ tự độ trễ $\bar{\tau}$ trên cả 3 bộ dữ liệu:**
   Vì cả 3 chuỗi đều có xu hướng/chuyển dịch mức đáng kể (Alabama tăng `+44.59%`, Bỉ giảm `-39.45%`, TAIFEX giảm sâu rồi phục hồi), mô hình nào có $\bar{\tau}$ nhỏ hơn đều bám sát đường thực tế tốt hơn và cho MAPE thấp hơn.
2. **Hiện tượng "đảo vị trí" thú vị giữa `MA(2)` và `WMA(0.5, 0.3, 0.2)` theo MSE ở bộ dữ liệu Bỉ:**
   - Theo `MAE` và `MAPE`, `MA(2)` (`83.77`, `6.63%`) nhỉnh hơn `WMA(0.5, 0.3, 0.2)` (`84.42`, `6.70%`) vì $\bar{\tau}$ nhỏ hơn (`1.50` so với `1.70`).
   - Nhưng theo `MSE`, `WMA(0.5, 0.3, 0.2)` (`9,740.04`) lại **tốt hơn** `MA(2)` (`9,917.87`)!
   - **Nguyên nhân:** Dữ liệu tai nạn giao thông tại Bỉ có nhiều cú giật tăng/giảm đột ngột giữa các năm (như `1985→1986: +148`, `1994→1995: -187`, `1995→1996: -106`). `WMA(0.5, 0.3, 0.2)` có hệ số truyền nhiễu $V = 0.38$ thấp hơn đáng kể so với `MA(2)` ($V = 0.50$), nên giảm được biên độ các sai số cực lớn (như năm 1996: sai số lớn nhất của `WMA(0.5,0.3,0.2)` là `185.70`, thấp hơn `199.50` của `MA(2)`). Do MSE bình phương sai số nên sự giảm đỉnh sai số này giúp `WMA(0.5, 0.3, 0.2)` thắng về MSE.
3. **Không nên hiểu nhầm rằng "cứ tăng $w_0$ lên 1.0 là luôn tốt nhất":**
   - Khi tăng $w_0$ lên quá cao (tiến tới `1.0` — mô hình Thô), độ trễ $\bar{\tau} \to 1$, nhưng hệ số truyền nhiễu $V \to 1$ (không lọc nhiễu nữa). Nếu dữ liệu có các đỉnh nhiễu bất thường (giá trị ngoại lai 1 kỳ rồi quay về cũ), mô hình sẽ phản ứng thái quá ngay kỳ sau đó.
   - `WMA(0.7, 0.2, 0.1)` đạt điểm cân bằng rất tốt trên 3 tập dữ liệu này vì vừa dồn `70%` trọng số cho kỳ gần nhất để bám xu hướng nhanh, vừa giữ lại `30%` cho 2 kỳ liền trước (`0.2` và `0.1`) làm "bộ giảm xóc" chống nhiễu.
