@echo off
chcp 65001 >nul
echo 探测 DeepSeek 平台内部 API 地址
echo ================================
echo.
echo 请先准备好 userToken:
echo 1. 浏览器打开 https://platform.deepseek.com 并登录
echo 2. 按 F12 → Application → Local Storage
echo 3. 找到 userToken, 复制它的值
echo.
pause
"C:\Users\Neomie Schmidt\AppData\Local\Programs\Python\Python312\python.exe" "%~dp0find_usage_api.py"
pause
