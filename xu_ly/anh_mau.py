# -*- coding: utf-8 -*-
"""Tạo ảnh mặt đường mẫu có đáp án để kiểm thử, và các điều kiện ảnh (tối, chói, nhiễu, mờ, bóng đổ, ám màu)."""
from .cau_hinh import *

def nhieu_muot(h, w, sigma, rng):
    """Nhiễu Gauss làm mờ với độ lệch sigma, chuẩn hóa về độ lệch chuẩn 1."""
    z = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigma)
    return z / (z.std() + 1e-6)


def ve_vet_nut(mask, rng, x, y, goc, so_buoc, day, co_nhanh=True):
    """Vết nứt = đường gấp khúc đi ngẫu nhiên quanh một hướng chính; đôi khi rẽ nhánh."""
    goc0 = goc
    diem = [(x, y)]
    for _ in range(so_buoc):
        goc += rng.normal(0, 0.18) + 0.15 * (goc0 - goc)        # lệch ngẫu nhiên nhưng kéo về hướng chính
        x += 6 * np.cos(goc)
        y += 6 * np.sin(goc)
        diem.append((x, y))
        if co_nhanh and rng.random() < 0.04:
            ve_vet_nut(mask, rng, x, y, goc + rng.choice([-1, 1]) * rng.uniform(0.6, 1.2),
                       max(5, so_buoc // 4), max(1, day - 1), co_nhanh=False)
    cv2.polylines(mask, [np.int32(diem)], False, 255, int(day))


def ve_nut_luoi(mask, rng, x0, y0, w, h, day):
    """Nứt mạng lưới (da cá sấu): nhiều vết nứt ngắn theo đủ mọi hướng, cắt nhau trong một vùng chữ nhật."""
    x0, y0, w, h = int(x0), int(y0), int(w), int(h)
    tam = np.zeros_like(mask)
    for _ in range(max(8, int(w * h / 4000))):
        ve_vet_nut(tam, rng, rng.uniform(x0, x0 + w), rng.uniform(y0, y0 + h), rng.uniform(0, np.pi),
                   int(rng.integers(8, 20)), day, co_nhanh=False)
    vung = mask[y0:y0 + h, x0:x0 + w]                            # chỉ giữ phần nằm trong vùng (cắt vùng, CT 1.2)
    vung[tam[y0:y0 + h, x0:x0 + w] > 0] = 255


def da_giac_o_ga(rng, cx, cy, R):
    """Bờ ổ gà: bán kính thay đổi theo góc r(t) = R(1 + Σ a_k sin(k t + φ_k)), kéo giãn thành elip."""
    t = np.linspace(0, 2 * np.pi, 90, endpoint=False)
    r = R * (1 + sum(rng.uniform(0.04, 0.15) * np.sin(k * t + rng.uniform(0, 2 * np.pi)) for k in (2, 3, 5)))
    keo = rng.uniform(1.0, 1.6)
    quay = rng.uniform(0, np.pi)
    xe, ye = keo * r * np.cos(t), r * np.sin(t)
    x = cx + xe * np.cos(quay) - ye * np.sin(quay)
    y = cy + xe * np.sin(quay) + ye * np.cos(quay)
    return np.int32(np.stack([x, y], 1))


def tao_mat_duong(seed=0, h=600, w=800, co_hu_hong=True):
    """Trả về (ảnh BGR, mặt nạ vết nứt đáp án, mặt nạ ổ gà đáp án). Mặt nạ: 0/255."""
    rng = np.random.default_rng(seed)
    nen = 105 + 9 * nhieu_muot(h, w, 1.0, rng) + 6 * nhieu_muot(h, w, 15, rng)     # vân hạt mịn + vân thô
    ys, xs = rng.integers(0, h, int(h * w * 0.004)), rng.integers(0, w, int(h * w * 0.004))
    for y, x in zip(ys, xs):                                                         # hạt đá sáng
        cv2.circle(nen, (int(x), int(y)), int(rng.integers(1, 3)), float(rng.uniform(135, 170)), -1)
    if rng.random() < 0.35:                                                          # vạch sơn (vật gây nhầm)
        x = int(rng.uniform(0.1, 0.9) * w)
        cv2.rectangle(nen, (x, 0), (x + 30, h), 205, -1)

    mask_nut = np.zeros((h, w), np.uint8)
    mask_og = np.zeros((h, w), np.uint8)
    toi = np.zeros((h, w), np.float32)                     # mức tối đi của từng ổ gà (độ sâu)
    if co_hu_hong:
        for _ in range(int(rng.integers(1, 4))):
            goc = float(rng.choice([np.pi / 2, 0.0, np.pi / 4, 3 * np.pi / 4])) + rng.normal(0, 0.15)
            ve_vet_nut(mask_nut, rng, rng.uniform(60, w - 60), rng.uniform(60, h - 60), goc,
                       int(rng.integers(30, 90)), int(rng.integers(1, 5)))
        if rng.random() < 0.45:
            ww, hh = rng.uniform(180, 320), rng.uniform(150, 260)
            ve_nut_luoi(mask_nut, rng, rng.uniform(20, w - ww - 20), rng.uniform(20, h - hh - 20), ww, hh,
                        int(rng.integers(1, 4)))
        for _ in range(int(rng.integers(0, 3))):
            R = rng.uniform(35, 100)
            dg = da_giac_o_ga(rng, rng.uniform(R + 40, w - R - 40), rng.uniform(R + 40, h - R - 40), R)
            cv2.fillPoly(mask_og, [dg], 255)
            cv2.fillPoly(toi, [dg], float(rng.uniform(0.3, 0.6)))
    mask_nut[mask_og > 0] = 0                              # phần nứt nằm trong ổ gà tính là ổ gà

    vet_dau = np.zeros((h, w), np.float32)
    if rng.random() < 0.3:                                 # vết dầu: tối nhẹ, mép mềm (vật gây nhầm)
        cv2.circle(vet_dau, (int(rng.uniform(100, w - 100)), int(rng.uniform(100, h - 100))),
                   int(rng.uniform(40, 80)), 0.12, -1)
        vet_dau = cv2.GaussianBlur(vet_dau, (0, 0), 12)

    anh = nen * (1 - 0.65 * cv2.GaussianBlur(mask_nut.astype(np.float32) / 255, (0, 0), 0.6))
    m_og = cv2.GaussianBlur(mask_og.astype(np.float32) / 255, (0, 0), 2.5)
    anh = anh * (1 - cv2.GaussianBlur(toi, (0, 0), 2.5)) + m_og * 10 * nhieu_muot(h, w, 1.5, rng)
    anh = anh * (1 - vet_dau)
    anh = np.clip(np.dstack([anh * 0.97, anh, anh * 1.02]), 0, 255).astype(np.uint8)
    return anh, mask_nut, mask_og


DIEU_KIEN = ["binh_thuong", "toi", "choi", "nhieu", "mo", "bong_do", "am_mau"]


def ap_dieu_kien(anh, kieu, seed=0):
    """Giả lập điều kiện chụp khác nhau để kiểm thử độ ổn định."""
    rng = np.random.default_rng(seed + 1000)
    a = anh.astype(np.float32)
    h, w = a.shape[:2]
    if kieu == "toi":
        a = a * 0.45
    elif kieu == "choi":
        a = 255 * (a / 255) ** 0.55 + 25
    elif kieu == "nhieu":
        a = a + rng.normal(0, 14, a.shape)
    elif kieu == "mo":
        a = cv2.GaussianBlur(a, (0, 0), 1.6)
    elif kieu == "bong_do":                                # bóng cây / nhà che một phần mặt đường
        yy, xx = np.mgrid[0:h, 0:w]
        chieu_sang = 0.45 + 0.55 / (1 + np.exp(-(xx - 0.45 * w - 0.3 * yy) / 40))
        a = a * chieu_sang[..., None]
    elif kieu == "am_mau":
        a = a * np.float32([1.25, 1.0, 0.7])               # ám xanh (B tăng, R giảm)
    return np.clip(a, 0, 255).astype(np.uint8)


