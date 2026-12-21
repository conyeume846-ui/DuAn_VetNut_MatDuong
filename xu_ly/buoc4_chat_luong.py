# -*- coding: utf-8 -*-
"""(4) Kiểm tra chất lượng ảnh (CT 2.3, CT 4.9)."""
from .buoc1_cau_hinh import *

def danh_gia_anh(f):
    """Các chỉ số đánh giá phân bố mức xám của ảnh xám 8 bit (CT 2.3)."""
    h = np.bincount(f.ravel(), minlength=256)
    p = h / f.size
    return {"TB": float(f.mean()), "std": float(f.std()),
            "P1": float(np.percentile(f, 1)), "P99": float(np.percentile(f, 99)),
            "%0": float(100 * p[0]), "%255": float(100 * p[255])}


def khoang_cach(shape):
    """Ma trận D(u, v): khoảng cách từ mỗi điểm tới tâm phổ (đã dời tâm) (Chương 4)."""
    M, N = shape
    v, u = np.meshgrid(np.arange(N) - N // 2, np.arange(M) - M // 2)
    return np.sqrt(u ** 2 + v ** 2)


def ti_le_tan_so_cao(f, r=0.25):
    """Phần trăm năng lượng phổ nằm ngoài bán kính r (theo nửa kích thước ảnh), bỏ tần số 0 (CT 4.9)."""
    F = np.fft.fftshift(np.fft.fft2(f.astype(np.float64)))
    E = np.abs(F) ** 2
    D = khoang_cach(f.shape) / (min(f.shape) / 2)
    E[D == 0] = 0
    return float(100 * E[D > r].sum() / E.sum())


def kiem_tra_chat_luong(xam):
    """Trả về (chỉ số, danh sách cảnh báo)."""
    cs = danh_gia_anh(xam)
    cs["tan_so_cao_%"] = ti_le_tan_so_cao(xam)
    cs["var_laplacian"] = float(cv2.Laplacian(xam, cv2.CV_64F).var())
    canh_bao = []
    if cs["TB"] < 50:
        canh_bao.append("Ảnh quá tối: kết quả có thể thiếu vết nứt mảnh.")
    if cs["TB"] > 200 or cs["%255"] > 5:
        canh_bao.append("Ảnh quá chói / cháy sáng: vùng bão hòa mất chi tiết.")
    if cs["std"] < 12:
        canh_bao.append("Tương phản rất thấp.")
    if cs["var_laplacian"] < 30 or cs["tan_so_cao_%"] < 0.5:
        canh_bao.append("Ảnh có thể bị mờ / rung: vết nứt mảnh khó phát hiện, nên chụp lại.")
    return cs, canh_bao
