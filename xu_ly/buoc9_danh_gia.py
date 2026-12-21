# -*- coding: utf-8 -*-
"""(9) Đánh giá độ chính xác: so với đáp án vẽ tay (Precision, Recall, F1) và đọc các bộ ảnh train / validation / test."""
from .buoc8_xuat_ket_qua import *

def prf(tp_du_doan, tong_du_doan, tp_dap_an, tong_dap_an):
    p = tp_du_doan / tong_du_doan if tong_du_doan else (1.0 if tong_dap_an == 0 else 0.0)
    r = tp_dap_an / tong_dap_an if tong_dap_an else 1.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def danh_gia_mot_anh(mask_may, dap_an, dung_sai=3):
    """So mặt nạ vết nứt của máy với đáp án vẽ tay (cùng kích thước, 0 / 255).
    Lệch trong vòng `dung_sai` điểm ảnh vẫn tính là đúng (người vẽ tay cũng lệch 1–3 điểm ảnh).
      P  (độ chuẩn)  = phần máy vẽ nằm gần đáp án / toàn bộ phần máy vẽ
      R  (độ phủ)    = phần đáp án được máy vẽ trúng / toàn bộ đáp án
      F1             = trung bình điều hòa của P và R"""
    K = phan_tu(2 * dung_sai + 1)
    du, da = mask_may > 0, dap_an > 0
    p, r, f1 = prf(np.sum(du & (cv2.dilate(dap_an, K) > 0)), du.sum(), np.sum(da & (cv2.dilate(mask_may, K) > 0)), da.sum())
    return {"P": p, "R": r, "F1": f1}


def anh_so_sanh(anh, mask_may, dap_an, dung_sai=3):
    """Ảnh tô màu để xem máy đúng / sai ở đâu: xanh lá = máy tìm đúng, đỏ = máy tìm thừa, xanh dương = máy bỏ sót."""
    K = phan_tu(2 * dung_sai + 1)
    du, da = mask_may > 0, dap_an > 0
    ra = (anh * 0.5).astype(np.uint8)                                    # làm tối ảnh gốc cho màu nổi lên
    ra[du & (cv2.dilate(dap_an, K) > 0)] = (0, 200, 0)                   # đúng
    ra[du & ~(cv2.dilate(dap_an, K) > 0)] = (0, 0, 255)                  # thừa
    ra[da & ~(cv2.dilate(mask_may, K) > 0)] = (255, 120, 0)              # sót
    return ra


# ---------------- Đọc bộ ảnh có đáp án, chia 3 tập: train / validation / test ----------------
DUOI_ANH = (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff")
TEN_THU_MUC_HONG = ("hong", "potholes", "pothole", "cracked")
TEN_THU_MUC_LANH = ("lanh", "normal", "uncracked")
CAC_TAP = ("1_TRAIN", "2_VALIDATION", "3_TEST")


def tim_dap_an(goc, f):
    """Đáp án của ảnh f: file .mat trong groundTruth/ hoặc ảnh cùng tên trong mask/ (cạnh thư mục image/)."""
    ten = os.path.splitext(f)[0]
    cha = os.path.dirname(goc)
    for p in (os.path.join(cha, "groundTruth", ten + ".mat"), os.path.join(cha, "mask", ten + ".png"),
              os.path.join(cha, "mask", ten + ".jpg"), os.path.join(cha, "mask", f)):
        if os.path.exists(p):
            return p
    return None


def doc_dap_an(p, kich_thuoc):
    """Đọc đáp án thành ảnh nhị phân 0 / 255 cùng kích thước với mặt nạ vết nứt của máy."""
    if p.endswith(".mat"):
        from scipy.io import loadmat                              # đáp án dạng .mat (CrackForest bản gốc)
        da = np.uint8(loadmat(p)["groundTruth"][0, 0]["Segmentation"] > 1) * 255
    else:
        da = np.uint8(cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_GRAYSCALE) > 127) * 255        # trắng là vết nứt
    return cv2.resize(da, kich_thuoc, interpolation=cv2.INTER_NEAREST)


