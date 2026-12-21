# -*- coding: utf-8 -*-
"""(3) Tiền xử lý: cân bằng trắng, bilateral, mở xám, log (CT 5.7, CT 3.6, CT 6.11, CT 2.8)."""
from .buoc4_chat_luong import *

def can_bang_trang(anh):
    """Cân bằng trắng “thế giới xám”: đưa trung bình ba kênh về bằng nhau (CT 5.7)."""
    a = anh.astype(np.float64)
    tb = a.reshape(-1, 3).mean(axis=0)
    return np.clip(a * (tb.mean() / (tb + 1e-6)), 0, 255).astype(np.uint8)


def anh_log(g):
    """Biến đổi logarit (CT 2.8), giữ số thực: log(1 + f)."""
    return np.log1p(g.astype(np.float32))


def tien_xu_ly(anh, ch=CAU_HINH):
    """Trả về từ điển ảnh của từng bước. 'xoa_hat_da' là đầu vào của công đoạn 2 (tìm vết nứt)."""
    b = {}
    b["can_bang_trang"] = can_bang_trang(anh)
    b["xam"] = cv2.cvtColor(b["can_bang_trang"], cv2.COLOR_BGR2GRAY)
    b["loc_nhieu"] = cv2.bilateralFilter(b["xam"], d=7, sigmaColor=30, sigmaSpace=7)             # CT 3.6
    b["xoa_hat_da"] = cv2.morphologyEx(b["loc_nhieu"], cv2.MORPH_OPEN, phan_tu(ch["xoa_hat_da_K"]))  # CT 6.11
    L = anh_log(b["xoa_hat_da"])                                                                 # CT 2.8
    b["log"] = np.uint8(255 * L / np.log(256))                    # chỉ để hiển thị: c = 255 / log(1 + 255)
    return b
