# -*- coding: utf-8 -*-
"""Ghép toàn hệ thống: công đoạn 1 (khoanh mặt đường) + công đoạn 2 (tìm vết nứt), định vị, đo, chấm điểm."""
from .phan_loai import *

def vung_tren_anh(cx, cy, w, h):
    doc = ["trên", "giữa", "dưới"][min(2, int(3 * cy / h))]
    ngang = ["trái", "giữa", "phải"][min(2, int(3 * cx / w))]
    return f"{doc} - {ngang}"


def phan_tich(anh, ch=CAU_HINH):
    """Toàn bộ hệ thống: ảnh BGR → kết quả phát hiện, phân loại, định vị, đo diện tích."""
    t0 = time.time()
    if anh is None:
        raise ValueError("Không đọc được ảnh (file hỏng hoặc không phải ảnh).")
    if anh.ndim == 2:
        anh = cv2.cvtColor(anh, cv2.COLOR_GRAY2BGR)
    elif anh.shape[2] == 4:
        anh = anh[:, :, :3].copy()                                       # bỏ kênh alpha (cắt mảng, CT 1.2)
    h0, w0 = anh.shape[:2]
    if min(h0, w0) < 100:
        raise ValueError(f"Ảnh quá nhỏ ({w0} × {h0}); cần tối thiểu 100 × 100 điểm ảnh.")
    if w0 > ch["rong_toi_da"]:                                           # CT 8.1: thu nhỏ bằng INTER_AREA
        anh = cv2.resize(anh, (ch["rong_toi_da"], round(h0 * ch["rong_toi_da"] / w0)), interpolation=cv2.INTER_AREA)
    h, w = anh.shape[:2]
    mm_px = ch["mm_moi_px"] * w0 / w                                     # tỉ lệ sau khi thu nhỏ
    m2_px = (mm_px / 1000) ** 2

    tx = tien_xu_ly(anh, ch)
    chat_luong, canh_bao = kiem_tra_chat_luong(tx["xam"])
    if ch.get("tim_o_ga", False):
        o_ga, mask_og, tg1 = phat_hien_o_ga(tx["xam"], mm_px, ch)
    else:                                                                # chỉ tìm vết nứt
        o_ga, mask_og = [], np.zeros((h, w), np.uint8)
        tg1 = {"o_ga_black_hat": mask_og, "o_ga_nhi_phan": mask_og, "bien_canny": mask_og, "o_ga_nguong": 0.0}
    # CÔNG ĐOẠN 1: khoanh mặt đường; ngoài mặt đường (trời, cây, cỏ...) không tìm vết nứt
    mat_duong, tg0 = khoanh_mat_duong(anh, ch)
    if tg0["mat_duong_ghi_chu"] == "đã khoanh mặt đường":
        canh_bao.append(f"Đã khoanh mặt đường: {100 * tg0['mat_duong_ti_le']:.0f}% ảnh; phần còn lại bị bỏ qua.")
    loai_tru = cv2.dilate(mask_og, phan_tu(15)) | cv2.bitwise_not(mat_duong)
    # CÔNG ĐOẠN 2: tìm vết nứt bên trong mặt đường
    nut, mask_nut, tg2 = phat_hien_vet_nut(tx["xoa_hat_da"], ch, loai_tru)

    K_dem = phan_tu(2 * ch["vung_dem_mm"] / mm_px + 1)
    anh_huong = np.zeros((h, w), np.uint8)
    ds = []
    for v in nut:
        v["phan_loai"] = phan_loai_vet_nut(v, ch)
        vung = v["mask"]
        if v["phan_loai"].startswith("Nứt mạng lưới"):                   # vùng = bao lồi của cả mạng
            vung = np.zeros_like(vung)
            diem = np.argwhere(v["mask"] > 0)[:, ::-1].astype(np.int32)     # (hàng, cột) → (x, y)
            cv2.fillPoly(vung, [cv2.convexHull(diem)], 255)                  # bao lồi (CT 6.9)
        v["mask_anh_huong"] = cv2.dilate(vung, K_dem)
        v["dai_m"] = v["dai_px"] * mm_px / 1000
        v["rong_mm"] = v["rong_max_px"] * mm_px
        v["dien_tich_vung_m2"] = np.count_nonzero(vung) * m2_px
        v["muc"] = muc_do_vet_nut(v["rong_mm"], v["phan_loai"], v["dien_tich_vung_m2"], ch)
        ds.append(v)
    for o in o_ga:
        o["phan_loai"] = "Ổ gà"
        o["mask_anh_huong"] = cv2.dilate(o["mask"], K_dem)
        o["duong_kinh_mm"] = o["duong_kinh_px"] * mm_px
        o["muc"] = muc_do_o_ga(o["duong_kinh_mm"], o["toi_hon_nen_pct"], ch)
        ds.append(o)

    ds.sort(key=lambda d: (cv2.boundingRect(d["mask"])[1] // 50, cv2.boundingRect(d["mask"])[0]))   # trên→dưới, trái→phải
    luong = {}                                                          # (nhóm, mức) → tổng chiều dài (m) hoặc diện tích (m²)
    for i, d in enumerate(ds):
        d["id"] = i + 1
        x, y, bw, bh = cv2.boundingRect(d["mask"])
        ys, xs = np.nonzero(d["mask"])
        cx, cy = float(xs.mean()), float(ys.mean())                     # tâm = trung bình tọa độ các điểm của vùng
        d["bbox"] = [int(x), int(y), int(bw), int(bh)]
        d["tam_px"] = [round(cx, 1), round(cy, 1)]
        d["tam_m"] = [round(cx * mm_px / 1000, 3), round(cy * mm_px / 1000, 3)]
        d["vung"] = vung_tren_anh(cx, cy, w, h)
        d["dien_tich_m2"] = np.count_nonzero(d["mask"]) * m2_px
        d["dien_tich_anh_huong_m2"] = np.count_nonzero(d["mask_anh_huong"]) * m2_px
        anh_huong |= d["mask_anh_huong"]
        nhom = "o_ga" if d["loai"] == "o_ga" else ("nut_luoi" if d["phan_loai"].startswith("Nứt mạng") else "vet_nut")
        q = d["dai_m"] if nhom == "vet_nut" else (d["dien_tich_vung_m2"] if nhom == "nut_luoi" else d["dien_tich_m2"])
        luong[(nhom, d["muc"])] = luong.get((nhom, d["muc"]), 0) + q

    so_px_duong = max(int(np.count_nonzero(mat_duong)), 1)
    S = so_px_duong * m2_px                                             # diện tích MẶT ĐƯỜNG trong ảnh (m²)
    tong_tru = sum(HE_SO_TRU[n][m] * np.log10(1 + 100 * q / S) for (n, m), q in luong.items())
    ti_le = 100 * np.count_nonzero(anh_huong & mat_duong) / so_px_duong
    chi_so = float(np.clip(100 - tong_tru, 0, 100))
    tong_hop = {"so_vet_nut": sum(d["loai"] == "vet_nut" for d in ds),
                "so_o_ga": sum(d["loai"] == "o_ga" for d in ds),
                "tong_chieu_dai_nut_m": round(sum(d.get("dai_m", 0) for d in ds), 3),
                "dien_tich_hu_hong_m2": round(np.count_nonzero(mask_og | mask_nut) * m2_px, 4),
                "dien_tich_anh_huong_m2": round(np.count_nonzero(anh_huong) * m2_px, 4),
                "dien_tich_mat_duong_m2": round(S, 4),
                "mat_duong_pct_anh": round(100 * so_px_duong / (h * w), 1),
                "ti_le_anh_huong_pct": round(ti_le, 2),
                "chi_so_tinh_trang": round(chi_so, 1),
                "xep_loai": xep_loai(chi_so)}
    if not ds:
        canh_bao.append("Không phát hiện hư hỏng nào (mặt đường tốt, hoặc ảnh không phù hợp / ngưỡng quá chặt).")
    return {"anh": anh, "mm_px": mm_px, "tien_xu_ly": tx, "trung_gian": {**tg0, **tg1, **tg2},
            "mat_duong": mat_duong, "mask_o_ga": mask_og, "mask_nut": mask_nut, "mask_anh_huong": anh_huong, "hu_hong": ds,
            "chat_luong": chat_luong, "canh_bao": canh_bao, "tong_hop": tong_hop,
            "thoi_gian_s": round(time.time() - t0, 2)}


def bao_cao_json(kq, ten_anh="anh"):
    """Rút gọn kết quả thành từ điển chỉ gồm số và chuỗi (lưu JSON được)."""
    hu_hong = []
    for d in kq["hu_hong"]:
        muc = {"id": d["id"], "loai": "Ổ gà" if d["loai"] == "o_ga" else "Vết nứt", "phan_loai": d["phan_loai"],
               "muc_do": MUC_DO[d["muc"]],
               "vi_tri": {"bbox_xywh_px": d["bbox"], "tam_px": d["tam_px"], "tam_m": d["tam_m"], "vung": d["vung"]},
               "dien_tich_m2": round(d["dien_tich_m2"], 4),
               "dien_tich_anh_huong_m2": round(d["dien_tich_anh_huong_m2"], 4)}
        if d["loai"] == "o_ga":
            muc["kich_thuoc"] = {"duong_kinh_tuong_duong_mm": round(d["duong_kinh_mm"], 1),
                                 "toi_hon_nen_pct": round(d["toi_hon_nen_pct"], 1), "do_tron": round(d["do_tron"], 3),
                                 "do_dac": round(d["do_dac"], 3)}
        else:
            muc["kich_thuoc"] = {"chieu_dai_m": round(d["dai_m"], 3), "be_rong_mm": round(d["rong_mm"], 1),
                                 "goc_do": round(d["goc"], 1), "so_re_nhanh": d["so_re_nhanh"]}
        hu_hong.append(muc)
    return {"anh": ten_anh, "kich_thuoc_xu_ly": [kq["anh"].shape[1], kq["anh"].shape[0]],
            "mm_moi_px": round(kq["mm_px"], 3), "thoi_gian_xu_ly_s": kq["thoi_gian_s"],
            "chat_luong_anh": {k: round(v, 2) for k, v in kq["chat_luong"].items()}, "canh_bao": kq["canh_bao"],
            "tong_hop": kq["tong_hop"], "hu_hong": hu_hong}

