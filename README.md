# Computer Networks

Các bài lab môn **«Компьютерные сети»** (Mạng máy tính) – ITMO.

Mỗi lab có báo cáo tiếng Việt (thuật ngữ kỹ thuật giữ tiếng Anh) ở dạng Markdown và Word, kèm hình minh họa.

| Lab | Chủ đề | Nội dung chính |
|---|---|---|
| [Lab 1](Lab1_Signal_Encoding) | Mã hóa vật lý và mã hóa logic | NRZ, RZ, PAM-5, Manchester, MLT-3, 4B/5B, scrambling; tính phổ tần và băng thông |
| [Lab 2](Lab2_Wireshark_Traffic_Analysis) | Phân tích traffic bằng Wireshark | ping, tracert, HTTP, DNS, ARP, nslookup, FTP, DHCP |
| [Lab 3](Lab3_Routed_Network_Admin) | Quản trị mạng có định tuyến | IPv4, route tĩnh, IP forwarding, netcat, iptables |

## Cấu trúc

```text
Lab1_Signal_Encoding/
  Lab1_Report.md / .docx
  src/encoding.py            mã hóa thông điệp và tính đặc trưng tần số
  src/output/encoding.txt    kết quả chạy
  images/
Lab2_Wireshark_Traffic_Analysis/
  Lab2_Report.md / .docx
  data/ping_fragments.csv    số fragment theo kích thước gói ping
  diagrams/                  mã nguồn Graphviz của sơ đồ
  images/
Lab3_Routed_Network_Admin/
  Lab3_Report.md / .docx
  diagrams/                  mã nguồn Graphviz của topology
  images/
```

Chạy lại phần tính toán của Lab 1:

```bash
python3 Lab1_Signal_Encoding/src/encoding.py
```

## Ghi chú

Các báo cáo đã sửa lỗi của bản gốc, ghi rõ trong các ô *“Sửa so với bản gốc”*, ví dụ:

- **Lab 1:** tính lại cận dưới của phổ và tần số trung bình của NRZ, RZ, PAM-5, MLT-3 cho thống nhất với phân tích chuỗi bit;
- **Lab 2:** TTL tính bằng số hop chứ không phải mili giây; cổng của kênh dữ liệu FTP; giải thích tracert chỉ có 1 hop trong mạng NAT của VirtualBox;
- **Lab 3:** vị trí đặt luật chặn theo IP nguồn; luật UDP `--sport`/`--dport`; bằng chứng “Network is unreachable” là lỗi định tuyến chứ không phải tác dụng của iptables.

## Tác giả

Chu Van Doan — ITMO University, nhóm N3347.
