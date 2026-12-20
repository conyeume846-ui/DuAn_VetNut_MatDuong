# -*- coding: utf-8 -*-
"""Thư viện, hàm dùng chung (đọc / ghi / hiển thị ảnh) và bảng tham số CAU_HINH (CT 1.1, CT 1.10)."""


import os
import json
import csv
import time
import zipfile
import cv2
import numpy as np
import matplotlib.pyplot as plt
from skimage.morphology import skeletonize          # xương hóa (Chương 6); Colab đã cài sẵn scikit-image

try:
    from google.colab import files                  # chỉ có trên Colab: tải file lên / xuống
    TREN_COLAB = True
except ImportError:
    TREN_COLAB = False


def hien(*ds, cot=None):
    """Hiển thị các cặp (tiêu đề, ảnh); ảnh màu theo thứ tự R, G, B (như các chương trình trong giáo trình)."""
    n = len(ds)
    cot = cot or n
    hang = (n + cot - 1) // cot
    plt.figure(figsize=(4.8 * cot, 3.9 * hang))
    for i, (ten, a) in enumerate(ds):
        plt.subplot(hang, cot, i + 1)
        if a.ndim == 2:
            plt.imshow(a, cmap="gray", vmin=0, vmax=255)
        else:
            plt.imshow(a)
        plt.title(ten)
        plt.axis("off")
    plt.tight_layout()
    plt.show()


def rgb(anh_bgr):
    """OpenCV lưu ảnh màu theo B, G, R; matplotlib cần R, G, B."""
    return cv2.cvtColor(anh_bgr, cv2.COLOR_BGR2RGB)


def doc_anh(duong_dan):
    """Đọc ảnh màu (CT 1.1). Trả về None nếu file hỏng / không phải ảnh."""
    # Đọc byte rồi giải mã: đọc được cả đường dẫn có dấu tiếng Việt trên Windows (cv2.imread thì không)
    try:
        return cv2.imdecode(np.fromfile(duong_dan, np.uint8), cv2.IMREAD_COLOR)
    except (OSError, ValueError):
        return None


def ghi_anh(duong_dan, anh):
    """Ghi ảnh (CT 1.10)."""
    ok, du_lieu = cv2.imencode(os.path.splitext(duong_dan)[1] or ".png", anh)
    if not ok:
        raise IOError(f"Không ghi được ảnh: {duong_dan}")
    du_lieu.tofile(duong_dan)


def phan_tu(k):
    """Phần tử cấu trúc hình elip k × k (k lẻ)."""
    k = int(k) | 1
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))


