# Lab 1 – Mã hóa vật lý và mã hóa logic tín hiệu

## Mục tiêu và nhiệm vụ

Mục tiêu: tìm hiểu các phương pháp **mã hóa vật lý (physical coding / line coding)** và **mã hóa logic (logical coding)** dùng trong mạng truyền dữ liệu số.

Nhiệm vụ:

- Mã hóa vật lý và mã hóa logic thông điệp ban đầu theo các phương pháp được giao;
- So sánh các phương pháp, nêu ưu và nhược điểm;
- Tính các đặc trưng tần số của tín hiệu và **băng thông (bandwidth)** cần thiết của kênh truyền;
- Chọn và lý giải phương pháp tốt nhất để truyền thông điệp.

## Môi trường thực hiện

| Thành phần | Giá trị |
|---|---|
| Thông điệp | `Чу В.Д.` (họ và tên viết tắt), bảng mã **CP1251** |
| Thông lượng kênh | C = 1 Gbit/s |
| Phương pháp vật lý | NRZ, RZ (lưỡng cực), PAM-5, Manchester, MLT-3 |
| Mã hóa logic | 4B/5B, scrambling với đa thức `B_i = A_i ⊕ B_(i−5) ⊕ B_(i−7)` |
| Kiểm chứng | `src/encoding.py` (Python 3), kết quả trong `src/output/encoding.txt` |

## 1. Tạo thông điệp

Mỗi ký tự được mã hóa bằng một byte theo bảng mã CP1251 (Windows-1251):

| Ký tự | Mã | Ký tự | Mã | Ký tự | Mã | Ký tự | Mã | Ký tự | Mã |
|---|---|---|---|---|---|---|---|---|---|
| А | C0 | Р | D0 | а | E0 | р | F0 | khoảng trắng | 20 |
| Б | C1 | С | D1 | б | E1 | с | F1 | , | 2C |
| В | C2 | Т | D2 | в | E2 | т | F2 | . | 2E |
| Г | C3 | У | D3 | г | E3 | у | F3 | 0 | 30 |
| Д | C4 | Ф | D4 | д | E4 | ф | F4 | 1 | 31 |
| Е | C5 | Х | D5 | е | E5 | х | F5 | 2 | 32 |
| Ж | C6 | Ц | D6 | ж | E6 | ц | F6 | 3 | 33 |
| З | C7 | Ч | D7 | з | E7 | ч | F7 | 4 | 34 |
| И | C8 | Ш | D8 | и | E8 | ш | F8 | 5 | 35 |
| Й | C9 | Щ | D9 | й | E9 | щ | F9 | 6 | 36 |
| К | CA | Ъ | DA | к | EA | ъ | FA | 7 | 37 |
| Л | CB | Ы | DB | л | EB | ы | FB | 8 | 38 |
| М | CC | Ь | DC | м | EC | ь | FC | 9 | 39 |
| Н | CD | Э | DD | н | ED | э | FD | | |
| О | CE | Ю | DE | о | EE | ю | FE | | |
| П | CF | Я | DF | п | EF | я | FF | | |

```text
Thông điệp      : Чу В.Д.
Dạng hex        : D7 F3 20 C2 2E C4 2E
Dạng nhị phân   : 11010111 11110011 00100000 11000010 00101110 11000100 00101110
Độ dài          : 7 byte (56 bit)
4 byte đầu      : 11010111 11110011 00100000 11000010
```

Các tính toán và giản đồ tín hiệu bên dưới được thực hiện cho **4 byte đầu** (32 bit).

## 2. Cách tính đặc trưng tần số

Ký hiệu:

- **f₀** – tần số **hài cơ bản (main harmonic)** ứng với mẫu bit thay đổi nhanh nhất của mã;
- **f_max** – cận trên của phổ, lấy tới **hài bậc 7**: f_max = 7·f₀;
- **f_min** – cận dưới của phổ, ứng với đoạn tín hiệu không đổi dài nhất;
- **f_tb** – tần số trung bình của phổ;
- **S** – băng thông cần để truyền tốt thông điệp: S = f_max − f_min.

