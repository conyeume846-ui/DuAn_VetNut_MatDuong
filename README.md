# Phát hiện và đánh giá vết nứt mặt đường nhựa bằng xử lý ảnh

Chỉ dùng kỹ thuật xử lý ảnh trong giáo trình (Chương 1–8). Không dùng AI hay học sâu.

## 🌐 Dùng thử ngay trên web

**https://conyeume846-ui.github.io/DuAn_VetNut_MatDuong/**: mở link, kéo ảnh mặt đường vào. Lần đầu chờ khoảng 30 giây để tải bộ xử lý; ảnh được xử lý ngay trong trình duyệt, không gửi lên mạng.

## 🚀 Chạy trên máy

1. Cài [Python 3.9+](https://www.python.org/downloads/) (tick **Add python.exe to PATH**).
2. Bấm nút xanh **Code → Download ZIP** ở trên trang này, giải nén.
3. Nhấp đúp **`CHAY_WEB.bat`**: trình duyệt mở `http://localhost:8000`, kéo ảnh mặt đường vào là ra kết quả.

| Tài liệu | Nội dung |
| --- | --- |
| [HUONG_DAN_CHAY_DU_AN.md](HUONG_DAN_CHAY_DU_AN.md) | Hướng dẫn chi tiết từng bước, lỗi thường gặp |

## Ý tưởng: 2 công đoạn

```
Ảnh ──► CÔNG ĐOẠN 1: khoanh mặt đường ──► CÔNG ĐOẠN 2: tìm vết nứt trong mặt đường ──► phân loại, mức độ, điểm ASTM
        (bỏ trời, cây, cỏ, nhà)              (black-hat, ngưỡng trễ, xương hóa)
```

| Công đoạn | Kỹ thuật | Giáo trình |
| --- | --- | --- |
| 1. Khoanh mặt đường | HSV, chọn điểm ảnh xám (`inRange`) | CT 1.6, CT 5.2 |
|  | Gần màu mẫu ở giữa - dưới ảnh (khoảng cách màu Lab, Delta E) | CT 5.4 |
|  | Phép đóng, phép mở | CT 6.4 |
|  | Vùng liên thông phủ ô màu mẫu | CT 1.11 |
|  | Lấp lỗ, co mép | CT 6.5, CT 6.3 |
| Tiền xử lý | Cân bằng trắng, bilateral, mở xám, log | CT 5.7, CT 3.6, CT 6.11, CT 2.8 |
| 2. Tìm vết nứt | Black-hat, ngưỡng trễ, đóng | CT 6.6, CT 2.10, CT 7.2, CT 6.4 |
|  | Vùng liên thông, xương hóa, khoảng cách, Hough | CT 1.11, CT 6.7, CT 7.5 |
| Chấm điểm | Mức độ theo bề rộng, 7 mức PCI (ASTM D6433, xấp xỉ) | |

## Cấu trúc thư mục

```
DuAn_VetNut_MatDuong/
├── README.md                    ← file này
├── CHAY_WEB.bat                 ← nhấp đúp để mở giao diện web
├── index.html, web/             ← giao diện web (GitHub Pages)
├── web_app.py                   ← máy chủ web chạy trên máy
├── HUONG_DAN_CHAY_DU_AN.md      ← hướng dẫn chi tiết
├── requirements.txt             ← thư viện cần cài
├── main.py                      ← phân tích 1 ảnh hoặc cả thư mục ảnh
├── danh_gia_bo_anh.py           ← đo độ chính xác theo train / validation / test
├── DuAnHuHongMatDuong_Colab.ipynb ← bản notebook để chạy trên Google Colab
├── xu_ly/                       ← toàn bộ code xử lý ảnh, mỗi file một bước
│   ├── cau_hinh.py              ← tham số CAU_HINH, hàm đọc / ghi / hiển thị ảnh
│   ├── anh_mau.py               ← tạo ảnh mẫu có đáp án để kiểm thử
│   ├── chat_luong.py            ← B1: kiểm tra ảnh tối, chói, mờ
│   ├── tien_xu_ly.py            ← B2: tiền xử lý
│   ├── o_ga.py                  ← ổ gà (mặc định tắt) + hàm lấp lỗ
│   ├── khoanh_mat_duong.py      ← CÔNG ĐOẠN 1
│   ├── vet_nut.py               ← CÔNG ĐOẠN 2
│   ├── phan_loai.py             ← loại nứt, mức độ, điểm trừ ASTM
│   ├── he_thong.py              ← ghép tất cả: hàm phan_tich(anh)
│   ├── xuat_ket_qua.py          ← vẽ kết quả, lưu PNG / JSON / CSV
│   ├── giao_dien_web.py         ← cầu nối giữa trang web và phan_tich
│   └── danh_gia.py              ← Precision / Recall / F1, quy trình 3 tập
├── du_lieu/                     ← hướng dẫn chuẩn bị bộ ảnh
└── ket_qua/                     ← kết quả sinh ra khi chạy
```

## Cài đặt (máy tính)

1. Cài Python 3.9 trở lên từ https://www.python.org (khi cài, tick ô **Add Python to PATH**).
2. Mở PowerShell trong thư mục dự án, cài thư viện:

```powershell
pip install -r requirements.txt
```

## Cách dùng

Phân tích một ảnh (kết quả vào `ket_qua/`):

```powershell
python main.py "duong_dan\anh.jpg" --hien
```

Phân tích cả thư mục ảnh, ví dụ bộ ảnh không nhãn:

```powershell
python main.py "D:\check ảnh\ẢNH\07_ANH_KHONG_NHAN_Internet"
```

Đo độ chính xác trên 6 bộ ảnh có nhãn:

```powershell
python danh_gia_bo_anh.py "D:\check ảnh\ẢNH"
```

Tùy chọn của `main.py`: `--mm 1.5` (tỉ lệ mm / điểm ảnh), `--khong-khoanh` (tắt công đoạn 1), `--ra thu_muc` (nơi lưu).

Không cài được Python thì dùng `DuAnHuHongMatDuong_Colab.ipynb` trên Google Colab, chạy lần lượt ô 1 → 13, rồi ô 14, 15 hoặc 16.

## Dữ liệu: 3 tập train / validation / test

Mọi bộ dùng để đo đều **có nhãn**. Mỗi bộ được chia khoảng 70% / 15% / 15%:

| Tập | Dùng để |
| --- | --- |
| `1_TRAIN` | Thử nhiều cặp ngưỡng, giữ 3 cặp tốt nhất (chỉnh tham số bằng tay, không phải AI) |
| `2_VALIDATION` | Chọn 1 cặp tốt nhất trên ảnh chưa dùng để chỉnh |
| `3_TEST` | Đo một lần duy nhất, số liệu đưa vào báo cáo |

Xem `du_lieu/HUONG_DAN_DU_LIEU.md`.

## Kết quả đầu ra

* `<tên>_ket_qua.png`: vết nứt tô màu (vàng nhẹ, cam trung bình, đỏ nặng), viền xanh lơ là mặt đường đã khoanh, ngoài mặt đường bị làm tối.
* `<tên>.json`, `<tên>.csv`: số vết nứt, chiều dài, bề rộng, vị trí, điểm 0–100, xếp loại.
* `tong_hop.csv` (khi chạy cả thư mục), `do_chinh_xac.csv` (khi đánh giá).

## Giới hạn

* Tỉ lệ mm / điểm ảnh là giả định (mặc định 2 mm), cần vật mốc trong ảnh để đo đúng.
* Công đoạn 1 có thể nhầm tường xi măng hoặc vỉa hè xám cạnh đường là mặt đường.
* Điểm 0–100 là xấp xỉ cách tính PCI, chưa so với khảo sát thực địa.
