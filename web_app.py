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
from xu_ly.giao_dien_web import *    # noqa: E402  (xu_ly_yeu_cau, phan_tich_json)

CONG = int(os.environ.get("PORT", 8000))
TRANG = os.path.join("web", "index.html")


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
        ra = phan_tich_json(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))
        self._gui(200, "application/json; charset=utf-8", ra.encode())

    def log_message(self, *a):                                     # không in log mỗi yêu cầu
        pass


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # in được tiếng Việt ở mọi cửa sổ lệnh
    may = ThreadingHTTPServer(("127.0.0.1", CONG), XuLy)
    dia_chi = f"http://localhost:{CONG}"
    print(f"Trang web đang chạy: {dia_chi}\nĐóng cửa sổ này để tắt.")
    if "--khong-mo" not in sys.argv:
        threading.Timer(1.0, lambda: webbrowser.open(dia_chi)).start()
    may.serve_forever()