Quy tắc áp dụng thống nhất cho mọi mã: chia tín hiệu thành các **đoạn có mức không đổi**. Nếu một đoạn dài gấp k lần đoạn ngắn nhất của mã thì tần số của nó là f₀/k. Khi đó:

```text
f_min = f₀ / k_max
f_tb  = Σ (độ dài đoạn × tần số đoạn) / tổng độ dài
```

> **Sửa so với bản gốc:** bản gốc tính một số giá trị không nhất quán với chính phép phân tích chuỗi bit của mình. Ví dụ với NRZ, công thức f_tb của bản gốc có chuỗi 7 bit giống nhau (số hạng `7/7·f₀`), nhưng f_min lại lấy C/4 = 250 MHz thay vì f₀/7 ≈ 71,43 MHz. Với MLT-3, tổng 9 + 3 + 2 + 1 + 1 = 16 nên f_tb = 16/32·f₀ = 125 MHz, không phải 93,75 MHz. Mọi giá trị dưới đây được tính lại bằng `src/encoding.py`; chuỗi bit ban đầu, chuỗi 4B/5B và chuỗi sau scrambling của bản gốc đều chính xác.

## 3. Mã hóa vật lý thông điệp ban đầu

### 3.1. NRZ (Non-Return-to-Zero)

Bit 1 và bit 0 được biểu diễn bằng hai mức điện áp khác nhau, giữ nguyên trong suốt chu kỳ bit. Mẫu nhanh nhất `1010…` có chu kỳ 2 bit nên f₀ = C/2.

```text
f₀    = C/2         = 500 MHz
f_max = 7·f₀        = 3500 MHz
f_min = f₀/7        ≈ 71,43 MHz   (chuỗi dài nhất: 7 bit "1")
f_tb  = (6 + 10/2 + 4/4 + 5/5 + 7/7)·f₀/32 = 14/32·f₀ = 218,75 MHz
S     = 3500 − 71,43 ≈ 3428,57 MHz
```

![Hình 1 – Mã NRZ](images/fig01_nrz.png)

*Hình 1 – Mã NRZ*

### 3.2. RZ lưỡng cực (Bipolar Return-to-Zero)

Bit 1 là xung dương, bit 0 là xung âm; mỗi xung kéo dài nửa chu kỳ bit rồi trở về mức 0. Chuỗi bit giống nhau lặp lại sau mỗi bit nên f₀ = C; đoạn bit xen kẽ `10` có chu kỳ 2 bit nên tần số là f₀/2.

```text
f₀    = C           = 1000 MHz
f_max = 7·f₀        = 7000 MHz
f_min = f₀/2        = 500 MHz
f_tb  = (26·f₀ + 6·f₀/2)/32 = 906,25 MHz
S     = 7000 − 500  = 6500 MHz
```

> **Sửa so với bản gốc:** bản gốc ghi f_max = 7000 **GHz** (đúng là 7000 MHz). Với RZ mỗi bit đều có xung nên không có đoạn nào chậm hơn mẫu xen kẽ, do đó f_min = f₀/2 = 500 MHz chứ không phải C/4.

![Hình 2 – Mã RZ lưỡng cực](images/fig02_rz.png)

*Hình 2 – Mã RZ lưỡng cực*

### 3.3. PAM-5

Mã 5 mức; mỗi **ký hiệu (symbol)** mang 2 bit, nên tốc độ ký hiệu bằng C/2 và mẫu nhanh nhất có f₀ = C/4. Chia 32 bit thành 16 dibit `11 01 01 11 11 11 00 11 00 10 00 00 11 00 00 10`, ta được 7 đoạn dài 1 ký hiệu, 3 đoạn dài 2 ký hiệu và 1 đoạn dài 3 ký hiệu.

```text
f₀    = C/4         = 250 MHz
f_max = 7·f₀        = 1750 MHz
f_min = f₀/3        ≈ 83,33 MHz
f_tb  = (7·f₀ + 3·2·f₀/2 + 1·3·f₀/3)/16 = 11/16·f₀ ≈ 171,88 MHz
S     = 1750 − 83,33 ≈ 1666,67 MHz
```

