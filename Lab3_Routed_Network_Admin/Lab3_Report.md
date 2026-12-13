# Lab 3 – Cơ bản quản trị mạng máy tính có định tuyến

## Mục tiêu và nhiệm vụ

Mục tiêu: tìm hiểu các phương pháp cơ bản để cấu hình **mạng có định tuyến (routed network)**, trên ví dụ một mạng gồm nhiều máy tính chạy Linux.

Nhiệm vụ:

1. Tìm hiểu **tầng mạng (network layer)** của mô hình OSI: chức năng và các giao thức dùng trong định tuyến;
2. Cấu hình giao diện mạng và bảo đảm các máy liên lạc được với nhau;
3. Cấu hình **bảng định tuyến (routing table)** để chuyển gói giữa các mạng con;
4. Dùng `netcat` (`nc`) để truyền dữ liệu TCP/UDP và dùng **iptables** để lọc gói theo yêu cầu.

## Môi trường thực hiện

Chọn phương án theo số chữ cái N của tên (“Chu Van”, N = 5):

```text
V1 = 1 + (N mod 5) = 1 + (5 mod 5) = 1
V2 = 6 + (N mod 5) = 6 + (5 mod 5) = 6
```

| Thành phần | Giá trị |
|---|---|
| Ảo hóa | Oracle VirtualBox, 4 máy ảo, mạng **Internal Network** |
| Hệ điều hành | Ubuntu 14.04.6 Server |
| Máy A (nguồn) | Máy 2 – `192.168.1.2/24` |
| Máy B (đích) | Máy 4 – `192.168.2.4/24` |
| Router | Máy 3 – `192.168.1.3` (net1) và `192.168.2.3` (net2) |
| Cổng netcat | 12345 |

![Hình 1 – Cấu hình mạng của các máy ảo trong VirtualBox](images/fig01_vm_settings.png)

*Hình 1 – Cấu hình mạng của các máy ảo trong VirtualBox*

## 1. Cấu hình IPv4 và định tuyến

Mạng gồm hai mạng con nối với nhau qua máy 3 đóng vai trò router:

| Máy | Giao diện | Địa chỉ | Route tĩnh |
|---|---|---|---|
| Máy 1 | eth0 | 192.168.1.1/24 | 192.168.2.0/24 via 192.168.1.3 |
| Máy 2 (A) | eth0 | 192.168.1.2/24 | 192.168.2.0/24 via 192.168.1.3 |
| Máy 3 (router) | eth0 / eth1 | 192.168.1.3/24 / 192.168.2.3/24 | kết nối trực tiếp cả hai mạng |
| Máy 4 (B) | eth0 | 192.168.2.4/24 | 192.168.1.0/24 via 192.168.2.3 |

Các lệnh chính:

```bash
# Máy 2: đặt địa chỉ và route tới mạng bên kia qua router
sudo ip addr add 192.168.1.2/24 dev eth0
sudo ip link set eth0 up
sudo ip route add 192.168.2.0/24 via 192.168.1.3

# Máy 3: bật chuyển tiếp gói giữa hai giao diện
sudo sysctl -w net.ipv4.ip_forward=1
```

![Hình 2 – Kết quả ip a và ip route show trên các máy](images/fig02_ip_config.png)

*Hình 2 – Kết quả ip a và ip route show trên các máy*

![Hình 3 – Topology đã cấu hình](images/fig03_topology.png)

*Hình 3 – Topology đã cấu hình*

> **Bổ sung:** địa chỉ và route đặt bằng `ip addr` / `ip route add` sẽ **mất sau khi khởi động lại**. Trên Ubuntu 14.04 muốn giữ lại cần khai báo trong `/etc/network/interfaces`, ví dụ dòng `up ip route add 192.168.2.0/24 via 192.168.1.3` dưới mục `iface eth0`; còn `net.ipv4.ip_forward=1` đặt trong `/etc/sysctl.conf`.

Kiểm tra: từ máy 4 ping tới máy 2 (khác mạng) và tới router. Reply từ máy 2 có **TTL = 63** (giảm 1 khi qua router), còn reply từ router có TTL = 64, cho thấy định tuyến qua máy 3 hoạt động.

![Hình 4 – Máy 4 ping tới máy 2 và router](images/fig04_ping.png)

*Hình 4 – Máy 4 ping tới máy 2 và router*

## 2. Truyền dữ liệu bằng netcat

