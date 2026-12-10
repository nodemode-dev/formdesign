@echo off
setlocal
cd /d "%~dp0.."
if not defined FORMDESIGN_WINDOW_URL set "FORMDESIGN_WINDOW_URL=http://localhost:5196"
start "FormDesign engine" cmd /k "cd /d %cd%\backend && boot_backend.bat"
start "FormDesign frontend" cmd /k "cd /d %cd%\frontend && boot_frontend.bat"
echo [formdesign] open the window at the address the engine window prints (formdesign window: open ...); engine http://127.0.0.1:8196
