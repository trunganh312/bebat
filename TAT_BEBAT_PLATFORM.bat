@echo off
chcp 65001 >nul
color 0C
title [BỂ BẠT TRỌNG TRUNG] - Tắt Hệ Thống

echo ===============================================================================
echo                🛑 ĐANG TẮT MÁY CHỦ BỂ BẠT TRỌNG TRUNG PLATFORM
echo ===============================================================================
echo.

echo Đang đóng cổng 8008 (Django Backend)...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8008" ^| findstr "LISTENING"') do (
    taskkill /f /pid %%a >nul 2>&1
    echo -> Đã tắt tiến trình PID: %%a
)

echo Đang đóng cổng 3008 (Nuxt 3 Dashboard)...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":3008" ^| findstr "LISTENING"') do (
    taskkill /f /pid %%a >nul 2>&1
    echo -> Đã tắt tiến trình PID: %%a
)

echo.
echo ✅ ĐÃ TẮT TOÀN BỘ TIẾN TRÌNH THÀNH CÔNG!
echo Cửa sổ này sẽ tự đóng sau 2 giây...
timeout /t 2 >nul
exit /b 0