Chọn hai máy xa nhau nhất là máy 2 và máy 4. Máy 4 mở cổng 12345 và gửi chuỗi `chuvan`, máy 2 kết nối tới và nhận được chuỗi:

```bash
echo "chuvan" | nc -l 12345      # máy 4
nc 192.168.2.4 12345             # máy 2 -> in ra "chuvan"
```

![Hình 5 – Truyền thông điệp bằng netcat](images/fig05_netcat.png)

*Hình 5 – Truyền thông điệp bằng netcat*

## 3. Các luật iptables theo yêu cầu

| # | Yêu cầu | Đặt trên | Luật |
|---|---|---|---|
| 1 | Chặn **gửi** TCP tới cổng netcat | máy gửi | `iptables -A OUTPUT -p tcp --dport 12345 -j DROP` |
| 2 | Chặn **nhận** UDP từ cổng netcat | máy nhận | `iptables -A INPUT -p udp --sport 12345 -j DROP` |
| 3 | Chặn gói **từ** IP của máy A | máy A (hoặc máy B) | trên A: `iptables -A OUTPUT -s 192.168.1.2 -j DROP`; trên B: `iptables -A INPUT -s 192.168.1.2 -j DROP` |
| 4 | Chặn **nhận** gói tới IP của máy B | máy B | `iptables -A INPUT -d 192.168.2.4 -j DROP` |
| 5 | Chặn ICMP có kích thước > 1000 byte **và** TTL < 10 | máy B | `iptables -A INPUT -p icmp -m length --length 1001: -m ttl --ttl-lt 10 -j DROP` (tương tự cho `OUTPUT`) |

> **Sửa so với bản gốc:** ở yêu cầu 3, bản gốc đặt luật `iptables -A OUTPUT -s 192.168.1.2 -j DROP` trên **máy B**. Gói do máy B gửi ra không bao giờ có địa chỉ nguồn là IP của máy A, nên luật đó không bao giờ khớp. Luật `OUTPUT -s 192.168.1.2` phải đặt trên chính máy A; nếu đặt trên máy B thì dùng `INPUT -s 192.168.1.2`, như trong phần kiểm thử 4.3.

Giải thích các tham số: `-A` thêm luật vào cuối chain; `INPUT`/`OUTPUT` là gói đến/đi của chính máy; `-p` là giao thức; `--dport`/`--sport` là cổng đích/nguồn; `-s`/`-d` là địa chỉ nguồn/đích; module `length` so sánh **tổng độ dài gói IP**; module `ttl` so sánh trường TTL; `DROP` bỏ gói mà không phản hồi.

## 4. Kiểm tra các luật

### 4.1. Chặn gửi TCP tới cổng 12345

Máy 2 làm server netcat (`nc -l 12345`). Máy 4 thêm luật chặn rồi thử gửi:

```bash
iptables -A OUTPUT -p tcp --dport 12345 -j DROP     # máy 4
echo "helo" | nc 192.168.1.2 12345                    # máy 4
iptables -L -v -n                                     # máy 4
```

Máy 2 không nhận được gì. Bộ đếm của luật cho thấy **7 gói / 420 byte** bị DROP: đó là gói SYN đầu tiên (60 byte) và các lần gửi lại (retransmission) của nó, vì bắt tay TCP không bao giờ hoàn tất.

![Hình 6 – Chặn gửi TCP tới cổng 12345](images/fig06_tcp_block.png)

*Hình 6 – Chặn gửi TCP tới cổng 12345*

### 4.2. Chặn nhận UDP từ cổng 12345

Máy 4 nghe UDP (`nc -u -l 12345`) và thêm luật `INPUT -p udp --sport 12345 -j DROP`; máy 2 gửi `echo "hi" | nc -u 192.168.2.4 12345`.

![Hình 7 – Thử chặn UDP](images/fig07_udp_test.png)

*Hình 7 – Thử chặn UDP*

> **Sửa so với bản gốc:** luật `--sport 12345` chặn datagram có **cổng nguồn** 12345. Trong phép thử này máy 2 gửi từ một cổng nguồn ngẫu nhiên tới cổng đích 12345, nên về nguyên tắc luật **không khớp** với gói của máy 2. Có hai cách thử cho nhất quán:
>
> - giữ đúng yêu cầu “chặn UDP **từ** cổng netcat”: bên gửi phải gắn cổng nguồn 12345, ví dụ `echo "hi" | nc -u -p 12345 192.168.2.4 5000`, còn máy 4 nghe ở cổng 5000;
> - nếu muốn chặn datagram **tới** server netcat trên máy 4 thì luật phải là `iptables -A INPUT -p udp --dport 12345 -j DROP`.
>
> Trong cả hai trường hợp nên kiểm tra bằng bộ đếm của `iptables -L -v -n`.

