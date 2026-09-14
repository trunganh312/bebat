@echo off
chcp 65001 >nul
color 0A
title [BỂ BẠT TRỌNG TRUNG] - Khởi Chạy Nền Tảng Video Tự Động Trên Windows

echo ===============================================================================
echo        🚀 CHƯƠNG TRÌNH KHỞI CHẠY TỰ ĐỘNG - BỂ BẠT TRỌNG TRUNG PLATFORM
echo                     (Hỗ trợ 1-Click trên hệ điều hành Windows)
echo ===============================================================================
echo.

:: 1. KIỂM TRA PYTHON TRÊN WINDOWS
echo [1/5] Đang kiểm tra môi trường Python...
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo [LỖI]: Máy tính của bạn CHƯA CÀI ĐẶT PYTHON hoặc chưa tích chọn 'Add Python to PATH'!
    echo.
    echo Bà con vui lòng tải và cài đặt Python (phiên bản 3.10, 3.11 hoặc 3.12):
    echo 👉 Link tải chính thức: https://www.python.org/downloads/
    echo ⚠️  LƯU Ý QUAN TRỌNG: Khi cài đặt, hãy tích dấu chọn vào ô:
    echo     [x] Add python.exe to PATH
    echo.
    echo Đang tự động mở trình duyệt tải Python cho bạn...
    start https://www.python.org/downloads/
    pause
    exit /b 1
)
python -c "import sys; print(f'   -> Đã tìm thấy Python: {sys.version.split()[0]} (OK)')"

:: 2. KIỂM TRA NODE.JS TRÊN WINDOWS
echo [2/5] Đang kiểm tra môi trường Node.js...
node -v >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo [LỖI]: Máy tính của bạn CHƯA CÀI ĐẶT NODE.JS!
    echo.
    echo Bà con vui lòng tải và cài đặt bản Node.js LTS:
    echo 👉 Link tải chính thức: https://nodejs.org/
    echo.
    echo Đang tự động mở trình duyệt tải Node.js cho bạn...
    start https://nodejs.org/
    pause
    exit /b 1
)
node -e "console.log('   -> Đã tìm thấy Node.js: ' + process.version + ' (OK)')"

:: 3. KIỂM TRA FFMPEG (Cắt ghép video)
echo [3/5] Đang kiểm tra công cụ xử lý video FFmpeg...
set "FFMPEG_FOUND=0"
ffmpeg -version >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set "FFMPEG_FOUND=1"
    echo    -> Đã tìm thấy FFmpeg trong PATH hệ thống (OK)
) else (
    if exist "%~dp0bin\ffmpeg.exe" (
        set "FFMPEG_FOUND=1"
        set "PATH=%~dp0bin;%PATH%"
        echo    -> Đã tìm thấy FFmpeg trong thư mục bin cục bộ (OK)
    )
)

if "%FFMPEG_FOUND%"=="0" (
    echo    [CẢNH BÁO]: Chưa tìm thấy FFmpeg trong máy.
    echo    Đang tự động tải bản FFmpeg Portable cho Windows về thư mục bin...
    if not exist "%~dp0bin" mkdir "%~dp0bin"
    powershell -NoProfile -ExecutionPolicy Bypass -Command ^
        "$ProgressPreference = 'SilentlyContinue'; Write-Host 'Đang tải FFmpeg portable (vui lòng chờ khoảng 1-2 phút)...'; try { Invoke-WebRequest -Uri 'https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip' -OutFile '%~dp0bin\ffmpeg.zip'; Expand-Archive -Path '%~dp0bin\ffmpeg.zip' -DestinationPath '%~dp0bin\temp' -Force; Get-ChildItem -Path '%~dp0bin\temp' -Filter 'ffmpeg.exe' -Recurse | Copy-Item -Destination '%~dp0bin\ffmpeg.exe' -Force; Get-ChildItem -Path '%~dp0bin\temp' -Filter 'ffprobe.exe' -Recurse | Copy-Item -Destination '%~dp0bin\ffprobe.exe' -Force; Remove-Item -Path '%~dp0bin\ffmpeg.zip' -Force; Remove-Item -Path '%~dp0bin\temp' -Recurse -Force; Write-Host 'Tải FFmpeg thành công!' } catch { Write-Host 'Không thể tự động tải FFmpeg. Bạn có thể cài sau qua Winget: winget install Gyan.FFmpeg' }"
    if exist "%~dp0bin\ffmpeg.exe" (
        set "PATH=%~dp0bin;%PATH%"
        echo    -> FFmpeg đã sẵn sàng!
    )
)

:: 4. THIẾT LẬP VÀ CẬP NHẬT BACKEND (DJANGO)
echo [4/5] Đang kiểm tra cấu hình Backend Django...
cd /d "%~dp0api"

if not exist ".env" (
    echo    -> Tạo file cấu hình .env mặc định (Sử dụng SQLite để chạy ngay lập tức)...
    copy .env.example .env >nul
)

if not exist "venv_win\Scripts\activate.bat" (
    echo    -> Khởi tạo môi trường ảo Python (Virtualenv venv_win)...
    python -m venv venv_win
    call venv_win\Scripts\activate.bat
    echo    -> Đang cài đặt các thư viện cần thiết từ requirements.txt (Vui lòng chờ)...
    python -m pip install --upgrade pip --quiet
    pip install -r requirements.txt --quiet
) else (
    call venv_win\Scripts\activate.bat
)

