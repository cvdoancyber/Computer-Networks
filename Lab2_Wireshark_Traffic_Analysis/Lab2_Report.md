# Lab 2 – Phân tích traffic mạng bằng Wireshark

## Mục tiêu và nhiệm vụ

Mục tiêu: tìm hiểu cấu trúc **đơn vị dữ liệu giao thức (PDU)** bằng cách phân tích traffic thật trên máy tính của sinh viên.

Nhiệm vụ:

- Cài đặt **Wireshark**;
- Tìm hiểu lý thuyết;
- Phân tích traffic của các tiện ích và giao thức: `ping`, `tracert`, HTTP, DNS, ARP, `nslookup`, FTP, DHCP; trả lời câu hỏi của từng phần;
- Viết báo cáo.

## Môi trường thực hiện

| Thành phần | Giá trị |
|---|---|
| Máy phân tích | Windows (ping, tracert, nslookup) và Ubuntu (HTTP, DNS, ARP, FTP), máy ảo VirtualBox với mạng NAT `10.0.2.0/24` |
| Công cụ | Wireshark, `ping`, `tracert`, `nslookup`, `ftp` |
| Website theo phương án | `chu292.github.io` (tên miền cấp hai gắn với họ “Chu”), IP `185.199.108.153` |
| Dữ liệu đo | `data/ping_fragments.csv` |

## 1. Traffic của tiện ích ping

Gửi gói ICMP echo kích thước 1000 byte tới website theo phương án:

```text
ping -l 1000 chu292.github.io
```

![Hình 1 – Sử dụng tiện ích ping](images/fig01.png)

*Hình 1 – Sử dụng tiện ích ping*

![Hình 2 – Traffic của ping trong Wireshark](images/fig02.png)

*Hình 2 – Traffic của ping trong Wireshark*

**1. Gói ban đầu có bị phân mảnh (fragmentation) không, trường nào cho biết điều đó?**

Không. Gói 1000 byte nhỏ hơn MTU 1500 byte của Ethernet. Trong header IPv4, trường `Flags` có bit **More fragments = 0** và **Fragment Offset = 0**, tức đây là một gói nguyên vẹn.

![Hình 3 – Header IPv4 với Flags = 0x0](images/fig03.png)

*Hình 3 – Header IPv4 với Flags = 0x0*

**2. Thông tin nào cho biết một fragment là fragment cuối hay fragment giữa?**

Bit **MF (More Fragments)** trong header IPv4: MF = 1 nghĩa là còn fragment phía sau (fragment giữa); MF = 0 cùng với **Fragment Offset > 0** nghĩa là fragment cuối. Nếu MF = 0 và Offset = 0 thì gói không bị phân mảnh.

![Hình 4 – Gói có MF = 0, Offset = 0](images/fig04.png)

*Hình 4 – Gói có MF = 0, Offset = 0*

**3. Khi gửi gói ping thì có bao nhiêu fragment?**

Số fragment phụ thuộc kích thước dữ liệu. Mỗi fragment mang tối đa 1500 − 20 (header IP) = 1480 byte dữ liệu IP, trong đó fragment đầu chứa thêm 8 byte header ICMP. Do đó:

```text
Số fragment = ⌈(kích thước dữ liệu + 8) / 1480⌉
```

*Bảng 1 – Số fragment theo kích thước gói*

| Kích thước (byte) | Fragment | Kích thước (byte) | Fragment | Kích thước (byte) | Fragment |
|---|---|---|---|---|---|
| 100 | 1 | 3600 | 3 | 7100 | 5 |
| 600 | 1 | 4100 | 3 | 7600 | 6 |
| 1100 | 1 | 4600 | 4 | 8100 | 6 |
| 1600 | 2 | 5100 | 4 | 8600 | 6 |
| 2100 | 2 | 5600 | 4 | 9100 | 7 |
| 2600 | 2 | 6100 | 5 | 9600 | 7 |
| 3100 | 3 | 6600 | 5 | 10000 | 7 |

