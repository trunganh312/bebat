@echo off
chcp 65001 >nul
title Bebat Studio - Hệ Thống Sản Xuất Video & Đa Kênh Local (Zero-Docker)
echo ===================================================================
echo     🚀 ĐANG KHỞI ĐỘNG BEBAT STUDIO (CHẠY 100%% LOCAL TRÊN MÁY TÍNH)
echo     Kiến trúc: SQLite3 + Static Nuxt 3 SPA + Gemini AI
echo     Không cần Docker, không cần PostgreSQL, dữ liệu lưu trên máy!
echo ===================================================================

cd /d "%~dp0"

:: 1. Tìm đường dẫn Python trên máy
set PYTHON_CMD=

:: 1. Ưu tiên sử dụng Windows Python Runtime nhúng sẵn (Không cần cài Python)
if exist "python_runtime\python.exe" (
    set "PYTHON_CMD=python_runtime\python.exe"
    goto :RUN_APP
)

if exist "api\.venv\Scripts\python.exe" (
    set "PYTHON_CMD=api\.venv\Scripts\python.exe"
    goto :RUN_APP
)

where python >nul 2>&1
if %errorlevel% equ 0 (
    set "PYTHON_CMD=python"
    goto :RUN_APP
)

where py >nul 2>&1
if %errorlevel% equ 0 (
    set "PYTHON_CMD=py -3"
    goto :RUN_APP
)

:: Nếu máy hoàn toàn chưa cài Python
echo ⚠️ Không tìm thấy Python trên máy tính này!
echo 👉 Vui lòng cài đặt Python (tích chọn 'Add Python to PATH'): https://www.python.org/downloads/
echo Hoặc liên hệ hỗ trợ kỹ thuật để nhận gói Python Portable giải nén chạy ngay.
pause
exit /b 1

:RUN_APP
echo 📦 Đang dùng Python: %PYTHON_CMD%
echo 🚀 Đang khởi động ứng dụng Bebat Studio...
%PYTHON_CMD% desktop_app.py

if %errorlevel% neq 0 (
    echo.
    echo ⚠️ Ứng dụng đã dừng lại. Nhấn phím bất kỳ để đóng cửa sổ.
    pause
)
