# -*- coding: utf-8 -*-
"""(8) Cầu nối với trang web: nhận ảnh (base64) + tham số, gọi phan_tich, trả kết quả dạng JSON.
Nếu trang gửi kèm đáp án vẽ tay (mask) thì chấm luôn P / R / F1 bằng hàm của bước (9).
Dùng ở 2 nơi: web_app.py (chạy trên máy) và web/index.html (chạy trong trình duyệt bằng Pyodide, GitHub Pages)."""
import base64
from .buoc9_danh_gia import *


def ma_hoa(anh, rong=900):
    """Ảnh -> chuỗi base64 JPEG để hiện trên trang (thu nhỏ bằng INTER_AREA, CT 8.1)."""
    if anh.ndim == 2:
        anh = cv2.cvtColor(anh, cv2.COLOR_GRAY2BGR)
    if anh.shape[1] > rong:
        anh = cv2.resize(anh, (rong, round(anh.shape[0] * rong / anh.shape[1])), interpolation=cv2.INTER_AREA)
    return "data:image/jpeg;base64," + base64.b64encode(cv2.imencode(".jpg", anh, [cv2.IMWRITE_JPEG_QUALITY, 85])[1]).decode()


def giai_ma(chuoi, kieu=cv2.IMREAD_COLOR):
    """Chuỗi base64 (data URL) -> ảnh OpenCV."""
    b = base64.b64decode(chuoi.split(",", 1)[-1])
    return cv2.imdecode(np.frombuffer(b, np.uint8), kieu)


def xu_ly_yeu_cau(du_lieu):
    ch = dict(CAU_HINH, mm_moi_px=float(du_lieu.get("mm", 2.0)), khoanh_mat_duong=bool(du_lieu.get("khoanh", True)),
              nut_k_cao=float(du_lieu.get("k_cao", CAU_HINH["nut_k_cao"])))
    ch["nut_k_thap"] = round(ch["nut_k_cao"] * 0.63, 2)            # giữ tỉ lệ thấp / cao như mặc định (1.9 / 3.0)
    kq = phan_tich(giai_ma(du_lieu["anh"]), ch)
    bc = bao_cao_json(kq, du_lieu.get("ten", "anh"))
    gon = bool(du_lieu.get("gon", False))                          # chấm cả bộ: chỉ cần ảnh nhỏ, không cần các bước
    ra = {"tong_hop": bc["tong_hop"], "hu_hong": bc["hu_hong"], "canh_bao": bc["canh_bao"],
          "chat_luong": bc["chat_luong_anh"], "thoi_gian": kq["thoi_gian_s"],
          "anh": {"ket_qua": ma_hoa(ve_ket_qua(kq), 480 if gon else 900)}}

    # Có đáp án vẽ tay -> chấm điểm (bước 9)
    if du_lieu.get("dap_an"):
        da = giai_ma(du_lieu["dap_an"], cv2.IMREAD_GRAYSCALE)
        da = np.uint8(cv2.resize(da, kq["mask_nut"].shape[::-1], interpolation=cv2.INTER_NEAREST) > 127) * 255
        ra["cham"] = {k: round(float(v), 4) for k, v in danh_gia_mot_anh(kq["mask_nut"], da).items()}
        ra["anh"]["so_sanh"] = ma_hoa(anh_so_sanh(kq["anh"], kq["mask_nut"], da), 480 if gon else 900)
    # Có nhãn hỏng / lành (bộ ảnh Việt Nam) -> máy đoán đúng khi "có vết nứt" trùng với "hỏng"
    if du_lieu.get("nhan") in ("hong", "lanh"):
        ra["cham"] = {"dung": (len(kq["hu_hong"]) > 0) == (du_lieu["nhan"] == "hong")}
    if gon:
        return ra

    tx, tg = kq["tien_xu_ly"], kq["trung_gian"]
    ra["anh"]["goc"] = ma_hoa(kq["anh"])
    ra["mat_duong_ghi_chu"] = tg["mat_duong_ghi_chu"]
    ra["buoc"] = {                                                  # ảnh của từng bước, theo số file (1) ... (9)
        "1": [["Ảnh đầu vào (đã thu nhỏ còn rộng 800)", ma_hoa(kq["anh"], 480)]],
        "3": [["Cân bằng trắng", ma_hoa(tx["can_bang_trang"], 480)], ["Ảnh xám", ma_hoa(tx["xam"], 480)],
              ["Lọc song phương", ma_hoa(tx["loc_nhieu"], 480)], ["Mở xám: xóa hạt đá", ma_hoa(tx["xoa_hat_da"], 480)],
              ["Biến đổi log", ma_hoa(tx["log"], 480)]],
        "4": [["Ảnh xám đem kiểm tra", ma_hoa(tx["xam"], 480)]],
        "5": [["Điểm ảnh màu xám, gần màu mẫu", ma_hoa(tg["mat_duong_ung_vien"], 480)],
              ["Mặt nạ mặt đường", ma_hoa(kq["mat_duong"], 480)]],
        "6": [["Black-hat", ma_hoa(tg["nut_black_hat"], 480)], ["Ngưỡng trễ", ma_hoa(tg["nut_nhi_phan"], 480)],
              ["Vết nứt giữ lại", ma_hoa(kq["mask_nut"], 480)]],
        "7": [["Vùng ảnh hưởng (nới 10 cm)", ma_hoa(kq["mask_anh_huong"], 480)]],
    }
    return ra


def phan_tich_json(chuoi):
    """Trang web gửi chuỗi JSON, nhận lại chuỗi JSON."""
    try:
        return json.dumps(xu_ly_yeu_cau(json.loads(chuoi)), ensure_ascii=False, default=float)
    except Exception as loi:                                       # ảnh hỏng, quá nhỏ...: báo lỗi lên trang
        return json.dumps({"loi": str(loi)}, ensure_ascii=False)
