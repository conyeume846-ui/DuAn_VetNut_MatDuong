# Hướng dẫn chạy dự án: Phát hiện và đánh giá vết nứt mặt đường nhựa bằng xử lý ảnh

File này dành cho người **chưa từng chạy Python**. Bạn chỉ cần làm theo đúng thứ tự từ trên xuống.

---

## Phần 0. Dự án này làm gì?

Bạn đưa vào **một ảnh chụp mặt đường nhựa**. Chương trình sẽ:

1. **Khoanh vùng mặt đường** (công đoạn 1): bỏ trời, cây, cỏ, nhà, chỉ giữ phần đường nhựa.
2. **Tìm vết nứt** bên trong mặt đường đó (công đoạn 2).
3. **Đo** từng vết nứt (dài bao nhiêu mét, rộng bao nhiêu mm), **phân loại** (nứt dọc, ngang, chéo, mạng lưới), **xếp mức độ** (nhẹ, trung bình, nặng).
4. **Chấm điểm đoạn đường** từ 0 đến 100 và xếp loại theo 7 mức của tiêu chuẩn ASTM D6433 (Tốt, Khá, Trung bình, Kém, Rất kém, Nghiêm trọng, Hỏng).

Kết quả là một **ảnh có tô màu** vết nứt (vàng: nhẹ, cam: trung bình, đỏ: nặng), kèm file số liệu mở được bằng Excel.

Dự án **không dùng AI**. Mọi bước đều là kỹ thuật xử lý ảnh trong giáo trình Chương 1–8: lọc ảnh, phép hình thái, phân ngưỡng, vùng liên thông, xương hóa, Hough…

```
Ảnh ──► CÔNG ĐOẠN 1: khoanh mặt đường ──► CÔNG ĐOẠN 2: tìm vết nứt ──► đo, phân loại, chấm điểm ──► ảnh kết quả + bảng số liệu
        (bỏ trời, cây, cỏ, nhà)              (chỉ trong mặt đường)
```

---

## Phần 1. Bạn nhận được những gì?

| Thứ | Là gì | Bắt buộc? |
| --- | --- | --- |
| `DuAn_VetNut_MatDuong.zip` | Toàn bộ code của dự án | **Có** |
| `ANH_DO_CHINH_XAC.zip` (74 MB) | Ảnh có đáp án để đo độ chính xác | Chỉ cần nếu muốn chạy Phần 6 |

Ảnh để chạy thử thì dùng ảnh nào cũng được: ảnh tự chụp mặt đường, ảnh tải trên mạng…

---

## Phần 2. Cài đặt (chỉ làm 1 lần, khoảng 10 phút)

### 2.1. Giải nén dự án

1. Bấm chuột phải vào `DuAn_VetNut_MatDuong.zip` → **Giải nén tất cả** (Extract All) → **Giải nén**.
2. Bạn sẽ có thư mục `DuAn_VetNut_MatDuong`. Nên để ở chỗ dễ tìm, ví dụ `D:\DuAn_VetNut_MatDuong`.

Bên trong thư mục phải có các file `main.py`, `danh_gia_bo_anh.py`, `requirements.txt`, `README.md` và thư mục `xu_ly`. Nếu chỉ thấy thêm một thư mục `DuAn_VetNut_MatDuong` lồng bên trong thì hãy mở thư mục đó ra.

### 2.2. Cài Python

1. Vào trang https://www.python.org/downloads/ và bấm nút vàng **Download Python 3.12** (bản 3.9 trở lên đều được).
2. Mở file vừa tải về.
3. ⚠️ **QUAN TRỌNG:** ở màn hình đầu tiên, **tick vào ô "Add python.exe to PATH"** ở dưới cùng. Bỏ qua ô này thì máy sẽ không tìm thấy Python.
4. Bấm **Install Now** và chờ xong, rồi bấm **Close**.

### 2.3. Mở PowerShell trong thư mục dự án

