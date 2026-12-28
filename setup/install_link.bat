@echo off
setlocal
cd /d "%~dp0.."
if exist backend\venv\Scripts\python.exe ( backend\venv\Scripts\python.exe setup\formlink.py %* ) else ( python setup\formlink.py %* )