### 4.3. Chặn gói từ IP của máy A (192.168.1.2)

Trên máy 4 thêm `iptables -A INPUT -s 192.168.1.2 -j DROP`, rồi từ máy 2 chạy `ping 192.168.2.4`.

![Hình 8 – Kết quả thử 4.3](images/fig08_block_src_ip.png)

*Hình 8 – Kết quả thử 4.3*

### 4.4. Chặn nhận gói tới IP của máy B (192.168.2.4)

Trên máy 4 thêm `iptables -A INPUT -d 192.168.2.4 -j DROP`, rồi từ máy 2 chạy `ping 192.168.2.4`.

![Hình 9 – Kết quả thử 4.4](images/fig09_block_dst_ip.png)

*Hình 9 – Kết quả thử 4.4*

> **Lưu ý về bằng chứng của 4.3 và 4.4:** trong Hình 8 và Hình 9, máy 2 báo `connect: Network is unreachable`. Đây là lỗi **định tuyến trên chính máy 2**: máy 2 không còn route tới `192.168.2.0/24`, nhiều khả năng vì đã khởi động lại và route đặt bằng `ip route add` không được lưu (xem mục 1). Gói ICMP chưa hề rời khỏi máy 2, nên hai hình này **không chứng minh** được tác dụng của luật iptables trên máy 4. (Hình 8 cũng hiển thị luật `-d 192.168.2.4` của mục 4.4 thay vì luật `-s 192.168.1.2`.)
>
> Khi route còn đúng, kết quả mong đợi là ping **hết thời gian chờ** (`100% packet loss`, không có thông báo lỗi), đồng thời bộ đếm `pkts` của luật DROP trên máy 4 tăng lên. Lý do: luật `DROP` bỏ gói một cách im lặng, còn “Network is unreachable” là lỗi cục bộ của máy gửi.

### 4.5. Chặn ICMP lớn hơn 1000 byte và TTL nhỏ hơn 10

Trên máy 4 thêm hai luật ở mục 3 (yêu cầu 5); từ máy 2 gửi gói ICMP lớn với TTL nhỏ:

```bash
ping 192.168.2.4 -s 1200 -t 9
```

Gói có tổng độ dài 1200 + 8 (ICMP) + 20 (IP) = **1228 byte** (> 1000). TTL ban đầu là 9 và còn 8 khi tới máy 4 sau một router (< 10). Cả hai điều kiện đều thỏa nên gói bị DROP: kết quả là **100 % packet loss**. Về nguyên tắc, ping bình thường (64 byte, TTL mặc định 64) không khớp luật này, vì luật chỉ khớp khi thỏa đồng thời cả hai điều kiện.

![Hình 10 – Chặn ICMP > 1000 byte và TTL < 10](images/fig10_icmp_block.png)

*Hình 10 – Chặn ICMP > 1000 byte và TTL < 10*

## Kết luận

Đã dựng mạng gồm 4 máy Ubuntu trong hai mạng con, cấu hình địa chỉ IPv4, route tĩnh và bật chuyển tiếp gói trên máy router. Định tuyến được kiểm chứng bằng ping: TTL của reply giảm đi 1 khi gói qua router. Đã truyền dữ liệu giữa hai máy xa nhất bằng netcat, và viết các luật iptables lọc theo giao thức, cổng, địa chỉ, độ dài gói và TTL.

Các phép thử 4.1 và 4.5 cho kết quả đúng như mong đợi (bộ đếm DROP tăng, 100 % packet loss). Hai phép thử 4.3 và 4.4 cần làm lại sau khi khôi phục route trên máy 2; phép thử 4.2 cần đổi cổng nguồn hoặc đổi luật sang `--dport` để nhất quán. Bài học rút ra: luật `DROP` biểu hiện bằng timeout chứ không phải thông báo lỗi; cần kiểm tra bằng bộ đếm `iptables -L -v -n`; và cấu hình mạng phải được lưu lại để còn sau khi khởi động lại.