PowerShell là cửa sổ để gõ lệnh. Bạn **phải mở nó đúng trong thư mục dự án**:

1. Mở **File Explorer** (biểu tượng thư mục màu vàng) và vào thư mục `DuAn_VetNut_MatDuong`.
2. Bấm vào **thanh địa chỉ** ở trên cùng (chỗ hiện đường dẫn) để nó chuyển thành chữ có thể sửa.
3. Xóa hết, gõ `powershell` rồi bấm **Enter**.
4. Cửa sổ PowerShell hiện ra. Dòng cuối có dạng:
   ```
   PS D:\DuAn_VetNut_MatDuong>
   ```
   Thấy tên thư mục dự án ở cuối là bạn đã mở đúng chỗ.

**Cách gõ lệnh:** copy lệnh trong khung của file này, bấm **chuột phải** trong PowerShell (hoặc Ctrl + V) để dán, rồi bấm **Enter**.

### 2.4. Kiểm tra Python

```powershell
python --version
```

- Thấy `Python 3.12.x` là được.
- Thấy `Python was not found`: đóng PowerShell, mở lại theo mục 2.3. Nếu vẫn lỗi thì cài lại Python và **nhớ tick ô Add to PATH**.

### 2.5. Cài thư viện

```powershell
pip install -r requirements.txt
```

Máy sẽ tải OpenCV, NumPy, scikit-image… Mất khoảng 2–5 phút và **cần có mạng**. Chờ đến khi hiện `Successfully installed ...` và dòng `PS ...>` xuất hiện lại.

✅ Xong phần cài đặt. Từ lần sau chỉ cần làm mục 2.3 (mở PowerShell) rồi chạy lệnh.

### ⭐ Cách nhanh nhất: dùng trang web (không cần gõ lệnh)

1. Trong thư mục dự án, **nhấp đúp `CHAY_WEB.bat`**. Lần đầu nó tự cài thư viện (2–5 phút).
2. Trình duyệt tự mở trang `http://localhost:8000`.
3. Thẻ **Phân tích ảnh**: kéo ảnh vào ô tải ảnh (kéo được nhiều ảnh một lúc) hoặc bấm **Dùng ảnh mẫu**. Kết quả hiện ngay: điểm, số vết nứt, ảnh tô màu, bảng chi tiết.
4. Chỉnh **Tỉ lệ mm**, **Độ nhạy**, bật/tắt **Khoanh mặt đường** rồi bấm **Phân tích lại**.
5. Thẻ **Chấm bộ ảnh có nhãn**: bấm **Chọn thư mục bộ ảnh**, chọn ví dụ `ẢNH\05_CrackForest_BacKinh`, chọn tập (`3_TEST`), số ảnh tối đa, bấm **Bắt đầu chấm**. Ra P / R / F1 từng ảnh; bấm một dòng để xem ảnh so sánh (xanh lá = đúng, đỏ = thừa, xanh dương = sót).
6. Thẻ **Các bước xử lý**: bấm số (1) … (9) để xem ảnh của bước đó, công thức trong giáo trình, file và dòng code.
7. Thẻ **Lịch sử**: mọi lần phân tích / chấm đều tự lưu trong trình duyệt. Bấm **Xem** để mở lại; **Xuất file lịch sử** để mang sang máy khác (bên kia bấm **Nhập file lịch sử**).
8. Dùng xong thì đóng cửa sổ đen.

Trang web chạy ngay trên máy bạn, ảnh **không gửi lên mạng**. Các phần dưới đây là cách chạy bằng lệnh, dành cho người muốn chạy cả thư mục hoặc đo độ chính xác.

---

## Phần 3. Chạy thử với một ảnh

### 3.1. Lấy đường dẫn ảnh