CAU_HINH = {
    # Chung
    "rong_toi_da": 800,            # ảnh rộng hơn thì thu nhỏ (CT 8.1, INTER_AREA) cho nhanh và ổn định tham số
    "mm_moi_px": 2.0,              # tỉ lệ của ẢNH GỐC: 1 điểm ảnh = 2 mm trên mặt đường
    # Tiền xử lý
    "xoa_hat_da_K": 5,             # phép mở xám 5 × 5 xóa hạt đá sáng nhỏ hơn 5 px, giữ nguyên chi tiết tối
    # Vết nứt
    "nut_K": 15,                   # phần tử cấu trúc black-hat, phải lớn hơn bề rộng vết nứt lớn nhất (điểm ảnh)
    "nut_k_cao": 3.0,              # ngưỡng cao = 3.0 × phân vị 90% của ảnh black-hat (chọn bằng thử nghiệm trên ảnh thật)
    "nut_k_thap": 1.9,             # ngưỡng thấp = 1.9 × phân vị 90% (ngưỡng trễ: nối các đoạn nứt mờ)
    "nut_dien_tich_min": 40,       # điểm ảnh
    "nut_dai_min": 30,             # điểm ảnh, theo độ dài xương
    "nut_dai_rong_min": 5.0,       # dài / rộng tối thiểu để là vết nứt (vật thon dài)
    "nut_re_nhanh_luoi": 3,        # từ 3 điểm rẽ nhánh ...
    "nut_dong_huong_luoi": 0.5,    # ... và độ đồng hướng < 0.5 thì là nứt mạng lưới (da cá sấu)
    # Ổ gà (dự án tập trung VẾT NỨT trên đường nhựa nên mặc định TẮT; đổi True nếu muốn tìm cả ổ gà)
    "tim_o_ga": False,
    "o_ga_thu_nho": 4,             # tìm ổ gà trên ảnh thu nhỏ 4 lần (ổ gà lớn nên không mất chi tiết, nhanh hơn nhiều)
    "o_ga_K_ti_le": 0.3,           # phần tử black-hat = 30% cạnh ngắn của ảnh
    "o_ga_k_nguong": 4.0,          # điểm ảnh ứng viên: black-hat > 4.0 × trung vị của ảnh black-hat
    "o_ga_k_vung": 5.0,            # cả vùng: black-hat trung bình > 5.0 × trung vị (loại vết dầu, vùng hơi tối)
    "o_ga_dien_tich_min_m2": 0.01, # 0.01 m² = 10 × 10 cm
    "o_ga_do_dac_min": 0.6,
    "o_ga_dai_rong_max": 4.0,
    # Mức độ (Nhẹ / Trung bình / Nặng) — theo mốc bề rộng vết nứt của ASTM D6433 (đường nhựa)
    "nut_rong_mm": (10, 76),                # rộng < 10 mm: nhẹ; 10–76 mm: trung bình; > 76 mm: nặng
    "luoi_dien_tich_nang_m2": 0.5,          # nứt mạng lưới rộng hơn 0.5 m²: nặng
    "o_ga_duong_kinh_mm": (200, 450),       # đường kính tương đương ≤ 200: nhẹ; ≤ 450: trung bình; lớn hơn: nặng
    "o_ga_toi_sau_pct": 45,                 # tối hơn mặt đường xung quanh ≥ 45% (sâu, đọng nước): tăng một mức
    "vung_dem_mm": 100,                     # vùng ảnh hưởng = vùng hư hỏng nới rộng thêm 10 cm
}
MUC_DO = ["Nhẹ", "Trung bình", "Nặng"]
MUC_DO_KHONG_DAU = ["NHE", "TB", "NANG"]
MAU_MUC = [(0, 215, 255), (0, 128, 255), (0, 0, 230)]       # B, G, R: vàng, cam, đỏ

# Công đoạn 1 — khoanh vùng mặt đường (xu_ly/khoanh_mat_duong.py)
CAU_HINH.update({
    "khoanh_mat_duong": True,        # False: dùng cả ảnh như trước
    "mat_duong_dE_max": 22,          # khoảng cách màu Lab tối đa tới màu mẫu của mặt đường (CT 5.4)
    "mat_duong_S_max": 60,          # độ bão hòa tối đa của mặt đường nhựa (xám, ít màu); trời xanh, cây, cỏ có S cao
    "mat_duong_V_min": 25,           # bỏ vùng quá tối (bóng đen, gầm xe)
    "mat_duong_V_max": 235,          # bỏ vùng quá sáng (trời trắng, chói)
    "mat_duong_K_dong": 15,          # phép đóng: lấp vết nứt, khe nhỏ bên trong mặt đường (CT 6.4)
    "mat_duong_K_mo": 9,             # phép mở: xóa đốm xám lẻ trên cây, tường (CT 6.4)
    "mat_duong_K_co": 7,             # phép co mép mặt nạ: mép cỏ không bị tính là vết nứt (CT 6.3)
    "mat_duong_ti_le_min": 0.15,     # vùng mặt đường tìm được < 15% ảnh: không tin, dùng cả ảnh
    "mat_duong_ti_le_ca_anh": 0.85,  # > 85% ảnh: ảnh chụp gần, toàn mặt đường, dùng cả ảnh
})
