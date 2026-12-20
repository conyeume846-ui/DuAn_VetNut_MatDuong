# -*- coding: utf-8 -*-
"""Bước 5 — Phân loại vết nứt, mức độ và điểm tình trạng theo ASTM D6433 (xấp xỉ)."""
from .vet_nut import *

# Hệ số điểm trừ theo (Nhẹ, Trung bình, Nặng): điểm trừ = hệ số × log10(1 + mật độ %)  (xấp xỉ đường cong ASTM D6433)
HE_SO_TRU = {"vet_nut": (10, 20, 35), "nut_luoi": (20, 35, 50), "o_ga": (30, 45, 60)}
# 7 mức xếp loại PCI của ASTM D6433
XEP_LOAI = [(86, "Tốt"), (71, "Khá"), (56, "Trung bình"), (41, "Kém"), (26, "Rất kém"), (11, "Nghiêm trọng"), (0, "Hỏng")]
TEN_KHONG_DAU = {"Ổ gà": "O ga", "Nứt dọc": "Nut doc", "Nứt ngang": "Nut ngang", "Nứt chéo": "Nut cheo",
                 "Nứt mạng lưới (da cá sấu)": "Nut luoi"}


def phan_loai_vet_nut(v, ch=CAU_HINH):
    if v["so_re_nhanh"] >= ch["nut_re_nhanh_luoi"] and v["dong_huong"] < ch["nut_dong_huong_luoi"]:
        return "Nứt mạng lưới (da cá sấu)"
    if 60 <= v["goc"] <= 120:
        return "Nứt dọc"
    if v["goc"] < 30 or v["goc"] > 150:
        return "Nứt ngang"
    return "Nứt chéo"


def muc_do_vet_nut(rong_mm, loai, dien_tich_vung_m2, ch=CAU_HINH):
    a, b = ch["nut_rong_mm"]
    muc = 0 if rong_mm < a else (1 if rong_mm <= b else 2)
    if loai.startswith("Nứt mạng lưới"):
        muc = max(muc, 1)
        if dien_tich_vung_m2 > ch["luoi_dien_tich_nang_m2"]:
            muc = 2
    return muc


def muc_do_o_ga(duong_kinh_mm, toi_hon_nen_pct, ch=CAU_HINH):
    a, b = ch["o_ga_duong_kinh_mm"]
    muc = 0 if duong_kinh_mm <= a else (1 if duong_kinh_mm <= b else 2)
    if toi_hon_nen_pct >= ch["o_ga_toi_sau_pct"]:
        muc = min(2, muc + 1)
    return muc


def xep_loai(chi_so):
    return next(ten for nguong, ten in XEP_LOAI if chi_so >= nguong)