1. Trong File Explorer, tìm ảnh mặt đường muốn thử.
2. **Giữ phím Shift** và **bấm chuột phải** vào ảnh → chọn **Copy as path** (Sao chép dưới dạng đường dẫn).
   Bạn sẽ có một đoạn dạng `"D:\Anh\duong_nut.jpg"`, có sẵn dấu ngoặc kép.

### 3.2. Chạy

Gõ `python main.py ` (có một dấu cách ở cuối), dán đường dẫn vừa copy, thêm ` --hien`, rồi bấm Enter. Ví dụ:

```powershell
python main.py "D:\Anh\duong_nut.jpg" --hien
```

### 3.3. Xem kết quả

1. **Cửa sổ 12 ảnh** hiện ra, đó là các bước xử lý (xem Phần 5 để hiểu từng ảnh). Xem xong thì **đóng cửa sổ này**, chương trình mới chạy tiếp.
2. **Màn hình PowerShell** in ra một dòng như sau:
   ```
   duong_nut: 14 vết nứt, dài 5.674 m, điểm 40.6/100 (Rất kém), mặt đường 36.0% ảnh
      cảnh báo: Đã khoanh mặt đường: 36% ảnh; phần còn lại bị bỏ qua.
   ```
   Nghĩa là: tìm được 14 vết nứt, tổng dài 5,7 m, đoạn đường được 40,6 điểm (xếp loại Rất kém), và mặt đường chiếm 36% bức ảnh.
3. **Thư mục `ket_qua`** (nằm trong thư mục dự án) có 3 file mới:

| File | Mở bằng | Có gì |
| --- | --- | --- |
| `duong_nut_ket_qua.png` | Trình xem ảnh | Ảnh tô màu vết nứt, khung và nhãn từng vết, viền **xanh lơ** là mặt đường đã khoanh, phần ngoài mặt đường bị làm tối |
| `duong_nut.csv` | Excel | Bảng từng vết nứt: loại, mức độ, vị trí, dài, rộng |
| `duong_nut.json` | Notepad | Toàn bộ số liệu (dùng để làm web hoặc ghép vào chương trình khác) |

**Đọc nhãn trên ảnh kết quả:** `#3 Nut doc TB` nghĩa là vết nứt số 3, loại nứt dọc, mức độ trung bình. `NHE` là nhẹ, `TB` là trung bình, `NANG` là nặng.

---

## Phần 4. Các cách chạy khác

### 4.1. Chạy cả một thư mục ảnh

Thay đường dẫn ảnh bằng đường dẫn **thư mục** (cách lấy: Shift + chuột phải vào thư mục → Copy as path):

```powershell
python main.py "D:\Anh\Doan_duong_truong"
```

Chương trình xử lý lần lượt từng ảnh (kể cả ảnh trong thư mục con). Ảnh nào hỏng thì nó báo `[BỎ QUA]` và chạy tiếp ảnh khác. Cuối cùng có thêm file `ket_qua\tong_hop.csv`, là bảng điểm của mọi ảnh, mở bằng Excel.

### 4.2. Các tùy chọn thêm

Thêm vào cuối lệnh, cách nhau bằng dấu cách:

| Tùy chọn | Ý nghĩa | Ví dụ |
| --- | --- | --- |
| `--hien` | Hiện 12 ảnh của các bước (chỉ khi chạy 1 ảnh) | `python main.py "a.jpg" --hien` |
| `--mm 1.5` | Tỉ lệ: 1 điểm ảnh = 1,5 mm ngoài thực tế (mặc định 2 mm) | `python main.py "a.jpg" --mm 1.5` |
| `--khong-khoanh` | Tắt công đoạn 1, tìm vết nứt trên cả ảnh | `python main.py "a.jpg" --khong-khoanh` |
| `--ra thu_muc` | Lưu kết quả vào thư mục khác | `python main.py "a.jpg" --ra ket_qua_lan2` |

