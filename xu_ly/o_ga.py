# -*- coding: utf-8 -*-
"""Ổ gà (mặc định tắt) và các hàm hình thái dùng chung: lấp lỗ (CT 6.5), Canny tự động (CT 7.3)."""
from .tien_xu_ly import *

def lap_lo(b):
    """Lấp lỗ bằng loang nền từ bên ngoài (CT 6.5)."""
    loang = cv2.copyMakeBorder(b, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
    cv2.floodFill(loang, None, (0, 0), 255)
    return cv2.bitwise_or(b, cv2.bitwise_not(loang[1:-1, 1:-1]))


def nguong_canny_tu_dong(g, ti_le_bien=0.10, ti_so=0.4):
    """Hai ngưỡng Canny chọn từ chính ảnh (CT 7.3)."""
    gx = cv2.Sobel(g, cv2.CV_64F, 1, 0)
    gy = cv2.Sobel(g, cv2.CV_64F, 0, 1)
    cao = np.percentile(np.abs(gx) + np.abs(gy), 100 * (1 - ti_le_bien))
    return ti_so * cao, cao


def phat_hien_o_ga(g, mm_px, ch=CAU_HINH):
    """g: ảnh xám (chưa lọc). Trả về (danh sách ổ gà, mặt nạ ổ gà, ảnh trung gian)."""
    h, w = g.shape
    s = ch["o_ga_thu_nho"]
    nho = cv2.resize(g, (w // s, h // s), interpolation=cv2.INTER_AREA)               # CT 8.1
    nho = cv2.medianBlur(nho, 3)                                                       # CT 3.5
    nho = cv2.morphologyEx(nho, cv2.MORPH_OPEN, phan_tu(ch["xoa_hat_da_K"]))          # CT 6.11
    K = phan_tu(ch["o_ga_K_ti_le"] * min(h, w) / s)
    bh_nho = cv2.morphologyEx(anh_log(nho), cv2.MORPH_BLACKHAT, K)                    # CT 2.8 + CT 6.6
    bh = cv2.resize(bh_nho, (w, h), interpolation=cv2.INTER_LINEAR)                   # về kích thước cũ
    nen = max(float(np.median(bh)), 1e-3)                                              # mức của mặt đường lành
    T = ch["o_ga_k_nguong"] * nen
    b = np.uint8(bh > T) * 255
    b = lap_lo(b)
    b = cv2.morphologyEx(b, cv2.MORPH_OPEN, phan_tu(9))

    thap, cao = nguong_canny_tu_dong(cv2.GaussianBlur(g, (5, 5), 1.4))
    bien = cv2.Canny(cv2.GaussianBlur(g, (5, 5), 1.4), thap, cao)

    A_min = ch["o_ga_dien_tich_min_m2"] * 1e6 / mm_px ** 2               # m² → điểm ảnh
    vien, _ = cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    ds, mask = [], np.zeros_like(g)
    for c in vien:
        A = cv2.contourArea(c)
        if A < A_min:
            continue
        P = cv2.arcLength(c, True)
        do_tron = 4 * np.pi * A / P ** 2
        do_dac = A / max(cv2.contourArea(cv2.convexHull(c)), 1)
        (_, _), (rw, rh), _ = cv2.minAreaRect(c)
        dai_rong = max(rw, rh) / max(min(rw, rh), 1)
        mi = np.zeros_like(g)
        cv2.drawContours(mi, [c], -1, 255, -1)
        bh_tb = float(bh[mi > 0].mean())
        vanh = cv2.subtract(cv2.dilate(mi, phan_tu(7)), cv2.erode(mi, phan_tu(7)))   # vành quanh miệng
        mat_do_bien = float(np.mean(bien[vanh > 0] > 0))
        if do_dac < ch["o_ga_do_dac_min"] or dai_rong > ch["o_ga_dai_rong_max"] or bh_tb < ch["o_ga_k_vung"] * nen:
            continue
        mask[mi > 0] = 255
        ds.append({"loai": "o_ga", "mask": mi, "contour": c, "dien_tich_px": int(np.count_nonzero(mi)),
                   "chu_vi_px": float(P), "do_tron": float(do_tron), "do_dac": float(do_dac),
                   "dai_rong": float(dai_rong), "toi_hon_nen_pct": 100 * (1 - np.exp(-bh_tb)),
                   "mat_do_bien": mat_do_bien, "duong_kinh_px": float(2 * np.sqrt(A / np.pi))})
    return ds, mask, {"o_ga_black_hat": hien_bh(bh), "o_ga_nhi_phan": b, "bien_canny": bien, "o_ga_nguong": float(T)}


def hien_bh(bh):
    """Ảnh black-hat trên ảnh log (số thực, 0 … ~1) → ảnh 8 bit để hiển thị: 0.5 (tối hơn nền ~40%) ↦ 255."""
    return np.uint8(np.clip(510 * bh, 0, 255))


