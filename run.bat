@echo off
REM Medical Image Annotator - Windows Launch Script
REM 医学影像标注工具 - Windows 启动脚本

echo.
echo ================================
echo Medical Image Annotator
echo 医学影像标注工具
echo ================================
echo.

cd /d "%~dp0"

REM Check if venv exists
if not exist "venv\Scripts\python.exe" (
    echo Error: Virtual environment not found.
    echo 错误: 虚拟环境未找到。
    echo.
    echo Please run setup first:
    echo 请先运行以下命令进行设置:
    echo.
    echo   python -m venv venv
    echo   venv\Scripts\pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

echo Starting application...
echo 启动应用...
echo.

REM Activate venv and run
call venv\Scripts\activate.bat
python main.py

pause