**Thử nghiệm nên làm:** chạy cùng một ảnh chụp xa (có cây, cỏ) hai lần, một lần thường và một lần thêm `--khong-khoanh`. Lần thứ hai máy sẽ tô nhầm cây, cỏ, hàng rào thành vết nứt. Đó là lý do dự án cần 2 công đoạn.

### 4.3. Tỉ lệ mm là gì, đặt bao nhiêu?

Máy đo bằng **điểm ảnh** (pixel), muốn đổi ra mm thì phải biết 1 điểm ảnh ứng với bao nhiêu mm ngoài thực tế. Cách đo:

1. Đặt một **tờ giấy A4** (rộng 210 mm) lên mặt đường rồi chụp.
2. Mở ảnh, xem tờ A4 rộng bao nhiêu điểm ảnh, ví dụ 140 điểm ảnh.
3. Tỉ lệ = 210 ÷ 140 = 1,5, nên chạy với `--mm 1.5`.

Không đo thì chương trình tạm dùng 2 mm. Khi đó số dài và rộng chỉ để tham khảo.

---

## Phần 5. Hiểu 12 ảnh trung gian (khi chạy với `--hien`)

| Ảnh | Tên | Nó làm gì | Giáo trình |
| --- | --- | --- | --- |
| 1 | Ảnh đầu vào | Ảnh gốc (đã thu nhỏ còn rộng 800 điểm ảnh nếu quá to) | CT 8.1 |
| 2 | Cân bằng trắng → xám | Bỏ ám màu (đèn vàng, trời chiều), rồi chuyển sang ảnh xám | CT 5.7 |
| 3 | Lọc bilateral | Khử nhiễu nhưng giữ cạnh sắc của vết nứt | CT 3.6 |
| 4 | Mở xám: xóa hạt đá | Xóa các hạt đá sáng li ti trên mặt nhựa | CT 6.11 |
| 5 | Biến đổi log | Làm đều chỗ sáng chỗ tối (bóng cây, bóng nhà) | CT 2.8 |
| 6 | CĐ1: chọn màu xám | Điểm ảnh có màu xám giống mặt đường (HSV, khoảng cách màu Lab) | CT 1.6, 5.2, 5.4 |
| 7 | CĐ1: mặt nạ mặt đường | Vùng mặt đường cuối cùng (màu trắng); ngoài vùng này không tìm vết nứt | CT 6.4, 1.11, 6.5, 6.3 |
| 8 | Black-hat nhỏ | Làm nổi các đường **tối và mảnh** (vết nứt) trên nền sáng hơn | CT 6.6 |
| 9 | Ngưỡng trễ | Biến ảnh 8 thành trắng / đen; nối các đoạn nứt mờ với đoạn đậm | CT 2.10, 7.2 |
| 10 | Mặt nạ vết nứt | Chỉ giữ vật **dài và mảnh**, bỏ đốm tròn, vết dầu | CT 1.11, 6.7 |
| 11 | Vùng ảnh hưởng | Vùng quanh vết nứt bị ảnh hưởng (nới rộng 10 cm) | CT 6.3 |
| 12 | Kết quả | Ảnh cuối cùng có tô màu và nhãn | |

---

## Phần 6. Đo độ chính xác (cho người muốn kiểm chứng)

Phần này dùng **ảnh có đáp án vẽ tay** để xem máy đúng bao nhiêu.

### 6.1. Chuẩn bị ảnh

1. Giải nén `ANH_DO_CHINH_XAC.zip`. Bạn có thư mục `ANH`, bên trong là 6 bộ ảnh.
2. Mỗi bộ có 3 thư mục con:

| Thư mục | Dùng để |
| --- | --- |
| `1_TRAIN` | Thử nhiều giá trị ngưỡng và xem máy sai ở đâu (chỉnh tham số bằng tay, **không phải AI**) |
| `2_VALIDATION` | Chọn ra ngưỡng tốt nhất, trên những ảnh chưa dùng để chỉnh |
| `3_TEST` | Chấm điểm **một lần duy nhất** với ngưỡng đã chọn; đây là con số đưa vào báo cáo |

   Bên trong mỗi tập có `image` (ảnh) và `mask` (đáp án vẽ tay cùng tên, **màu trắng là vết nứt**). Riêng bộ Việt Nam dùng `hong` (đường hỏng) và `lanh` (đường lành).

