# -*- coding: utf-8 -*-
"""(8) Vẽ kết quả lên ảnh, xuất ảnh / JSON / CSV và hiển thị các bước trung gian."""
from .buoc2_he_thong import *

def ve_ket_qua(kq):
    anh = kq["anh"].copy()
    lop = anh.copy()
    if "mat_duong" in kq and np.count_nonzero(kq["mat_duong"] == 0):    # ngoài mặt đường: làm tối đi
        lop[kq["mat_duong"] == 0] = (lop[kq["mat_duong"] == 0] * 0.35).astype(np.uint8)
    anh = cv2.addWeighted(lop, 0.45, anh, 0.55, 0)                      # trộn hai ảnh, cv2.addWeighted (CT 3.10)
    if "mat_duong" in kq and np.count_nonzero(kq["mat_duong"] == 0):    # viền mặt đường (công đoạn 1): xanh lơ
        vien_md, _ = cv2.findContours(kq["mat_duong"], cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(anh, vien_md, -1, (255, 255, 0), 2)
    for d in kq["hu_hong"]:                                             # vết nứt: tô đậm, làm dày 1 px cho dễ nhìn
        anh[cv2.dilate(d["mask"], np.ones((3, 3), np.uint8)) > 0] = MAU_MUC[d["muc"]]
    vien, _ = cv2.findContours(kq["mask_anh_huong"], cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(anh, vien, -1, (255, 220, 120), 1)
    for d in kq["hu_hong"]:
        x, y, w, h = d["bbox"]
        mau = MAU_MUC[d["muc"]]
        cv2.rectangle(anh, (x, y), (x + w, y + h), mau, 2)
        nhan = f"#{d['id']} {TEN_KHONG_DAU[d['phan_loai']]} {MUC_DO_KHONG_DAU[d['muc']]}"
        tw, th = 8 * len(nhan), 10                                      # cỡ chữ 0.45: mỗi ký tự rộng khoảng 8 px
        y_chu = y - 4 if y - th - 6 > 0 else y + h + th + 4
        cv2.rectangle(anh, (x, y_chu - th - 3), (x + tw + 4, y_chu + 3), mau, -1)
        cv2.putText(anh, nhan, (x + 2, y_chu), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
    th = kq["tong_hop"]
    xl = {"Tốt": "TOT", "Khá": "KHA", "Trung bình": "TRUNG BINH", "Kém": "KEM", "Rất kém": "RAT KEM",
          "Nghiêm trọng": "NGHIEM TRONG", "Hỏng": "HONG"}[th["xep_loai"]]
    dong = (f"Chi so {th['chi_so_tinh_trang']:.0f}/100 ({xl}) | Nut: {th['so_vet_nut']}"
            f" | Anh huong: {th['dien_tich_anh_huong_m2']:.2f} m2 ({th['ti_le_anh_huong_pct']:.1f}%)")
    ra = np.full((anh.shape[0] + 30, anh.shape[1], 3), 40, np.uint8)     # thêm dải 30 px phía trên để ghi tổng hợp
    ra[30:] = anh
    cv2.putText(ra, dong, (8, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    return ra


def bang_hu_hong(kq):
    """Danh sách dòng (từ điển) để in bảng / ghi CSV."""
    dong = []
    for d in kq["hu_hong"]:
        dong.append({"ID": d["id"], "Loại": d["phan_loai"], "Mức độ": MUC_DO[d["muc"]], "Vị trí": d["vung"],
                     "Tâm x (m)": d["tam_m"][0], "Tâm y (m)": d["tam_m"][1],
                     "Khung bao (x,y,w,h)": " ".join(map(str, d["bbox"])),
                     "Kích thước": f"dài {d['dai_m']:.2f} m, rộng {d['rong_mm']:.1f} mm",
                     "Diện tích (m²)": round(d["dien_tich_m2"], 4),
                     "Vùng ảnh hưởng (m²)": round(d["dien_tich_anh_huong_m2"], 4)})
    return dong


def luu_ket_qua(kq, thu_muc="ket_qua", ten="anh"):
    """Ghi <ten>_ket_qua.png, <ten>.json, <ten>.csv vào thư mục; trả về danh sách đường dẫn."""
    os.makedirs(thu_muc, exist_ok=True)
    goc = os.path.join(thu_muc, os.path.splitext(ten)[0])
    ghi_anh(goc + "_ket_qua.png", ve_ket_qua(kq))
    with open(goc + ".json", "w", encoding="utf-8") as f:
        json.dump(bao_cao_json(kq, ten), f, ensure_ascii=False, indent=2)
    dong = bang_hu_hong(kq)
    with open(goc + ".csv", "w", encoding="utf-8-sig", newline="") as f:       # utf-8-sig: Excel đọc đúng dấu
        cot = list(dong[0].keys()) if dong else ["ID"]
        viet = csv.DictWriter(f, fieldnames=cot)
        viet.writeheader()
        viet.writerows(dong)
    return [goc + "_ket_qua.png", goc + ".json", goc + ".csv"]


def hien_cac_buoc(kq):
    tx, tg = kq["tien_xu_ly"], kq["trung_gian"]
    hien(("1. Ảnh đầu vào", rgb(kq["anh"])), ("2. Cân bằng trắng → xám", tx["xam"]),
         ("3. Lọc bilateral", tx["loc_nhieu"]), ("4. Mở xám: xóa hạt đá", tx["xoa_hat_da"]),
         ("5. Biến đổi log", tx["log"]), ("6. CĐ1: chọn màu xám (HSV)", tg["mat_duong_ung_vien"]),
         ("7. CĐ1: mặt nạ mặt đường", kq["mat_duong"]), ("8. Black-hat nhỏ (nứt)", tg["nut_black_hat"]),
         ("9. Ngưỡng trễ", tg["nut_nhi_phan"]), ("10. Mặt nạ vết nứt", kq["mask_nut"]),
         ("11. Vùng ảnh hưởng", kq["mask_anh_huong"]), ("12. Kết quả", rgb(ve_ket_qua(kq))), cot=4)