Mọi giá trị đo được đều khớp với công thức trên (kiểm tra trong `data/ping_fragments.csv`).

**4. Vẽ đồ thị số fragment theo kích thước gói.**

Đồ thị có dạng **bậc thang**: số fragment tăng thêm 1 mỗi khi kích thước dữ liệu vượt thêm 1480 byte.

![Hình 5 – Số fragment theo kích thước gói](images/fig05.png)

*Hình 5 – Số fragment theo kích thước gói*

**5. Làm thế nào để thay đổi trường TTL bằng ping?**

Trên Windows dùng tham số `-i`, trên Linux dùng `-t`:

```text
ping -i <TTL> <địa chỉ>        (Windows)
ping -t <TTL> <địa chỉ>        (Linux)
```

> **Sửa so với bản gốc:** bản gốc ghi `-i <thời gian sống tính bằng mili giây>`. TTL không đo bằng thời gian mà là **số bước nhảy (hop)** tối đa: mỗi router giảm TTL đi 1 và hủy gói khi TTL về 0.

![Hình 6 – Đặt TTL = 64 bằng ping -i](images/fig06.png)

*Hình 6 – Đặt TTL = 64 bằng ping -i*

**6. Trường dữ liệu của gói ping chứa gì?**

Trường dữ liệu (payload) chứa chuỗi byte do tiện ích ping sinh ra để đạt kích thước yêu cầu. Trên Windows đó là chuỗi chữ cái lặp lại `abcdefghijklmnopqrstuvw…`. Bên nhận gửi trả nguyên vẹn chuỗi này trong Echo Reply, nhờ đó có thể kiểm tra tính toàn vẹn và đo thời gian khứ hồi (RTT).

![Hình 7 – Dữ liệu của gói ping](images/fig07.png)

*Hình 7 – Dữ liệu của gói ping*

## 2. Traffic của tiện ích tracert

**Traceroute (`tracert`)** xác định đường đi của gói tới đích bằng cách gửi các gói ICMP Echo với TTL tăng dần 1, 2, 3, … Mỗi router làm TTL về 0 sẽ gửi lại thông báo **ICMP Time Exceeded**, từ đó lộ ra địa chỉ của nó.

```text
tracert -d chu292.github.io
```

![Hình 8 – Sử dụng tracert](images/fig08.png)

*Hình 8 – Sử dụng tracert*

![Hình 9 – Traffic của tracert](images/fig09.png)

*Hình 9 – Traffic của tracert*

**1. Header IP có bao nhiêu byte? Trường dữ liệu có bao nhiêu byte?**

Header IP dài **20 byte** (Header Length = 5 × 4 byte), trường dữ liệu ICMP dài **64 byte** (toàn byte 0).

![Hình 10 – Header IP 20 byte, dữ liệu 64 byte](images/fig10.png)

*Hình 10 – Header IP 20 byte, dữ liệu 64 byte*

**2. Trường TTL thay đổi thế nào giữa các gói ICMP liên tiếp của tracert, và vì sao?**

tracert gửi mỗi giá trị TTL ba lần, bắt đầu từ TTL = 1 rồi tăng dần 1 sau mỗi lượt. Router thứ n trên đường đi giảm TTL về 0, hủy gói và gửi về **ICMP Time Exceeded (type 11)**, nhờ đó tracert biết địa chỉ của router đó. Quá trình kết thúc khi đích trả về **Echo Reply**.

> **Lưu ý về bản capture:** trong Hình 9 và Hình 11, đích trả lời ngay ở bước 1 (gói `ttl=1` đã nhận được Echo Reply với TTL = 255) và tracert kết thúc sau **1 hop**. Nguyên nhân là chế độ NAT của VirtualBox tự xử lý ICMP thay cho máy ảo: nó gửi gói ra ngoài từ máy host và tự tạo reply, nên máy ảo không thấy các router trung gian và không có gói Time Exceeded nào. Muốn thấy đầy đủ các hop, cần chạy tracert trên máy thật hoặc dùng chế độ mạng Bridged.