### 6.2. Chạy

```powershell
python danh_gia_bo_anh.py "D:\ANH"
```

(thay `D:\ANH` bằng chỗ bạn giải nén, lấy bằng Copy as path). Lệnh này đo **toàn bộ** ảnh test nên có thể mất hơn 30 phút. Muốn thử nhanh thì thêm `--so-anh 15 15 40` vào cuối lệnh (số liệu sẽ khác bảng trong báo cáo).

### 6.3. Đọc kết quả

Cuối cùng màn hình hiện bảng như sau, đồng thời lưu vào `ket_qua\do_chinh_xac.csv`:

```
Bộ ảnh                             ngưỡng  test      P      R     F1    Acc
05_CrackForest_BacKinh            2.0/1.3    18    85%    86%    84%      —
06_UNETI_VietNam                  3.0/1.9   140      —      —      —    89%
```

| Chỉ số | Nghĩa dễ hiểu |
| --- | --- |
| **P** (Precision) | Trong những chỗ máy khoanh là vết nứt, bao nhiêu % đúng là vết nứt |
| **R** (Recall) | Trong những vết nứt thật, máy tìm được bao nhiêu % |
| **F1** | Điểm chung của P và R; thấp nếu một trong hai thấp |
| **Acc** (Accuracy) | Với bộ hỏng / lành: máy nói đường hỏng hay lành đúng bao nhiêu % |
| **ngưỡng** | Cặp ngưỡng đã chọn trên tập validation |

Ví dụ: P 85% nghĩa là 100 điểm máy khoanh thì 85 điểm đúng là vết nứt; R 86% nghĩa là 100 điểm nứt thật thì máy tìm được 86 điểm.

---

## Phần 7. Chạy trên Google Colab (không cần cài gì)

Dùng khi không cài được Python hoặc máy yếu.

1. Vào https://colab.research.google.com và đăng nhập Google.
2. Chọn **Tệp (File) → Tải sổ tay lên (Upload notebook)**, rồi chọn `DuAnHuHongMatDuong_Colab.ipynb` trong thư mục dự án.
3. Chạy 9 ô **(1) … (9)**: mỗi ô là đúng một file `buoc1` … `buoc9` trong `xu_ly/`. Bấm **Thời gian chạy → Chạy tất cả**, hoặc chạy từng ô bằng **Shift + Enter**. Bấm **☰ Mục lục** bên trái để nhảy tới bước muốn xem.
4. Sau đó dùng tiếp:
   - **Ô A**: chạy thử một ảnh (ảnh mẫu hoặc ảnh của bạn), hiện 12 ảnh trung gian.
   - **Ô B**: bấm **Chọn tệp**, chọn một file ZIP trong `ẢNH\ZIP_CHO_COLAB` (ví dụ `05_CrackForest_BacKinh_3_TEST.zip`), ra P / R / F1 từng ảnh.
   - **Ô C**: chọn độ nhạy theo train / validation / test cho cả 6 bộ. Cần file `ANH_DO_CHINH_XAC.zip` nằm trong Google Drive.

⚠️ Mỗi lần mở lại Colab hoặc bị ngắt kết nối thì phải **chạy lại từ ô (1)**.

---

## Phần 8. Gặp lỗi thì làm gì?