echo    -> Đồng bộ cơ sở dữ liệu SQLite...
python manage.py migrate --verbosity 0

:: Nếu chưa có database hoặc database rỗng, tự động nạp initial_data.json
python -c "from apps.videos.models import VideoRaw; import sys; sys.exit(0 if VideoRaw.objects.count() > 0 else 1)" >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    if exist "initial_data.json" (
        echo    -> Đang nạp 60 clip thô và dữ liệu kịch bản chuẩn SEO vào database...
        python manage.py loaddata initial_data.json --verbosity 0
        echo    -> Đã nạp dữ liệu thành công!
    )
)

:: 5. THIẾT LẬP VÀ CẬP NHẬT FRONTEND (NUXT 3 DASHBOARD)
echo [5/5] Đang kiểm tra cấu hình Frontend Dashboard...
cd /d "%~dp0app\dashboard"

if not exist "node_modules" (
    echo    -> Lần đầu khởi chạy: Đang cài đặt gói thư viện Frontend (node_modules)...
    call npm install
)

:: KHỞI CHẠY 2 TIẾN TRÌNH TRÊN 2 CỬA SỔ CMD ĐỘC LẬP
echo.
echo ===============================================================================
echo                🟢 TẤT CẢ ĐÃ SẴN SÀNG! ĐANG KHỞI CHẠY HỆ THỐNG...
echo ===============================================================================
echo.

:: Tắt các process cũ nếu đang chiếm port 8008 hoặc 3008 để tránh trùng
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8008" ^| findstr "LISTENING"') do taskkill /f /pid %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":3008" ^| findstr "LISTENING"') do taskkill /f /pid %%a >nul 2>&1

:: Khởi chạy Django API Backend port 8008
echo [1] Đang bật Django Backend tại: http://localhost:8008 ...
start "[BEBAT] Django API Backend (Port 8008)" cmd /k "title [BEBAT] Django Backend && cd /d "%~dp0api" && call venv_win\Scripts\activate.bat && python manage.py runserver 0.0.0.0:8008"

:: Khởi chạy Nuxt 3 Frontend Dashboard port 3008
echo [2] Đang bật Nuxt 3 Frontend Dashboard tại: http://localhost:3008 ...
start "[BEBAT] Nuxt 3 Dashboard (Port 3008)" cmd /k "title [BEBAT] Nuxt 3 Frontend && cd /d "%~dp0app\dashboard" && npm run dev"

:: Đợi 4 giây cho server khởi động rồi tự động mở trình duyệt
echo.
echo Đang chờ máy chủ khởi động hoàn tất...
timeout /t 4 /nobreak >nul

echo 🌐 Đang mở giao diện Bể Bạt Trọng Trung trên trình duyệt web của bạn...
start http://localhost:3008

cd /d "%~dp0"
cls
echo ===============================================================================
echo             🎉 HỆ THỐNG BỂ BẠT TRỌNG TRUNG ĐANG CHẠY RẤT MƯỢT MÀ!
echo ===============================================================================
echo.
echo  📍 Bảng điều khiển Web:      http://localhost:3008
echo  📍 Kho Video Nguyên Liệu:    http://localhost:3008/footage
echo  📍 Xưởng Sản Xuất Video:     http://localhost:3008/factory
echo  📍 Hệ thống API Backend:     http://localhost:8008/api/v1/
echo  📍 Trang Quản Trị Admin:     http://localhost:8008/admin/
echo.
echo ===============================================================================
echo  HƯỚNG DẪN ĐIỀU KHIỂN NHANH:
echo    [1] - Mở lại Giao Diện Web Dashboard (http://localhost:3008)
echo    [2] - Mở Kho Video Thành Phẩm & Footage (http://localhost:3008/footage)
echo    [3] - Mở Xưởng Sản Xuất Video (http://localhost:3008/factory)
echo    [4] - Mở Trang Quản Trị Admin Django (http://localhost:8008/admin)
echo    [5] - Tắt toàn bộ hệ thống (Dừng máy chủ sạch sẽ)
echo ===============================================================================
echo.

:MENU_LOOP
set /p USER_CHOICE="👉 Nhập lựa chọn của bạn (1-5) rồi nhấn Enter: "

if "%USER_CHOICE%"=="1" (
    start http://localhost:3008
    goto MENU_LOOP
)
if "%USER_CHOICE%"=="2" (
    start http://localhost:3008/footage
    goto MENU_LOOP
)
if "%USER_CHOICE%"=="3" (
    start http://localhost:3008/factory
    goto MENU_LOOP
)
if "%USER_CHOICE%"=="4" (
    start http://localhost:8008/admin
    goto MENU_LOOP
)
if "%USER_CHOICE%"=="5" (
    goto SHUTDOWN
)

echo Lựa chọn không hợp lệ, vui lòng nhập từ 1 đến 5.
goto MENU_LOOP

:SHUTDOWN
echo.
echo 🛑 Đang tắt toàn bộ máy chủ Django và Nuxt Dashboard...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8008" ^| findstr "LISTENING"') do taskkill /f /pid %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":3008" ^| findstr "LISTENING"') do taskkill /f /pid %%a >nul 2>&1
echo ✅ Đã tắt hệ thống an toàn! Hẹn gặp lại sếp!
timeout /t 2 >nul
exit /b 0
