# -*- coding: utf-8 -*-
"""Giao diện web chạy trên máy: python web_app.py  rồi mở http://localhost:8000
Chỉ dùng thư viện có sẵn của Python (http.server) để phục vụ trang; phần xử lý ảnh là gói xu_ly."""
import base64
import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

os.chdir(os.path.dirname(os.path.abspath(__file__)))
from xu_ly.danh_gia import *          # noqa: E402

CONG = int(os.environ.get("PORT", 8000))
TRANG = os.path.join("web", "index.html")


def ma_hoa(anh, rong=900):
    """Ảnh -> chuỗi base64 JPEG để hiện trên trang (thu nhỏ bằng INTER_AREA, CT 8.1)."""
    if anh.ndim == 2:
        anh = cv2.cvtColor(anh, cv2.COLOR_GRAY2BGR)
    if anh.shape[1] > rong:
        anh = cv2.resize(anh, (rong, round(anh.shape[0] * rong / anh.shape[1])), interpolation=cv2.INTER_AREA)
    return "data:image/jpeg;base64," + base64.b64encode(cv2.imencode(".jpg", anh, [cv2.IMWRITE_JPEG_QUALITY, 88])[1]).decode()


def xu_ly_yeu_cau(du_lieu):
    b = base64.b64decode(du_lieu["anh"].split(",", 1)[-1])
    anh = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)
    ch = dict(CAU_HINH, mm_moi_px=float(du_lieu.get("mm", 2.0)), khoanh_mat_duong=bool(du_lieu.get("khoanh", True)),
              nut_k_cao=float(du_lieu.get("k_cao", CAU_HINH["nut_k_cao"])))
    ch["nut_k_thap"] = round(ch["nut_k_cao"] * 0.63, 2)            # giữ tỉ lệ thấp / cao như mặc định (1.9 / 3.0)
    kq = phan_tich(anh, ch)
    tx, tg = kq["tien_xu_ly"], kq["trung_gian"]
    bc = bao_cao_json(kq, du_lieu.get("ten", "anh"))
    return {"tong_hop": bc["tong_hop"], "hu_hong": bc["hu_hong"], "canh_bao": bc["canh_bao"],
            "thoi_gian": kq["thoi_gian_s"],
            "anh": {"goc": ma_hoa(kq["anh"]), "ket_qua": ma_hoa(ve_ket_qua(kq))},
            "buoc": [["Ảnh xám", ma_hoa(tx["xam"], 400)], ["Lọc nhiễu", ma_hoa(tx["loc_nhieu"], 400)],
                     ["Xóa hạt đá", ma_hoa(tx["xoa_hat_da"], 400)], ["Biến đổi log", ma_hoa(tx["log"], 400)],
                     ["CĐ1 · màu xám", ma_hoa(tg["mat_duong_ung_vien"], 400)],
                     ["CĐ1 · mặt đường", ma_hoa(kq["mat_duong"], 400)],
                     ["CĐ2 · black-hat", ma_hoa(tg["nut_black_hat"], 400)],
                     ["CĐ2 · ngưỡng trễ", ma_hoa(tg["nut_nhi_phan"], 400)],
                     ["CĐ2 · vết nứt", ma_hoa(kq["mask_nut"], 400)]]}


class XuLy(BaseHTTPRequestHandler):
    def _gui(self, ma, kieu, noi_dung):
        self.send_response(ma)
        self.send_header("Content-Type", kieu)
        self.send_header("Content-Length", str(len(noi_dung)))
        self.end_headers()
        self.wfile.write(noi_dung)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open(TRANG, "rb") as f:
                self._gui(200, "text/html; charset=utf-8", f.read())
        else:
            self._gui(404, "text/plain", b"not found")

    def do_POST(self):
        if self.path != "/phan_tich":
            return self._gui(404, "text/plain", b"not found")
        try:
            du_lieu = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            ra = xu_ly_yeu_cau(du_lieu)
            ma = 200
        except Exception as loi:                                   # ảnh hỏng, quá nhỏ...: báo lỗi lên trang
            ra, ma = {"loi": str(loi)}, 400
        self._gui(ma, "application/json; charset=utf-8", json.dumps(ra, ensure_ascii=False, default=float).encode())

    def log_message(self, *a):                                     # không in log mỗi yêu cầu
        pass


if __name__ == "__main__":
    may = ThreadingHTTPServer(("127.0.0.1", CONG), XuLy)
    dia_chi = f"http://localhost:{CONG}"
    print(f"Trang web đang chạy: {dia_chi}\nĐóng cửa sổ này để tắt.")
    if "--khong-mo" not in sys.argv:
        threading.Timer(1.0, lambda: webbrowser.open(dia_chi)).start()
    may.serve_forever()