| Thấy gì | Nguyên nhân | Cách sửa |
| --- | --- | --- |
| `Python was not found` | Chưa cài Python, hoặc quên tick "Add to PATH" | Mở lại PowerShell; nếu vẫn lỗi thì cài lại Python và tick ô đó |
| `'pip' is not recognized` | Như trên | Dùng `python -m pip install -r requirements.txt` |
| `No module named 'cv2'` (hoặc `skimage`, `scipy`) | Chưa cài thư viện | Chạy `pip install -r requirements.txt` |
| `No module named 'xu_ly'` | PowerShell mở sai thư mục | Làm lại mục 2.3, mở đúng thư mục có file `main.py` |
| `can't open file 'main.py'` | Như trên | Như trên |
| `[BỎ QUA] ... Không đọc được ảnh` | Đường dẫn sai hoặc file không phải ảnh | Copy lại đường dẫn bằng Shift + chuột phải → Copy as path |
| `Ảnh quá nhỏ` | Ảnh nhỏ hơn 100 × 100 điểm ảnh | Dùng ảnh lớn hơn |
| Chương trình đứng yên | Đang mở cửa sổ 12 ảnh (khi dùng `--hien`) | Đóng cửa sổ ảnh |
| `Không phát hiện hư hỏng nào` | Đường lành thật, hoặc vết nứt quá mờ hoặc nhỏ | Thử ảnh chụp gần hơn, rõ hơn |
| `Không thấy bộ ảnh nào có đủ 1_TRAIN…` | Đường dẫn ở Phần 6 trỏ sai | Phải trỏ vào thư mục **chứa** 6 bộ ảnh (thư mục `ANH`) |

---

## Phần 9. Mẹo chụp ảnh để máy đo tốt

- Chụp **ban ngày**, trời sáng đều; tránh nắng gắt làm bóng đổ đậm.
- Cầm máy **chĩa thẳng xuống mặt đường**, cao khoảng **1–1,5 m**.
- Đặt **tờ A4 hoặc thước** trong khung hình để biết tỉ lệ mm (xem mục 4.3).
- Chụp xa, nhìn xiên dọc đường cũng chạy được (công đoạn 1 sẽ khoanh mặt đường), nhưng đo kém chính xác hơn.
- Ảnh buổi tối vẫn chạy được, nhưng nhiễu nhiều nên dễ sai.

---

## Phần 10. Cấu trúc thư mục dự án

```
DuAn_VetNut_MatDuong/
├── HUONG_DAN_CHAY_DU_AN.md      ← file bạn đang đọc
├── README.md                    ← giới thiệu ngắn
├── requirements.txt             ← danh sách thư viện (dùng ở mục 2.5)
├── main.py                      ← phân tích 1 ảnh / 1 thư mục (Phần 3, 4)
├── danh_gia_bo_anh.py           ← đo độ chính xác (Phần 6)
├── phan_tich_anh_sai.py         ← đo toàn bộ tập test, tìm lý do máy sai
├── bao_cao/                     ← báo cáo phân tích ảnh sai
├── DuAnHuHongMatDuong_Colab.ipynb ← bản chạy trên Google Colab (Phần 7)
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
├── du_lieu/                     ← hướng dẫn về bộ ảnh
└── ket_qua/                     ← kết quả sinh ra mỗi lần chạy
```

**Muốn chỉnh tham số?** Mở `xu_ly\buoc1_cau_hinh.py` bằng Notepad, tìm `CAU_HINH`, sửa con số rồi lưu lại. Mỗi dòng đều có chú thích tiếng Việt. Ví dụ, để máy bắt được cả vết nứt mờ thì giảm `"nut_k_cao": 3.0` xuống `2.5`.

---

## Tóm tắt nhanh (cho người đã cài xong)

```powershell
python main.py "đường_dẫn_ảnh.jpg" --hien          # 1 ảnh, xem các bước
python main.py "đường_dẫn_thư_mục"                 # cả thư mục, ra tong_hop.csv
python main.py "ảnh.jpg" --khong-khoanh            # so sánh khi tắt công đoạn 1
python danh_gia_bo_anh.py "thư_mục_ANH"            # đo độ chính xác
```

Kết quả luôn nằm trong thư mục `ket_qua`.