> **Sửa so với bản gốc:** bản gốc lấy f_min = f₀/4 = 62,5 MHz trong khi chuỗi ký hiệu giống nhau dài nhất chỉ là 3; và chia tổng có trọng số theo ký hiệu cho 32 (số bit) thay vì 16 (số ký hiệu), nên f_tb bị giảm một nửa (85,94 thay vì 171,88 MHz).

![Hình 3 – Mã PAM-5](images/fig03_pam5.png)

*Hình 3 – Mã PAM-5*

### 3.4. Manchester

Mỗi bit có một lần chuyển mức ở giữa chu kỳ (bit 1: thấp → cao, bit 0: cao → thấp), nên tín hiệu **tự đồng bộ (self-clocking)**. Với chuỗi bit giống nhau, mức đổi sau mỗi nửa bit: f₀ = C. Với bit xen kẽ, mức giữ trong cả một bit: f₀/2.

```text
f₀    = C           = 1000 MHz
f_max = 7·f₀        = 7000 MHz
f_min = f₀/2        = 500 MHz
f_tb  = (38·f₀ + 13·2·f₀/2)/64 = 51/64·f₀ ≈ 796,88 MHz
S     = 7000 − 500  = 6500 MHz
```

![Hình 4 – Mã Manchester](images/fig04_manchester.png)

*Hình 4 – Mã Manchester*

### 3.5. MLT-3 (Multi-Level Transmit, 3 mức)

Tín hiệu đi tuần tự qua các mức 0, +, 0, − và chỉ đổi mức khi gặp bit 1; bit 0 giữ nguyên mức. Chuỗi toàn bit 1 tạo một chu kỳ đầy đủ sau 4 bit nên f₀ = C/4. Đoạn giữ mức dài nhất (một bit 1 theo sau là năm bit 0) dài 6 bit.

```text
f₀    = C/4         = 250 MHz
f_max = 7·f₀        = 1750 MHz
f_min = f₀/6        ≈ 41,67 MHz
f_tb  = (9 + 6/2 + 6/3 + 5/5 + 6/6)·f₀/32 = 16/32·f₀ = 125 MHz
S     = 1750 − 41,67 ≈ 1708,33 MHz
```

![Hình 5 – Mã MLT-3](images/fig05_mlt3.png)

*Hình 5 – Mã MLT-3*

### 3.6. So sánh các phương pháp mã hóa vật lý

*Bảng 1 – Đặc trưng tần số (MHz) khi mã hóa thông điệp ban đầu*

| Mã | f₀ | f_min | f_max | S | f_tb |
|---|---|---|---|---|---|
| NRZ | 500 | 71,43 | 3500 | 3428,57 | 218,75 |
| RZ | 1000 | 500 | 7000 | 6500 | 906,25 |
| PAM-5 | 250 | 83,33 | 1750 | 1666,67 | 171,88 |
| Manchester | 1000 | 500 | 7000 | 6500 | 796,88 |
| MLT-3 | 250 | 41,67 | 1750 | 1708,33 | 125,00 |

*Bảng 2 – Ưu và nhược điểm*

| Tiêu chí | NRZ | RZ | PAM-5 | Manchester | MLT-3 |
|---|---|---|---|---|---|
| Phổ hẹp | − | − | + | − | + |
| Tự đồng bộ | − | + | − | + | − |
| Không có thành phần một chiều (DC) | − | − | − | + | + |
| Chi phí triển khai thấp | + | − | − | − | + |

Hai phương pháp tốt nhất là **Manchester** và **MLT-3**. Manchester tự đồng bộ rất tốt và không có thành phần DC, nhưng cần băng thông lớn nhất (6500 MHz). MLT-3 (cùng với PAM-5) cần băng thông nhỏ nhất (khoảng 1,7 GHz, tức nhỏ hơn Manchester gần 4 lần) và có tần số trung bình thấp nhất, nhưng không tự đồng bộ: chuỗi bit 0 dài làm tín hiệu giữ mức lâu (ở đây 6 bit). Vì vậy Manchester phù hợp với hệ thống cần đồng bộ cao, còn MLT-3 phù hợp với kênh tốc độ cao có băng thông hạn chế. Nhược điểm về đồng bộ của MLT-3 được khắc phục bằng mã hóa logic ở các phần tiếp theo.

