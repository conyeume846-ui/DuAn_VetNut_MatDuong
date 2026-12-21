# -*- coding: utf-8 -*-
"""(6) CÔNG ĐOẠN 2 — Tìm vết nứt: black-hat, ngưỡng trễ, đóng, vùng liên thông, xương hóa, Hough (CT 2.8, 6.6, 2.10, 7.2, 6.4, 1.11, 6.7, 7.5)."""
from .buoc5_khoanh_mat_duong import *


def hien_bh(bh):
    """Ảnh black-hat trên ảnh log (số thực, 0 … ~1) → ảnh 8 bit để hiển thị: 0.5 (tối hơn nền ~40%) ↦ 255."""
    return np.uint8(np.clip(510 * bh, 0, 255))


def nguong_tre(anh, cao, thap):
    """Ngưỡng trễ: giữ vùng (≥ thấp) nào có ít nhất một điểm ≥ cao (như bước cuối của Canny, CT 7.2)."""
    yeu = np.uint8(anh >= thap)
    n, nhan = cv2.connectedComponents(yeu, connectivity=8)
    giu = np.zeros(n, bool)
    giu[np.unique(nhan[anh >= cao])] = True
    giu[0] = False
    return np.uint8(giu[nhan]) * 255


def dac_trung_vet_nut(vat):
    """vat: ảnh nhị phân 0/255 của MỘT vết nứt, đã đệm viền 0. Trả về các đặc trưng hình học."""
    b = vat > 0
    xuong = skeletonize(b)                                              # CT 6.7
    x = xuong.astype(np.uint8)
    dai = int(x.sum())
    if dai == 0:
        return None
    lang_gieng = cv2.filter2D(x, -1, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT) - x
    dau_mut = np.argwhere((x == 1) & (lang_gieng == 1))                  # CT 6.7: (hàng, cột) các đầu mút
    so_dau_mut = len(dau_mut)
    diem_re = np.uint8((x == 1) & (lang_gieng >= 3))
    so_re_nhanh = cv2.connectedComponents(diem_re, connectivity=8)[0] - 1     # gộp các điểm rẽ sát nhau
    kc = cv2.distanceTransform(np.uint8(b), cv2.DIST_L2, 5)               # khoảng cách tới biên
    d = kc[xuong]
    rong_tb = max(1.0, 2 * float(d.mean()) - 1)                          # bề rộng ≈ 2 × khoảng cách − 1
    rong_max = max(1.0, 2 * float(np.percentile(d, 90)) - 1)

    # Hướng: Hough xác suất trên xương, góc mỗi đoạn = arctan2(dy, dx) mod 180 (CT 7.5)
    doan = cv2.HoughLinesP(x * 255, 1, np.pi / 180, threshold=10, minLineLength=10, maxLineGap=3)
    if doan is not None:
        doan = doan.reshape(-1, 4).astype(np.float64)
        dx, dy = doan[:, 2] - doan[:, 0], doan[:, 3] - doan[:, 1]
        L = np.hypot(dx, dy)                                             # độ dài đoạn = trọng số
        a = np.rad2deg(np.arctan2(dy, dx)) % 180
    elif so_dau_mut >= 2:                                                # vết quá ngắn: nối hai đầu mút (CT 6.7)
        (r1, c1), (r2, c2) = dau_mut[0], dau_mut[-1]
        L, a = np.array([1.0]), np.array([np.rad2deg(np.arctan2(r2 - r1, c2 - c1)) % 180])
    else:                                                                # vết khép kín: theo khung bao
        h_v, w_v = x.shape
        L, a = np.array([1.0]), np.array([0.0 if w_v >= h_v else 90.0])
    # Histogram góc có trọng số độ dài (như biểu đồ góc của CT 7.5): đỉnh histogram = hướng chính
    if not L.sum() > 0:                                                     # chỉ có đoạn dài 0: coi như nhau
        L, a = np.array([1.0]), (a[:1] if len(a) else np.array([0.0]))
    so_dem, bien_bin = np.histogram(a, bins=36, range=(0, 180), weights=L)
    k = int(np.argmax(so_dem))
    goc = float((bien_bin[k] + bien_bin[k + 1]) / 2)                     # 0° = ngang ảnh, 90° = dọc ảnh
    lech = np.abs(a - goc) % 180
    lech = np.minimum(lech, 180 - lech)                                  # 0° và 180° là cùng một hướng
    dong_huong = float(L[lech <= 30].sum() / L.sum())                    # tỉ lệ độ dài lệch ≤ 30° so với hướng chính
    return {"dai_px": dai, "rong_tb_px": rong_tb, "rong_max_px": rong_max, "so_dau_mut": so_dau_mut,
            "so_re_nhanh": int(so_re_nhanh), "goc": goc, "dong_huong": dong_huong, "xuong": x}


def phat_hien_vet_nut(g, ch=CAU_HINH, vung_loai_tru=None):
    """g: ảnh xám đã xóa hạt đá (tien_xu_ly → 'xoa_hat_da'). Trả về (danh sách vết nứt, mặt nạ, ảnh trung gian)."""
    bh = cv2.morphologyEx(anh_log(g), cv2.MORPH_BLACKHAT, phan_tu(ch["nut_K"]))   # CT 2.8 + CT 6.6
    p90 = max(float(np.percentile(bh, 90)), 1e-3)                        # mức vân của mặt đường lành
    cao = ch["nut_k_cao"] * p90
    b = nguong_tre(bh, cao, ch["nut_k_thap"] * p90)
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, phan_tu(3))                 # CT 6.4
    if vung_loai_tru is not None:
        b[vung_loai_tru > 0] = 0

    n, nhan, tk, _ = cv2.connectedComponentsWithStats(b, connectivity=8)  # CT 1.11
    ds, mask = [], np.zeros_like(g)
    p = 2
    for i in range(1, n):
        if tk[i, cv2.CC_STAT_AREA] < ch["nut_dien_tich_min"]:
            continue
        x, y, w, h = tk[i, :4]
        vat = np.uint8(nhan[y:y + h, x:x + w] == i) * 255
        dt = dac_trung_vet_nut(cv2.copyMakeBorder(vat, p, p, p, p, cv2.BORDER_CONSTANT, value=0))
        if dt is None or dt["dai_px"] < ch["nut_dai_min"] or dt["dai_px"] / dt["rong_tb_px"] < ch["nut_dai_rong_min"]:
            continue
        mi = np.zeros_like(g)
        mi[y:y + h, x:x + w] = vat
        mask[mi > 0] = 255
        xuong = np.zeros_like(g)
        xuong[y:y + h, x:x + w] = dt.pop("xuong")[p:-p, p:-p] * 255
        ds.append({"loai": "vet_nut", "mask": mi, "xuong": xuong,
                   "dien_tich_px": int(tk[i, cv2.CC_STAT_AREA]), **dt})
    return ds, mask, {"nut_black_hat": hien_bh(bh), "nut_nhi_phan": b, "nut_nguong": float(cao)}