**3. Gói ICMP của tracert khác gói ICMP của ping thế nào?**

Cả hai đều là ICMP Echo Request (type 8). Khác biệt là ping gửi với TTL mặc định lớn (128 trên Windows) để tới được đích, còn tracert **cố ý đặt TTL nhỏ và tăng dần** để nhận thông báo lỗi từ các router trung gian. Dữ liệu của tracert là 64 byte 0, của ping là chuỗi chữ cái.

**4. ICMP reply và ICMP error khác nhau thế nào, vì sao cần cả hai?**

- **ICMP Echo Reply (type 0)**: đích xác nhận đã nhận gói, dùng để kiểm tra khả năng kết nối và đo RTT;
- **ICMP error**, ở đây là **Time Exceeded (type 11)**: router trung gian báo gói bị hủy do hết TTL. Các lỗi khác gồm Destination Unreachable (type 3)…

tracert cần cả hai: các thông báo lỗi cho biết từng router trên đường, còn Echo Reply cho biết đã tới đích.

**5. Nếu bỏ tham số `-d` thì tracert thay đổi gì, sinh thêm traffic nào?**

Không có `-d`, tracert thực hiện **phân giải ngược DNS (reverse lookup)** cho từng địa chỉ IP trung gian, nên chạy chậm hơn và sinh thêm các truy vấn **DNS PTR** (`x.x.x.x.in-addr.arpa`) tới DNS server.

![Hình 11 – tracert không có -d](images/fig11.png)

*Hình 11 – tracert không có -d*

## 3. Traffic HTTP

**HTTP** là giao thức tầng ứng dụng theo mô hình yêu cầu–phản hồi (request–response). Lọc bằng filter `http`:

![Hình 12 – Các gói HTTP bắt được](images/fig12.png)

*Hình 12 – Các gói HTTP bắt được*

Yêu cầu `GET / HTTP/1.1` tới `connectivity-check.ubuntu.com` (header `Host`, `Accept`, `Connection`):

![Hình 13 – Thông điệp GET](images/fig13.png)

*Hình 13 – Thông điệp GET*

Server trả lời mã **200 OK** kèm dữ liệu được yêu cầu:

![Hình 14 – Phản hồi 200 OK](images/fig14.png)

*Hình 14 – Phản hồi 200 OK*

Mã **204 No Content** được NetworkManager của Ubuntu dùng để **kiểm tra kết nối Internet (connectivity check)**: nếu nhận đúng 204 với phần thân rỗng thì máy đang có Internet thật và không bị một **captive portal** chặn giữa đường.

![Hình 15 – Phản hồi 204 No Content](images/fig15.png)

*Hình 15 – Phản hồi 204 No Content*

## 4. Traffic DNS

**DNS** chuyển tên miền thành địa chỉ IP. Máy gửi truy vấn A (IPv4) và AAAA (IPv6) cho `chu292.github.io` và nhận về các địa chỉ `185.199.108–111.153`.

![Hình 16 – Traffic DNS](images/fig16.png)

*Hình 16 – Traffic DNS*

Một truy vấn DNS được đóng gói trong UDP với cổng đích **53**, gửi từ `192.168.0.110` tới resolver `192.168.0.1`:

![Hình 17 – Cấu trúc gói truy vấn DNS](images/fig17.png)

*Hình 17 – Cấu trúc gói truy vấn DNS*

**1. Vì sao địa chỉ nhận truy vấn DNS không trùng với địa chỉ website?**

Truy vấn DNS gửi tới **DNS resolver** được cấu hình trên máy (router `192.168.0.1` hoặc `8.8.8.8`), không gửi tới website. Lúc này máy chưa biết IP của website, nên phải hỏi resolver trước rồi mới kết nối tới IP nhận được.

**2. Có những loại truy vấn DNS nào?**