## 4. Mã hóa logic (dư thừa) bằng 4B/5B

Mỗi nhóm 4 bit (nibble) được thay bằng một nhóm 5 bit theo bảng sau. Mọi nhóm 5 bit đều có ít nhất hai bit 1, nên chuỗi đã mã hóa không có quá 3 bit 0 liên tiếp.

| 4 bit | 5 bit | 4 bit | 5 bit |
|---|---|---|---|
| 0000 | 11110 | 1000 | 10010 |
| 0001 | 01001 | 1001 | 10011 |
| 0010 | 10100 | 1010 | 10110 |
| 0011 | 10101 | 1011 | 10111 |
| 0100 | 01010 | 1100 | 11010 |
| 0101 | 01011 | 1101 | 11011 |
| 0110 | 01110 | 1110 | 11100 |
| 0111 | 01111 | 1111 | 11101 |

```text
Nhị phân   : 11011011 11111011 01011010 01111011 01010100
             10100111 00110100 10101010 011100
Hex        : DB FB 5A 7B 54 A7 34 AA 70
Độ dài     : 70 bit (8,75 byte)
Độ dư thừa : (70 − 56)/56 = 25 %
```

Tính toán dưới đây cho 40 bit đầu (tương ứng 4 byte đầu của thông điệp ban đầu).

### 4.1. MLT-3

```text
f₀ = 250 MHz,  f_max = 1750 MHz
f_min = f₀/3 ≈ 83,33 MHz      (đoạn giữ mức dài nhất: 3 bit)
f_tb  ≈ 162,50 MHz
S     = 1750 − 83,33 ≈ 1666,67 MHz
```

![Hình 6 – MLT-3 sau mã hóa 4B/5B](images/fig06_4b5b_mlt3.png)

*Hình 6 – MLT-3 sau mã hóa 4B/5B*

### 4.2. Manchester

```text
f₀ = 1000 MHz,  f_max = 7000 MHz,  f_min = 500 MHz
f_tb  = (34·f₀ + 23·2·f₀/2)/80 = 57/80·f₀ = 712,5 MHz
S     = 6500 MHz
```

![Hình 7 – Manchester sau mã hóa 4B/5B](images/fig07_4b5b_manchester.png)

*Hình 7 – Manchester sau mã hóa 4B/5B*

### 4.3. So sánh

| Mã | f₀ | f_min | f_max | f_tb | S |
|---|---|---|---|---|---|
| Manchester | 1000 | 500 | 7000 | 712,5 | 6500 |
| MLT-3 | 250 | 83,33 | 1750 | 162,5 | 1666,67 |

Sau 4B/5B, đoạn giữ mức dài nhất của MLT-3 giảm từ 6 xuống 3 bit, nên khả năng đồng bộ tốt hơn và f_min tăng. **MLT-3** là phương pháp tốt nhất: băng thông cần thiết nhỏ hơn Manchester gần 4 lần, tần số trung bình thấp.

> **Sửa so với bản gốc:** bản gốc lấy f_min = 4·f₀/5 = 200 MHz, không ứng với đoạn tín hiệu nào; và phép tính f_tb chỉ cộng được 37 trên 40 bit.
>
> **Lưu ý:** 4B/5B thêm 25 % bit dư thừa. Muốn giữ tốc độ dữ liệu có ích 1 Gbit/s thì tốc độ đường truyền phải là 1,25 Gbaud (như trong Fast/Gigabit Ethernet). Theo phương pháp của bài, các tính toán ở đây vẫn giữ C = 1000 Mbit/s.

## 5. Scrambling thông điệp ban đầu

**Scrambling** biến đổi chuỗi bit theo một thuật toán xác định nhằm loại bỏ, hoặc ít nhất giảm, các chuỗi dài bit 0 hay bit 1 liên tiếp mà không thêm bit dư thừa. Đa thức dùng ở đây:

