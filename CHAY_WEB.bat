@echo off
chcp 65001 >nul
title Vet nut mat duong - trang web
cd /d "%~dp0"

set "PY=python"
where python >nul 2>nul || set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
"%PY%" --version >nul 2>nul || (
  echo.
  echo  Chua cai Python. Vao https://www.python.org/downloads/ de cai,
  echo  nho tick o "Add python.exe to PATH", roi nhap dup lai file nay.
  echo.
  pause
  exit /b
)

"%PY%" -c "import cv2, skimage, scipy" >nul 2>nul || (
  echo Lan dau chay: dang cai thu vien, cho 2-5 phut...
  "%PY%" -m pip install -r requirements.txt
)

echo.
echo  Trang web se tu mo trong trinh duyet: http://localhost:8000
echo  Dung xong thi dong cua so nay.
echo.
"%PY%" web_app.py
pause
