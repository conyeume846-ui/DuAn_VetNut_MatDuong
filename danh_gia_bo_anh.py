# -*- coding: utf-8 -*-
"""Đo độ chính xác trên các bộ ảnh CÓ NHÃN, theo 3 tập train / validation / test.

Mỗi bộ ảnh phải có dạng:
    <bộ>/1_TRAIN/image  + 1_TRAIN/mask          (hoặc 1_TRAIN/hong, 1_TRAIN/lanh)
    <bộ>/2_VALIDATION/...
    <bộ>/3_TEST/...
Cách chạy:
    python danh_gia_bo_anh.py "../ẢNH"
Kết quả: bảng in ra màn hình và file ket_qua/do_chinh_xac.csv
"""
import argparse

from xu_ly.buoc9_danh_gia import *

CAC_NGUONG = [(1.5, 1.0), (2.0, 1.3), (2.5, 1.6), (3.0, 1.9), (3.5, 2.2), (4.0, 2.5), (4.5, 2.8)]   # các cặp (k_cao, k_thap) đem thử


def chay():
    ts = argparse.ArgumentParser(description="Đo độ chính xác theo train / validation / test")
    ts.add_argument("thu_muc", help="thư mục chứa các bộ ảnh (ví dụ ẢNH)")
    ts.add_argument("--so-anh", type=int, nargs=3, default=[30, 30, 0], metavar=("TRAIN", "VAL", "TEST"),
                    help="số ảnh tối đa lấy ở mỗi tập, 0 = lấy hết (mặc định 30 30 0: đo trên TOÀN BỘ tập test)")
    tham = ts.parse_args()

    bang = []
    for bo in sorted(os.listdir(tham.thu_muc)):
        goc_bo = os.path.join(tham.thu_muc, bo)
        if not all(os.path.isdir(os.path.join(goc_bo, t)) for t in CAC_TAP):
            continue
        print(f"\n=== {bo} ===")
        if os.path.isdir(os.path.join(goc_bo, "3_TEST", "mask")):
            kq = chon_tham_so(goc_bo, CAC_NGUONG, tuple(tham.so_anh))
        else:
            # Bộ chỉ có nhãn hỏng / lành mà ảnh lành rất ít: chọn ngưỡng theo Acc sẽ ra mức "ảnh nào cũng báo hỏng",
            # nên giữ ngưỡng mặc định trong CAU_HINH và chỉ đo trên tập test
            ds = lay_anh(os.path.join(goc_bo, "3_TEST"), tham.so_anh[2])
            kq = {"nguong": (CAU_HINH["nut_k_cao"], CAU_HINH["nut_k_thap"]), "so_anh": [0, 0, len(ds)], "test": do_mot_tap(ds)}
        t = kq["test"]
        bang.append({"bo": bo, "nguong": f"{kq['nguong'][0]}/{kq['nguong'][1]}",
                     "so_anh_train": kq["so_anh"][0], "so_anh_val": kq["so_anh"][1], "so_anh_test": kq["so_anh"][2],
                     "P": t["P"], "R": t["R"], "F1": t["F1"], "Acc": t["Acc"]})
    if not bang:
        print("Không thấy bộ ảnh nào có đủ 1_TRAIN, 2_VALIDATION, 3_TEST trong", tham.thu_muc)
        return

    pt = lambda x: "—" if x is None else f"{100 * x:.0f}%"
    print("\nKẾT QUẢ TRÊN TẬP TEST (ảnh máy chưa dùng để chỉnh hay chọn tham số)")
    print(f"{'Bộ ảnh':32} {'ngưỡng':>8} {'test':>5} {'P':>6} {'R':>6} {'F1':>6} {'Acc':>6}")
    for b in bang:
        print(f"{b['bo']:32} {b['nguong']:>8} {b['so_anh_test']:>5} {pt(b['P']):>6} {pt(b['R']):>6} "
              f"{pt(b['F1']):>6} {pt(b['Acc']):>6}")
    os.makedirs("ket_qua", exist_ok=True)
    with open(os.path.join("ket_qua", "do_chinh_xac.csv"), "w", encoding="utf-8-sig", newline="") as f:
        viet = csv.DictWriter(f, fieldnames=list(bang[0]))
        viet.writeheader()
        viet.writerows(bang)
    print("\nĐã lưu ket_qua/do_chinh_xac.csv")


if __name__ == "__main__":
    chay()
