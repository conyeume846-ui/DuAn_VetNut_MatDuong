# -*- coding: utf-8 -*-
"""Gói xử lý ảnh của dự án. Số trong tên file = thứ tự chạy khi phân tích một ảnh:

(1) buoc1_cau_hinh         thư viện, tham số CAU_HINH, đọc / ghi ảnh
(2) buoc2_he_thong         điều phối: phan_tich(anh) gọi lần lượt (3) -> (7) rồi chấm điểm
(3) buoc3_tien_xu_ly       cân bằng trắng, xám, lọc song phương, xóa hạt đá, log
(4) buoc4_chat_luong       cảnh báo ảnh tối / chói / mờ
(5) buoc5_khoanh_mat_duong CÔNG ĐOẠN 1: khoanh mặt đường
(6) buoc6_vet_nut          CÔNG ĐOẠN 2: tìm và đo vết nứt
(7) buoc7_phan_loai        loại nứt, mức độ, xếp loại ASTM
(8) buoc8_xuat_ket_qua     vẽ, lưu PNG / CSV / JSON
    buoc8_giao_dien_web    nối với trang web (nhận ảnh, trả kết quả, chấm nếu có đáp án)
(9) buoc9_danh_gia         P / R / F1, đọc bộ ảnh train / validation / test

Dùng:  from xu_ly.buoc9_danh_gia import *     (lấy được mọi hàm xử lý)
"""