| Bản ghi | Ý nghĩa |
|---|---|
| A | Tên miền → địa chỉ IPv4 |
| AAAA | Tên miền → địa chỉ IPv6 |
| CNAME | Bí danh (alias) của tên miền |
| MX | Máy chủ thư của miền |
| NS | Máy chủ DNS có thẩm quyền của miền |
| PTR | Phân giải ngược: IP → tên miền |
| TXT | Văn bản tùy ý (SPF, xác minh miền…) |
| SOA | Thông tin quản trị của vùng (zone) |

Theo cách thực hiện, truy vấn còn chia thành **đệ quy (recursive)** và **lặp (iterative)**.

**3. Khi nào cần truy vấn DNS riêng để tải ảnh trên trang?**

Khi ảnh nằm ở **tên miền khác** với trang, ví dụ `cdn.example.com` hay một CDN bên ngoài. Trình duyệt phải phân giải từng tên miền mới (trừ khi kết quả đã có trong cache); ảnh cùng tên miền với trang thì không cần truy vấn thêm.

## 5. Traffic ARP

**ARP** tìm địa chỉ MAC tương ứng với một địa chỉ IP trong mạng cục bộ.

![Hình 18 – Traffic ARP](images/fig18.png)

*Hình 18 – Traffic ARP*

![Hình 19 – ARP request](images/fig19.png)

*Hình 19 – ARP request*

![Hình 20 – ARP reply](images/fig20.png)

*Hình 20 – ARP reply*

**1. Trong gói ARP có những địa chỉ MAC nào, chúng nhận diện thiết bị gì?**

| Địa chỉ MAC | Thiết bị |
|---|---|
| `68:3e:26:09:87:f1` (Intel) | Card Wi-Fi của máy phân tích, IP `192.168.0.110` |
| `9c:a2:f4:58:3e:a0` (TP-Link) | Router/gateway, IP `192.168.0.1` |
| `00:00:00:00:00:00` | Trường Target MAC trong request: địa chỉ cần tìm, chưa biết |

ARP request thông thường gửi tới địa chỉ broadcast `ff:ff:ff:ff:ff:ff`. Request trong Hình 19 lại gửi **unicast** thẳng tới MAC của router: đây là cách hệ điều hành **kiểm tra lại (refresh) mục ARP cache** đã có. Reply luôn là unicast.

**2. Trong gói HTTP có những địa chỉ MAC nào, chúng nhận diện thiết bị gì?**

MAC nguồn là card mạng của máy (`68:3e:26:09:87:f1`), còn MAC đích là **router** (`9c:a2:f4:58:3e:a0`), **không phải** web server. Địa chỉ MAC chỉ có ý nghĩa trong một đoạn mạng; gói đi ra Internet được gửi tới gateway, còn địa chỉ IP đích vẫn là IP của server.

**3. Vì sao ARP request chứa địa chỉ IP nguồn?**

Để bên nhận biết ai đang hỏi và **gửi reply trực tiếp** về đúng thiết bị đó. Đồng thời bên nhận ghi luôn cặp (IP nguồn, MAC nguồn) vào ARP cache của mình, nên khỏi phải hỏi ngược lại.

## 6. Traffic của nslookup

**nslookup** là DNS client dạng dòng lệnh. Lọc theo DNS resolver của mạng NAT VirtualBox (`ip.addr == 10.0.2.3`), rồi chạy lần lượt:

```text
nslookup chu292.github.io
nslookup -type=NS chu292.github.io
```

![Hình 21 – nslookup không có -type=NS](images/fig21.png)

*Hình 21 – nslookup không có -type=NS*

![Hình 22 – Traffic của nslookup không có -type=NS](images/fig22.png)

*Hình 22 – Traffic của nslookup không có -type=NS*

![Hình 23 – nslookup với -type=NS](images/fig23.png)

*Hình 23 – nslookup với -type=NS*

![Hình 24 – Traffic của nslookup với -type=NS](images/fig24.png)

