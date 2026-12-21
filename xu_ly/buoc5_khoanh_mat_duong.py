# -*- coding: utf-8 -*-
"""(5) CÔNG ĐOẠN 1 — Khoanh vùng mặt đường, cắt bỏ phần dư thừa (trời, cây, cỏ, nhà...).

Ý tưởng: mặt đường nhựa có màu XÁM (độ bão hòa S thấp), là MỘT VÙNG LIỀN LỚN và nằm ở NỬA DƯỚI ảnh.
  1. Đổi sang HSV, chọn điểm ảnh S thấp, V vừa phải            (CT 1.6 chọn vật theo màu, CT 5.2 HSV)
  2. Phép đóng lấp vết nứt / khe nhỏ, phép mở xóa đốm lẻ        (CT 6.4)
  3. Giữ vùng liên thông lớn nhất có chạm nửa dưới ảnh          (CT 1.11)
  4. Lấp lỗ bên trong vùng                                      (CT 6.5)
  5. Co mép mặt nạ vào một chút                                 (CT 6.3)
Ảnh chụp gần (toàn mặt đường) hoặc ảnh xám (không có màu) thì mặt nạ phủ cả ảnh: kết quả không đổi.
"""
from .buoc3_tien_xu_ly import *


def lap_lo(b):
    """Lấp lỗ bằng loang nền từ bên ngoài (CT 6.5)."""
    loang = cv2.copyMakeBorder(b, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
    cv2.floodFill(loang, None, (0, 0), 255)
    return cv2.bitwise_or(b, cv2.bitwise_not(loang[1:-1, 1:-1]))


def khoanh_mat_duong(anh, ch=CAU_HINH):
    """anh: ảnh màu BGR. Trả về (mặt nạ mặt đường 0 / 255, các ảnh trung gian)."""
    h, w = anh.shape[:2]
    ca_anh = np.full((h, w), 255, np.uint8)
    if not ch.get("khoanh_mat_duong", True):
        return ca_anh, {"mat_duong_ung_vien": ca_anh, "mat_duong_ti_le": 1.0, "mat_duong_ghi_chu": "tắt"}

    # (a) Màu xám: độ bão hòa S thấp, độ sáng V vừa phải                           CT 1.6, CT 5.2
    hsv = cv2.cvtColor(anh, cv2.COLOR_BGR2HSV)
    xam = cv2.inRange(hsv, (0, 0, ch["mat_duong_V_min"]), (180, ch["mat_duong_S_max"], ch["mat_duong_V_max"]))
    # (b) Gần màu mẫu: lấy màu trung vị ở ô giữa - dưới ảnh (chắc chắn là mặt đường),
    #     giữ điểm ảnh có khoảng cách màu Lab (Delta E) tới màu mẫu nhỏ               CT 5.4
    lab = cv2.cvtColor(anh, cv2.COLOR_BGR2LAB).astype(np.float32)
    y0, y1, x0, x1 = int(0.75 * h), int(0.95 * h), int(0.35 * w), int(0.65 * w)
    mau_mau = np.median(lab[y0:y1, x0:x1].reshape(-1, 3), axis=0)
    delta_e = np.sqrt(((lab - mau_mau) ** 2).sum(axis=2))
    gan_mau = np.uint8(delta_e <= ch["mat_duong_dE_max"]) * 255
    ung_vien = cv2.bitwise_and(xam, gan_mau)
    b = cv2.morphologyEx(ung_vien, cv2.MORPH_CLOSE, phan_tu(ch["mat_duong_K_dong"]))   # CT 6.4: đóng
    b = cv2.morphologyEx(b, cv2.MORPH_OPEN, phan_tu(ch["mat_duong_K_mo"]))             # CT 6.4: mở

    # (c) Giữ vùng liên thông phủ ô mẫu nhiều nhất                                   CT 1.11
    n, nhan, tk, _ = cv2.connectedComponentsWithStats(b, connectivity=8)
    dem = np.bincount(nhan[y0:y1, x0:x1].ravel(), minlength=n)
    dem[0] = 0
    tot = int(np.argmax(dem)) if n > 1 and dem.max() > 0 else 0
    dt_tot = int(tk[tot, cv2.CC_STAT_AREA]) if tot else 0
    ti_le = dt_tot / (h * w)
    if tot == 0 or ti_le < ch["mat_duong_ti_le_min"]:
        return ca_anh, {"mat_duong_ung_vien": ung_vien, "mat_duong_ti_le": 1.0,
                        "mat_duong_ghi_chu": "không tìm thấy vùng mặt đường rõ ràng, dùng cả ảnh"}
    if ti_le > ch["mat_duong_ti_le_ca_anh"]:
        return ca_anh, {"mat_duong_ung_vien": ung_vien, "mat_duong_ti_le": 1.0,
                        "mat_duong_ghi_chu": "ảnh chụp gần, toàn mặt đường"}

    md = np.uint8(nhan == tot) * 255
    md = lap_lo(md)                                                                   # CT 6.5
    md = cv2.erode(md, phan_tu(ch["mat_duong_K_co"]))                                 # CT 6.3
    return md, {"mat_duong_ung_vien": ung_vien, "mat_duong_ti_le": float(np.count_nonzero(md) / (h * w)),
                "mat_duong_ghi_chu": "đã khoanh mặt đường"}