def lay_anh(thu_muc_tap, so_anh=None):
    """Danh sách (ảnh, đáp án, nhãn hỏng/lành) trong một tập. Chỉ lấy ảnh CÓ nhãn."""
    ds = []
    for goc, _, fs in os.walk(thu_muc_tap):
        ten_tm = os.path.basename(goc).lower()
        if ten_tm == "mask":
            continue
        nhan = True if ten_tm in TEN_THU_MUC_HONG else False if ten_tm in TEN_THU_MUC_LANH else None
        for f in sorted(fs):
            if f.lower().endswith(DUOI_ANH):
                da = tim_dap_an(goc, f)
                if da or nhan is not None:
                    ds.append((os.path.join(goc, f), da, nhan))
    if so_anh and len(ds) > so_anh:
        ds = [ds[i] for i in sorted(np.random.default_rng(0).choice(len(ds), so_anh, replace=False))]
    return ds


def do_mot_tap(ds, ch=CAU_HINH):
    """Chạy hệ thống trên một tập; trả về P, R, F1 trung bình (ảnh có mask) và Accuracy (ảnh hỏng / lành)."""
    P, R, F, dung, tong = [], [], [], 0, 0
    for p, da, nhan in ds:
        try:
            kq = phan_tich(doc_anh(p), ch)
        except Exception:
            continue
        if da:
            s = danh_gia_mot_anh(kq["mask_nut"], doc_dap_an(da, kq["mask_nut"].shape[::-1]))
            P.append(s["P"]); R.append(s["R"]); F.append(s["F1"])
        else:
            tong += 1
            dung += (len(kq["hu_hong"]) > 0) == nhan
    tb = lambda x: float(np.mean(x)) if x else None
    return {"P": tb(P), "R": tb(R), "F1": tb(F), "Acc": dung / tong if tong else None, "so_anh": len(ds)}


def diem_chon(kq):
    """Tiêu chí so sánh: F1 nếu tập có mask, Accuracy nếu tập chỉ có nhãn hỏng / lành."""
    return kq["F1"] if kq["F1"] is not None else (kq["Acc"] or 0)


def chon_tham_so(goc_bo, cac_nguong, so_anh=(30, 30, 100), giu_lai=3, in_ra=print):
    """Quy trình 3 tập cho MỘT bộ ảnh (không có AI, chỉ chỉnh tham số bằng tay):
       1_TRAIN      : thử mọi cặp ngưỡng, giữ `giu_lai` cặp tốt nhất
       2_VALIDATION : đo lại các cặp đó trên ảnh chưa dùng để chỉnh, chọn 1 cặp tốt nhất
       3_TEST       : đo MỘT LẦN với cặp đã chọn -> con số đưa vào báo cáo"""
    tap = [lay_anh(os.path.join(goc_bo, t), n) for t, n in zip(CAC_TAP, so_anh)]
    thu = []
    for k_cao, k_thap in cac_nguong:
        kq = do_mot_tap(tap[0], dict(CAU_HINH, nut_k_cao=k_cao, nut_k_thap=k_thap))
        thu.append(((k_cao, k_thap), kq))
        in_ra(f"  train      {k_cao}/{k_thap}: {diem_chon(kq):.3f}")
    thu.sort(key=lambda t: -diem_chon(t[1]))
    xet = []
    for (k_cao, k_thap), _ in thu[:giu_lai]:
        kq = do_mot_tap(tap[1], dict(CAU_HINH, nut_k_cao=k_cao, nut_k_thap=k_thap))
        xet.append(((k_cao, k_thap), kq))
        in_ra(f"  validation {k_cao}/{k_thap}: {diem_chon(kq):.3f}")
    tot = max(xet, key=lambda t: diem_chon(t[1]))[0]
    test = do_mot_tap(tap[2], dict(CAU_HINH, nut_k_cao=tot[0], nut_k_thap=tot[1]))
    in_ra(f"  -> chọn {tot[0]}/{tot[1]}; test: " + ", ".join(f"{k} {v:.3f}" for k, v in test.items()
                                                            if isinstance(v, float)))
    return {"nguong": tot, "so_anh": [len(t) for t in tap], "test": test}