*Hình 24 – Traffic của nslookup với -type=NS*

**1. Hai lần chạy khác nhau thế nào?**

Cả hai lần đều bắt đầu bằng truy vấn **PTR** `3.2.0.10.in-addr.arpa` (nslookup tìm tên của chính DNS server). Lần thứ nhất gửi truy vấn **A/AAAA** và nhận về địa chỉ IP của website. Lần thứ hai gửi truy vấn **NS**; vì `chu292.github.io` không có bản ghi NS riêng, server trả về bản ghi **SOA** của vùng `github.io` trong phần Authority.

**2. Trường “Answers” của DNS response chứa gì?**

Các bản ghi tài nguyên (resource records) trả lời đúng loại truy vấn: tên, loại (A, AAAA, NS, CNAME, MX…), lớp (IN), **TTL** và dữ liệu (địa chỉ IP, tên máy chủ…).

**3. Tên các server trả về phản hồi có thẩm quyền (authoritative) là gì?**

Theo bản ghi SOA nhận được, máy chủ chính có thẩm quyền của vùng `github.io` là **`ns-1622.awsdns-10.co.uk`** (Amazon Route 53, hộp thư quản trị `awsdns-hostmaster.amazon.com`). Resolver `10.0.2.3` chỉ chuyển tiếp nên trả lời **không có thẩm quyền (non-authoritative)**.

## 7. Traffic FTP

Lọc bằng `ftp || ftp-data` và kết nối tới FTP server công khai dùng để thử nghiệm:

```text
ftp ftp.dlptest.com
Name: dlpuser
Password: (mật khẩu công khai của server thử nghiệm dlptest.com)
```

![Hình 25 – Kết nối tới FTP server](images/fig25.png)

*Hình 25 – Kết nối tới FTP server*

![Hình 26 – Phân tích phiên FTP](images/fig26.png)

*Hình 26 – Phân tích phiên FTP*

Trong Hình 26 có thể thấy các lệnh `USER dlpuser` và `PASS …` ở dạng **bản rõ (plaintext)**: FTP không mã hóa, nên mọi thông tin đăng nhập đều đọc được trên đường truyền. Ở đây đó là tài khoản công khai của server thử nghiệm; với dữ liệu thật nên dùng **SFTP** hoặc **FTPS**.

**1. Gói FTP-DATA chứa bao nhiêu byte dữ liệu?**

**1073 byte**: đó là danh sách thư mục trả về cho lệnh `LIST`.

**2. Cổng tầng giao vận cho FTP được chọn thế nào?**

FTP dùng **hai kết nối**:

- **kênh điều khiển (control)**: server luôn lắng nghe ở cổng **21**;
- **kênh dữ liệu (data)**: ở chế độ **active**, server mở kết nối từ cổng **20** tới cổng do client báo bằng lệnh `PORT`; ở chế độ **passive**, server báo cho client một cổng động. Trong phiên này client dùng chế độ passive mở rộng (`EPSV`), server trả `229 Entering Extended Passive Mode (|||1046|)`, nên kênh dữ liệu đi qua cổng **1046**.

> **Sửa so với bản gốc:** bản gốc chỉ trả lời “cổng 21”. Đó là cổng của kênh điều khiển; cổng của kênh dữ liệu được chọn theo chế độ active hoặc passive như trên.

**3. Gói FTP khác gói FTP-DATA thế nào?**

| | FTP | FTP-DATA |
|---|---|---|
| Kênh | Điều khiển | Dữ liệu |
| Nội dung | Lệnh (`USER`, `PASS`, `LIST`, `RETR`…) và mã trả lời (`220`, `230`, `226`…) | Nội dung file hoặc danh sách thư mục |
| Cổng | 21 | 20 (active) hoặc cổng động (passive) |
| Thời gian sống | Suốt phiên | Mở và đóng cho mỗi lần truyền |

## 8. Traffic DHCP

