@echo off
chcp 65001 >nul
echo DeepSeek Widget - Debug Mode
echo =============================
echo.
echo Checking crash log...
set "log=%USERPROFILE%\.deepseek-widget\crash.log"
if exist "%log%" (
    echo ---- Recent crash log ----
    type "%log%"
    echo.
    echo ---- End of log ----
) else (
    echo No crash log found.
)
echo.
echo Attempting to run widget...
"%~dp0dist\DeepSeekWidget.exe"
echo.
echo Widget exited with code: %ERRORLEVEL%
echo.
pause
