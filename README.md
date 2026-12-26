# Phát hiện và đánh giá vết nứt mặt đường nhựa bằng xử lý ảnh

Chỉ dùng kỹ thuật xử lý ảnh trong giáo trình (Chương 1–8). Không dùng AI hay học sâu.

## 👥 Thành viên nhóm

* Nguyễn Khánh Hòa
* Nguyễn Khánh Ly
* Nguyễn Hải Duyên

## 🌐 Dùng thử ngay trên web

**https://conyeume846-ui.github.io/DuAn_VetNut_MatDuong/**: lần đầu chờ khoảng 30 giây để tải bộ xử lý; ảnh được xử lý ngay trong trình duyệt, không gửi lên mạng.

| Thẻ | Dùng để |
| --- | --- |
| Phân tích ảnh | Kéo ảnh vào (hoặc bấm *Dùng ảnh mẫu*): điểm 0–100, xếp loại, ảnh tô màu, bảng từng vết nứt |
| Chấm bộ ảnh có nhãn | Chọn thư mục một bộ ảnh (`image/` + `mask/`, hoặc `hong/` + `lanh/`): P / R / F1 từng ảnh, ảnh so sánh đúng / thừa / sót |
| Các bước xử lý | Bấm (1) … (9): ảnh của bước đó, công thức trong giáo trình, file và dòng code |
| Lịch sử | Mọi lần phân tích / chấm đều tự lưu; mở lại, xuất file, nhập file sang máy khác |
| Giới thiệu | Đề tài, 2 công đoạn, bảng độ chính xác trên tập test |

## 🚀 Chạy trên máy

1. Cài [Python 3.9+](https://www.python.org/downloads/) (tick **Add python.exe to PATH**).
2. Bấm nút xanh **Code → Download ZIP** ở trên trang này, giải nén.
3. Nhấp đúp **`CHAY_WEB.bat`**: trình duyệt mở `http://localhost:8000`, kéo ảnh mặt đường vào là ra kết quả.

| Tài liệu | Nội dung |
| --- | --- |
| [HUONG_DAN_CHAY_DU_AN.md](HUONG_DAN_CHAY_DU_AN.md) | Hướng dẫn chi tiết từng bước, lỗi thường gặp |
| [bao_cao/PHAN_TICH_ANH_SAI.md](bao_cao/PHAN_TICH_ANH_SAI.md) | Độ chính xác trên toàn bộ tập test, máy sai ở đâu và vì sao |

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
├── phan_tich_anh_sai.py        ← đo toàn bộ tập test, tìm lý do máy sai
├── bao_cao/                     ← báo cáo phân tích ảnh sai
├── DuAnHuHongMatDuong_Colab.ipynb ← bản notebook để chạy trên Google Colab
├── xu_ly/                       ← code xử lý ảnh; số trong tên file = thứ tự chạy
│   ├── buoc1_cau_hinh.py          ← (1) thư viện, bảng tham số CAU_HINH, đọc / ghi ảnh
│   ├── buoc2_he_thong.py          ← (2) ĐIỀU PHỐI: phan_tich(anh) gọi (3)→(7) rồi chấm điểm 0–100
│   ├── buoc3_tien_xu_ly.py        ← (3) cân bằng trắng, xám, bilateral, xóa hạt đá, log
│   ├── buoc4_chat_luong.py        ← (4) cảnh báo ảnh tối / chói / mờ
│   ├── buoc5_khoanh_mat_duong.py  ← (5) CÔNG ĐOẠN 1: khoanh mặt đường
│   ├── buoc6_vet_nut.py           ← (6) CÔNG ĐOẠN 2: tìm và đo vết nứt
│   ├── buoc7_phan_loai.py         ← (7) loại nứt, mức độ, xếp loại ASTM
│   ├── buoc8_xuat_ket_qua.py      ← (8) vẽ kết quả, lưu PNG / CSV / JSON
│   ├── buoc8_giao_dien_web.py     ← (8) nối với trang web; chấm luôn nếu ảnh có đáp án
│   └── buoc9_danh_gia.py          ← (9) P / R / F1 theo train / validation / test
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
python main.py "..\ẢNH\07_ANH_KHONG_NHAN_Internet"
```

Đo độ chính xác trên 6 bộ ảnh có nhãn:

```powershell
python danh_gia_bo_anh.py "..\ẢNH"
```

Tùy chọn của `main.py`: `--mm 1.5` (tỉ lệ mm / điểm ảnh), `--khong-khoanh` (tắt công đoạn 1), `--ra thu_muc` (nơi lưu).

Không cài được Python thì dùng `DuAnHuHongMatDuong_Colab.ipynb` trên Google Colab, chạy lần lượt ô (1) → (9), rồi phần A, B hoặc C.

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

* Mới phát hiện **vết nứt**, chưa có ổ gà, bong tróc, lún. Điểm 0–100 chỉ phản ánh vết nứt.
* Vết nứt rộng hơn 15 điểm ảnh bị sót nhiều; vạch sơn bong, nắp cống, khe đá to dễ bị báo nhầm (xem [phân tích ảnh sai](bao_cao/PHAN_TICH_ANH_SAI.md)).
* Tỉ lệ mm / điểm ảnh là giả định (mặc định 2 mm), cần vật mốc trong ảnh để đo đúng.
* Công đoạn 1 có thể nhầm tường xi măng hoặc vỉa hè xám cạnh đường là mặt đường.
* Điểm 0–100 là xấp xỉ cách tính PCI, chưa so với khảo sát thực địa.
