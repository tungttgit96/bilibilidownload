@echo off
title TungStack Bilibili Downloader - Setup
color 0b

echo ======================================================
echo     TUNGSTACK BILIBILI DOWNLOADER - AUTO SETUP
echo ======================================================
echo.

python --version >nul 2>&1
if %errorlevel% neq 0 (
    color 0c
    echo [LOI] Khong tim thay Python! Tai tai: https://www.python.org/
    echo Nho tich "Add Python to PATH" khi cai dat.
    pause
    exit
)

echo [+] Cai dat thu vien...
python -m pip install --upgrade pip >nul
pip install customtkinter yt-dlp

ffmpeg -version >nul 2>&1
if %errorlevel% neq 0 (
    color 0e
    echo [CANH BAO] Khong tim thay FFmpeg. Video co the bi loi.
)

echo.
echo ======================================================
echo     SAN SANG! DANG MO TOOL...
echo ======================================================
echo.

python tungstack_downloader.py
pause