**DHCP** tự động cấp cho thiết bị địa chỉ IP, subnet mask, gateway và DNS server. Đầy đủ gồm 4 bước **DORA**: Discover → Offer → Request → Ack.

![Hình 27 – Traffic DHCP](images/fig27.png)

*Hình 27 – Traffic DHCP*

![Hình 28 – Trao đổi DHCP (DORA)](images/fig28.png)

*Hình 28 – Trao đổi DHCP (DORA)*

Trong bản capture chỉ có hai gói **REQUEST** và **ACK**: máy ảo đã nhớ địa chỉ cũ nên khi khởi động lại mạng nó xin lại ngay địa chỉ đó (trạng thái INIT-REBOOT), bỏ qua Discover/Offer.

**1. DHCP Discover và DHCP Request khác nhau thế nào?**

| | Discover | Request |
|---|---|---|
| Mục đích | Tìm DHCP server | Xin (hoặc gia hạn) một địa chỉ cụ thể |
| Thời điểm | Bước đầu tiên | Sau khi nhận Offer, hoặc khi gia hạn hay xin lại địa chỉ cũ |
| Nội dung | Thông tin client (MAC, các tham số muốn nhận) | Thêm địa chỉ được yêu cầu (option 50) và định danh server đã chọn (option 54) |
| Gửi tới | Broadcast `255.255.255.255` | Broadcast (khi chưa có IP) hoặc unicast tới server (khi gia hạn) |

**2. Địa chỉ MAC và IP nguồn/đích thay đổi thế nào trong các gói DHCP, vì sao?**

- Gói của client (Discover, Request): IP nguồn **0.0.0.0** (chưa có địa chỉ), IP đích **255.255.255.255**, MAC nguồn là MAC của client, MAC đích là broadcast `ff:ff:ff:ff:ff:ff`;
- Gói của server (Offer, Ack): IP nguồn là IP của server (`10.0.2.2`), gửi tới broadcast (hoặc tới địa chỉ được cấp), MAC nguồn là MAC của server.

Client phải dùng broadcast vì lúc đó chưa có IP và chưa biết server ở đâu. Sau khi nhận ACK, client mới dùng địa chỉ được cấp.

**3. Địa chỉ IP của DHCP server là gì?**

**`10.0.2.2`**: đây là DHCP server tích hợp trong mạng NAT của VirtualBox, IP nguồn của gói DHCP ACK trong Hình 27. Địa chỉ này cũng nằm trong option 54 (*DHCP Server Identifier*).

**4. Nếu xóa filter `bootp` (hoặc `dhcp`) thì sao?**

Wireshark hiển thị lại **toàn bộ** gói đã bắt (ARP, DNS, TCP, TLS…), khiến các gói DHCP bị lẫn trong số lượng lớn gói khác. Filter chỉ ảnh hưởng tới việc hiển thị (**display filter**), không làm mất dữ liệu đã capture. (`bootp` là tên filter cũ, bản Wireshark mới dùng `dhcp`.)

## Kết luận

Đã quan sát traffic giữa máy người dùng và Internet theo cả hai chiều, và phân tích chuỗi lệnh cùng các trường dữ liệu dịch vụ của ICMP (ping, tracert), HTTP, DNS, ARP, FTP và DHCP. Một số điểm rút ra:

- phân mảnh IPv4 được điều khiển bằng bit MF và Fragment Offset; số fragment tăng theo bậc 1480 byte;
- tracert dựa vào TTL tăng dần và thông báo ICMP Time Exceeded;
- địa chỉ MAC chỉ có ý nghĩa trong một đoạn mạng (gói ra Internet mang MAC của router), còn địa chỉ IP xác định điểm cuối;
- DNS và DHCP phụ thuộc vào resolver hoặc server cục bộ; FTP truyền cả mật khẩu ở dạng bản rõ.

Qua bài đã biết cách đọc cấu trúc gói tin và dùng display filter của Wireshark để chỉ giữ lại các gói cần phân tích.