```text
B_i = A_i ⊕ B_(i−5) ⊕ B_(i−7)
```

trong đó A_i là bit thứ i của thông điệp ban đầu và B_i là bit thứ i sau scrambling (các bit có chỉ số âm coi là 0).

```text
Nhị phân : 11010000 11010100 00101001 11011111 01101011 01001000 11111000
Hex      : D0 D4 29 DF 6B 48 F8
Độ dài   : 7 byte (56 bit) – không tăng độ dài
```

### 5.1. MLT-3

```text
f₀ = 250 MHz,  f_max = 1750 MHz
f_min = f₀/5 = 50 MHz          (đoạn giữ mức dài nhất: 5 bit)
f_tb  = (9 + 10/2 + 3/3 + 10/5)·f₀/32 = 17/32·f₀ ≈ 132,81 MHz
S     = 1750 − 50 = 1700 MHz
```

![Hình 8 – MLT-3 sau scrambling](images/fig08_scrambled_mlt3.png)

*Hình 8 – MLT-3 sau scrambling*

> **Sửa so với bản gốc:** bản gốc ghi f_min = 4·f₀/9 ≈ 111,11 MHz và f_tb = 156,25 MHz. Theo chính phép phân tích của bản gốc (9 bit đoạn đơn, 5 đoạn 2 bit, 1 đoạn 3 bit, 2 đoạn 5 bit), đoạn dài nhất là 5 bit nên f_min = f₀/5 = 50 MHz, còn tổng 9 + 5 + 1 + 2 = 17 cho f_tb ≈ 132,81 MHz.

### 5.2. Manchester

```text
f₀ = 1000 MHz,  f_max = 7000 MHz,  f_min = 500 MHz
f_tb  = (32·f₀ + 16·2·f₀/2)/64 = 48/64·f₀ = 750 MHz
S     = 6500 MHz
```

![Hình 9 – Manchester sau scrambling](images/fig09_scrambled_manchester.png)

*Hình 9 – Manchester sau scrambling*

### 5.3. So sánh

| Mã | f₀ | f_min | f_max | f_tb | S |
|---|---|---|---|---|---|
| Manchester | 1000 | 500 | 7000 | 750 | 6500 |
| MLT-3 | 250 | 50 | 1750 | 132,81 | 1700 |

**MLT-3** vẫn là phương pháp tốt nhất: băng thông 1700 MHz so với 6500 MHz của Manchester, tần số trung bình thấp hơn nhiều. Scrambling rút đoạn giữ mức dài nhất của MLT-3 từ 6 xuống 5 bit mà không tăng độ dài thông điệp. Tuy nhiên, scrambling chỉ giảm chuỗi dài theo xác suất; nó không bảo đảm giới hạn như 4B/5B (tối đa 3 bit).

## Kết luận

Đã thực hiện mã hóa vật lý thông điệp `Чу В.Д.` bằng NRZ, RZ, PAM-5, Manchester, MLT-3; mã hóa logic bằng 4B/5B; scrambling bằng đa thức `B_i = A_i ⊕ B_(i−5) ⊕ B_(i−7)`. Mọi đặc trưng tần số đều được tính bằng một quy tắc thống nhất và kiểm chứng bằng chương trình `src/encoding.py`.

Kết quả chính:

- Manchester tự đồng bộ tốt và không có thành phần DC nhưng cần băng thông lớn nhất (6500 MHz);
- MLT-3 và PAM-5 cần băng thông nhỏ nhất (khoảng 1,7 GHz), trong đó MLT-3 có tần số trung bình thấp nhất;
- 4B/5B (thêm 25 % dư thừa) và scrambling (không dư thừa) đều rút ngắn đoạn tín hiệu không đổi, cải thiện đồng bộ cho MLT-3.

Phương án tốt nhất để truyền thông điệp là **4B/5B kết hợp MLT-3** (như trong 100BASE-TX): băng thông nhỏ, tần số trung bình thấp, và mã logic bảo đảm không quá 3 bit 0 liên tiếp nên bên nhận giữ được đồng bộ.
