# Đo trên toàn bộ tập test và phân tích ảnh sai

Đo **cả 796 ảnh test** của 6 bộ, không lấy mẫu. Với 5 bộ có đáp án vẽ tay, độ nhạy k được chọn trên 30 ảnh train và 30 ảnh validation; ảnh test không dùng để chọn.

## 1. Kết quả

| Bộ ảnh | Độ nhạy k | Ảnh test | P | R | F1 |
| --- | --- | --- | --- | --- | --- |
| CRACK500 (Mỹ) | 1.5 | 505 | 34% | 44% | **35%** |
| GAPs (Đức) | 2.0 | 76 | 57% | 53% | **51%** |
| CrackTree200 (Trung Quốc) | 2.0 | 31 | 61% | 61% | **60%** |
| Sylvie Chambon (Pháp) | 1.5 | 26 | 50% | 46% | **39%** |
| CrackForest (Bắc Kinh) | 2.0 | 18 | 85% | 86% | **84%** |

Bộ UNETI (Việt Nam) chỉ có nhãn hỏng / lành, k = 3.0 (mặc định), 140 ảnh test:

| Nhãn thật | Đoán đúng | Tỉ lệ |
| --- | --- | --- |
| Hỏng | 115 / 121 | 95% |
| Lành | 10 / 19 | 53% |
| Chung | 125 / 140 | 89% |

Đọc con số 89% cần cẩn thận: ảnh hỏng chiếm 86%, nên một máy lúc nào cũng nói "hỏng" cũng đạt 86%. Điểm yếu thật là **báo nhầm gần một nửa số ảnh lành**. Cũng vì lý do này, bộ UNETI không chọn k theo tỉ lệ đoán đúng: làm vậy sẽ ra k = 1.5, mức mà cả 19 ảnh lành đều bị báo hỏng.

## 2. Vết nứt bị sót ở đâu?

Theo dõi từng điểm nứt thật qua các bước, trung bình trên 653 ảnh có vết nứt trong đáp án:

| Điểm nứt thật | Tỉ lệ |
| --- | --- |
| Máy tìm được (R) | 47% |
| Sót vì không vượt ngưỡng black-hat | 36% |
| Sót vì bộ lọc hình dạng (ngắn, nhỏ, không thon dài) | 12% |
| Sót vì bước khoanh mặt đường cắt mất | 5% |

**Vết nứt càng rộng, máy càng sót nhiều:**

| Bề rộng vết nứt thật (điểm ảnh) | Số ảnh | R | F1 |
| --- | --- | --- | --- |
| dưới 4 | 107 | 66% | 59% |
| 4 – 8 | 92 | 67% | 48% |
| 8 – 15 | 169 | 52% | 41% |
| 15 – 25 | 160 | 35% | 32% |
| từ 25 | 125 | 23% | 26% |

Khuôn black-hat là 15 × 15. Phép này chỉ làm nổi vùng tối **hẹp hơn khuôn** (CT 6.6). Vết rộng hơn 15 điểm ảnh thì phần giữa không nổi lên, máy chỉ bắt được mép. CRACK500 có nhiều vết rộng như vậy nên F1 thấp.

## 3. Ví dụ ảnh sai

Hàng trên là ảnh gốc, hàng dưới so với đáp án: xanh lá = đúng, đỏ = báo thừa, xanh dương = bỏ sót.

![Sáu ảnh sai điển hình](anh_sai.jpg)

| Ảnh | Lỗi | Nguyên nhân |
| --- | --- | --- |
| 1 | Sót vết nứt rộng | Vết rộng hơn khuôn black-hat 15 × 15 |
| 2 | Báo thừa khắp ảnh | Khe tối giữa các viên đá to cũng tối và mảnh như vết nứt |
| 3 | Sót vết nứt mờ | Vết chỉ tối hơn nền một chút, không vượt ngưỡng |
| 4 | Sót vết nứt ở mép ảnh | Bước khoanh mặt đường cắt mất vùng tối ở mép |
| 5 | Báo thừa ở song chắn rác | Khe của song chắn tối, thẳng, thon dài |
| 6 | Báo thừa trên vạch sơn | Sơn bong tạo các khe tối trên nền trắng |

Nguồn ảnh: CRACK500 (1, 2, 4), GAPs (3, 6), Sylvie Chambon (5).

## 4. Giới hạn và hướng phát triển

* **Mới phát hiện vết nứt.** Chưa phát hiện ổ gà, bong tróc, lún. Vì vậy điểm 0–100 chỉ phản ánh vết nứt; đường có ổ gà vẫn có thể được điểm cao.
* **Vết nứt rộng:** thử khuôn black-hat lớn hơn, hoặc kết hợp nhiều cỡ khuôn, rồi chọn lại trên train và validation.
* **Vạch sơn, nắp cống, song chắn:** loại vùng sơn theo màu sáng trước khi tìm vết nứt.
* **Khe đá:** lọc hạt đá mạnh hơn khi mặt đường thô.

## 5. Chạy lại

```powershell
python danh_gia_bo_anh.py "..\ẢNH"
python phan_tich_anh_sai.py "..\ẢNH"
```

Lệnh thứ nhất chọn k và ghi `ket_qua/do_chinh_xac.csv`. Lệnh thứ hai cần file đó; nó in các bảng ở mục 1, 2 và lưu kết quả từng ảnh vào `ket_qua/tung_anh_test.csv`.
