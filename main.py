# -*- coding: utf-8 -*-
"""Phân tích vết nứt trên một ảnh hoặc cả một thư mục ảnh.

Cách chạy:
    python main.py duong_dan_anh.jpg
    python main.py thu_muc_anh/            (mọi ảnh trong thư mục, kể cả thư mục con)
    python main.py anh.jpg --mm 1.5 --ra ket_qua --hien
Kết quả cho mỗi ảnh (trong thư mục --ra): <tên>_ket_qua.png, <tên>.json, <tên>.csv
"""
import argparse
import os

from xu_ly.buoc9_danh_gia import *


def cac_anh(duong_dan):
    if os.path.isfile(duong_dan):
        return [duong_dan]
    ds = []
    for goc, _, fs in os.walk(duong_dan):
        if os.path.basename(goc).lower() == "mask":              # bỏ thư mục đáp án
            continue
        ds += [os.path.join(goc, f) for f in sorted(fs) if f.lower().endswith(DUOI_ANH)]
    return ds


def chay():
    ts = argparse.ArgumentParser(description="Phát hiện và đánh giá vết nứt mặt đường nhựa")
    ts.add_argument("duong_dan", help="ảnh hoặc thư mục ảnh")
    ts.add_argument("--ra", default="ket_qua", help="thư mục lưu kết quả (mặc định: ket_qua)")
    ts.add_argument("--mm", type=float, default=CAU_HINH["mm_moi_px"], help="tỉ lệ mm / điểm ảnh của ảnh gốc")
    ts.add_argument("--khong-khoanh", action="store_true", help="tắt công đoạn 1 (dùng cả ảnh)")
    ts.add_argument("--hien", action="store_true", help="hiện các bước trung gian (chỉ khi chạy 1 ảnh)")
    tham = ts.parse_args()

    ch = dict(CAU_HINH, mm_moi_px=tham.mm, khoanh_mat_duong=not tham.khong_khoanh)
    ds = cac_anh(tham.duong_dan)
    if not ds:
        print("Không tìm thấy ảnh nào ở:", tham.duong_dan)
        return
    os.makedirs(tham.ra, exist_ok=True)
    tong = []
    for p in ds:
        ten = os.path.splitext(os.path.basename(p))[0]
        try:
            kq = phan_tich(doc_anh(p), ch)
        except Exception as loi:                                  # một ảnh lỗi không làm dừng cả thư mục
            print(f"[BỎ QUA] {ten}: {loi}")
            continue
        luu_ket_qua(kq, tham.ra, ten)
        th = kq["tong_hop"]
        tong.append({"anh": ten, **th})
        print(f"{ten}: {th['so_vet_nut']} vết nứt, dài {th['tong_chieu_dai_nut_m']} m, "
              f"điểm {th['chi_so_tinh_trang']}/100 ({th['xep_loai']}), mặt đường {th['mat_duong_pct_anh']}% ảnh")
        for cb in kq["canh_bao"]:
            print("   cảnh báo:", cb)
        if tham.hien and len(ds) == 1:
            hien_cac_buoc(kq)
    if len(tong) > 1:
        with open(os.path.join(tham.ra, "tong_hop.csv"), "w", encoding="utf-8-sig", newline="") as f:
            viet = csv.DictWriter(f, fieldnames=list(tong[0]))
            viet.writeheader()
            viet.writerows(tong)
        print(f"\nĐã xử lý {len(tong)}/{len(ds)} ảnh. Bảng tổng hợp: {os.path.join(tham.ra, 'tong_hop.csv')}")


if __name__ == "__main__":
    chay()
