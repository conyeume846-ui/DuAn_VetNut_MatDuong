# Dữ liệu ảnh

Bộ ảnh nặng (khoảng 600 MB) nên không để trong thư mục dự án (không đưa lên GitHub). Bộ ảnh nằm ngay cạnh dự án:

`DU_AN_XLA\ẢNH` (tức là `..\ẢNH` khi đứng trong thư mục dự án)

## Cấu trúc mỗi bộ (đều có nhãn)

```
01_CRACK500_DaiHocTemple_My/
├── 1_TRAIN/       image/ + mask/      ← chỉnh tham số
├── 2_VALIDATION/  image/ + mask/      ← chọn tham số
├── 3_TEST/        image/ + mask/      ← chấm điểm cuối
└── DANH_SACH_2_VALIDATION.txt         ← ảnh nào đã chuyển sang validation
```

* `image/` và `mask/` có ảnh cùng tên; trong mask, màu trắng là vết nứt.
* Bộ 06 (Việt Nam) dùng `hong/` và `lanh/` thay cho `image/` + `mask/`.

| Bộ | Train | Validation | Test |
| --- | --- | --- | --- |
| 01 CRACK500 (Mỹ) | 2354 | 504 | 505 |
| 02 GAPs (Đức) | 357 | 76 | 76 |
| 03 CrackTree200 (Trung Quốc) | 144 | 31 | 31 |
| 04 Sylvie Chambon (Pháp) | 106 | 23 | 26 |
| 05 CrackForest (Bắc Kinh) | 82 | 18 | 18 |
| 06 UNETI (Việt Nam), hỏng / lành | 620 / 63 | 131 / 14 | 121 / 19 |

Tập test giữ nguyên như trước. Validation lấy ngẫu nhiên (seed 42) từ phần chỉnh cũ, sao cho đủ khoảng 15% cả bộ.

## Bộ 07: ảnh không nhãn

`07_ANH_KHONG_NHAN_Internet/` có 16 ảnh lấy từ Wikimedia Commons. Bộ này không có đáp án, nên **không thuộc dataset đánh giá**, chỉ dùng để chạy thử và minh họa công đoạn 1 (ảnh chụp xa có trời, cây, cỏ).

## Đẩy ảnh lên để kiểm tra

| Muốn làm | Dùng file | Ở đâu |
| --- | --- | --- |
| Chọn độ nhạy cho 6 bộ, bản rút gọn (ô C Colab) | `ANH_DO_CHINH_XAC.zip` (74 MB) | `ẢNH\ZIP_CHO_COLAB` → kéo vào Google Drive |
| Chấm từng bộ (ô B Colab) | `<bộ>_3_TEST.zip` | `ẢNH\ZIP_CHO_COLAB` → bấm Chọn tệp ở ô B |
| Chạy trên máy | thư mục `ẢNH` | `python danh_gia_bo_anh.py "..\ẢNH"` |
