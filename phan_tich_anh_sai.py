# -*- coding: utf-8 -*-
"""Đo TOÀN BỘ tập test và tìm lý do máy sai: vết nứt bị sót ở công đoạn nào, sót nhiều ở vết rộng hay vết mảnh.

Cách chạy (sau khi đã có ket_qua/do_chinh_xac.csv):
    python phan_tich_anh_sai.py "../ẢNH"
Kết quả: bảng in ra màn hình và file ket_qua/tung_anh_test.csv (mỗi ảnh một dòng, mở bằng Excel).
"""
import sys
from multiprocessing import Pool

from xu_ly.buoc9_danh_gia import *

COT = ["bo", "anh", "nhan", "so_vet_nut", "P", "R", "F1", "rong_px", "sot_khoanh", "sot_nguong", "sot_loc"]
NHOM_RONG = [(0, 4), (4, 8), (8, 15), (15, 25), (25, 999)]


def do_mot_anh(viec):
    bo, k_cao, k_thap, p, da, nhan = viec
    kq = phan_tich(doc_anh(p), dict(CAU_HINH, nut_k_cao=k_cao, nut_k_thap=k_thap))
    d = {"bo": bo, "anh": os.path.basename(p), "nhan": "" if nhan is None else "hỏng" if nhan else "lành",
         "so_vet_nut": len(kq["hu_hong"])}
    if not da:
        return d
    may = kq["mask_nut"]
    dap_an = doc_dap_an(da, may.shape[::-1])
    d.update(danh_gia_mot_anh(may, dap_an))
    that = dap_an > 0
    if that.any():                                                       # đi theo từng điểm nứt thật, xem mất ở đâu
        K = phan_tu(7)                                                   # lệch trong 3 điểm ảnh vẫn tính đúng
        trong_duong = kq["mat_duong"] > 0
        qua_nguong = cv2.dilate(kq["trung_gian"]["nut_nhi_phan"], K) > 0
        con_lai = cv2.dilate(may, K) > 0
        d["sot_khoanh"] = np.mean(~trong_duong[that])                              # công đoạn 1 cắt mất
        d["sot_nguong"] = np.mean((trong_duong & ~qua_nguong)[that])               # black-hat không vượt ngưỡng
        d["sot_loc"] = np.mean((trong_duong & qua_nguong & ~con_lai)[that])        # bị loại vì ngắn / nhỏ / không thon dài
        kc = cv2.distanceTransform(np.uint8(that), cv2.DIST_L2, 5)                 # bề rộng thật (CT 6.7)
        d["rong_px"] = 2 * np.median(kc[skeletonize(that)]) - 1
    return d


def tb(ds, cot):
    return 100 * np.mean([d[cot] for d in ds])


def chay(thu_muc):
    with open(os.path.join("ket_qua", "do_chinh_xac.csv"), encoding="utf-8-sig") as f:
        nguong = {d["bo"]: [float(x) for x in d["nguong"].split("/")] for d in csv.DictReader(f)}
    viec = [(bo, *k, *a) for bo, k in nguong.items() for a in lay_anh(os.path.join(thu_muc, bo, "3_TEST"))]
    # chạy nhiều ảnh cùng lúc; mỗi tiến trình chỉ dùng 1 luồng OpenCV để không tranh nhau CPU
    with Pool(max(1, (os.cpu_count() or 2) // 2), cv2.setNumThreads, (1,)) as nhom:
        kq = nhom.map(do_mot_anh, viec, chunksize=4)

    print(f"{'Bộ ảnh':32} {'ảnh':>4} {'P':>5} {'R':>5} {'F1':>5}")
    for bo in nguong:
        z = [d for d in kq if d["bo"] == bo]
        if "F1" in z[0]:
            print(f"{bo:32} {len(z):4} {tb(z, 'P'):4.0f}% {tb(z, 'R'):4.0f}% {tb(z, 'F1'):4.0f}%")
        else:
            for nhan in ("hỏng", "lành"):
                y = [d for d in z if d["nhan"] == nhan]
                print(f"{bo:32} {nhan}: đoán đúng {sum((d['so_vet_nut'] > 0) == (nhan == 'hỏng') for d in y)}/{len(y)}")

    co = [d for d in kq if "rong_px" in d]
    print(f"\n{'Bề rộng vết nứt thật':22} {'ảnh':>4} {'R':>5} {'F1':>5} | sót vì: khoanh, ngưỡng, bộ lọc")
    for a, b in NHOM_RONG:
        z = [d for d in co if a <= d["rong_px"] < b]
        if z:
            print(f"{a:3} – {b:3} điểm ảnh      {len(z):4} {tb(z, 'R'):4.0f}% {tb(z, 'F1'):4.0f}% | "
                  f"{tb(z, 'sot_khoanh'):4.0f}% {tb(z, 'sot_nguong'):4.0f}% {tb(z, 'sot_loc'):4.0f}%")
    with open(os.path.join("ket_qua", "tung_anh_test.csv"), "w", encoding="utf-8-sig", newline="") as f:
        viet = csv.DictWriter(f, fieldnames=COT)
        viet.writeheader()
        viet.writerows(kq)
    print("\nĐã lưu ket_qua/tung_anh_test.csv")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit('Cách dùng: python phan_tich_anh_sai.py "../ẢNH"')
    chay(sys.argv[1])
