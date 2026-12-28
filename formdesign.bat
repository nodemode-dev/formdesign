@echo off
setlocal
if not defined FORMDESIGN_CWD set "FORMDESIGN_CWD=%CD%"
cd /d "%~dp0"
set "CMD=%~1"
set "ARG=%~2"
if "%CMD%"=="" set "CMD=boot"
if /i "%CMD%"=="boot" ( call setup\boot_all.bat & goto :eof )
if /i "%CMD%"=="dev" ( call setup\boot_all.bat & goto :eof )
if /i "%CMD%"=="install" ( call setup\install_all.bat %ARG% & goto :eof )
if /i "%CMD%"=="install-core" ( call setup\install_core.bat & goto :eof )
if /i "%CMD%"=="install-fonts" ( call setup\install_fonts.bat & goto :eof )
if /i "%CMD%"=="install-link" ( call setup\install_link.bat %ARG% & goto :eof )
if /i "%CMD%"=="install-desktop" ( call setup\install_desktop.bat & goto :eof )
if /i "%CMD%"=="backend" ( call setup\boot_backend.bat & goto :eof )
if /i "%CMD%"=="frontend" ( call setup\boot_frontend.bat & goto :eof )
if /i "%CMD%"=="build" ( call setup\build_frontend.bat & goto :eof )
if /i "%CMD%"=="serve" ( call setup\serve.bat & goto :eof )
if /i "%CMD%"=="freeze" ( call setup\freeze_backend.bat & goto :eof )
if /i "%CMD%"=="desktop" (
  if /i "%ARG%"=="build" ( call setup\desktop_build.bat %3 %4 ) else ( call setup\desktop_dev.bat %3 %4 )
  goto :eof
)
if /i "%CMD%"=="make" ( call setup\cli.bat %* & goto :eof )
if /i "%CMD%"=="templates" ( call setup\cli.bat %* & goto :eof )
if /i "%CMD%"=="export" ( call setup\cli.bat %* & goto :eof )
if /i "%CMD%"=="cmd" ( call setup\cli.bat %* & goto :eof )
if /i "%CMD%"=="commands" ( call setup\cli.bat %* & goto :eof )
if /i "%CMD%"=="tools" ( call setup\cli.bat %* & goto :eof )
if /i "%CMD%"=="actions" ( call setup\cli.bat %* & goto :eof )
if /i "%CMD%"=="tool" ( call setup\cli.bat %* & goto :eof )
if /i "%CMD%"=="cli" ( call setup\cli.bat %* & goto :eof )
if /i "%CMD% %ARG%"=="run mcp" ( if /i "%~3"=="--check" ( goto :mcpcheck ) else ( python setup\mcp_stdio.py %3 & goto :eof ) )
if /i "%CMD% %ARG%"=="mcp --check" goto :mcpcheck
if /i "%CMD%"=="mcp" ( python setup\mcp_stdio.py %2 & goto :eof )
if /i "%CMD%"=="mcpb" (
  if /i not "%ARG%"=="build" ( python setup\mcpb.py --check ) else if "%~3"=="" ( python setup\mcpb.py --build . ) else ( python setup\mcpb.py --build "%~3" )
  goto :eof
)
if /i "%CMD%"=="claude" ( python setup\claude_launch.py %2 %3 %4 %5 %6 & goto :eof )
if /i "%CMD%"=="build-app" ( call build_app.bat %2 %3 & goto :eof )
if /i "%CMD%"=="agents" (
  if exist backend\venv\Scripts\python.exe ( backend\venv\Scripts\python.exe setup\agents.py %2 %3 %4 %5 ) else ( python setup\agents.py %2 %3 %4 %5 )
  goto :eof
)
if /i "%CMD%"=="doctor" ( call setup\doctor.bat & goto :eof )
if /i "%CMD%"=="counts" ( call setup\counts.bat %ARG% & goto :eof )
if /i "%CMD%"=="clean" ( call setup\clean.bat %ARG% & goto :eof )
if /i "%CMD%"=="help" ( call :usage & exit /b 0 )
echo [formdesign] unknown command: %CMD%
call :usage
exit /b 2
:mcpcheck
set "PY=python"
if exist backend\venv\Scripts\python.exe set "PY=backend\venv\Scripts\python.exe"
"%PY%" backend\formdesign_engine.py run mcp --check
exit /b %errorlevel%
:usage
echo formdesign.bat [command]
echo   boot ^| install [--lite] ^| install-core ^| install-fonts ^| install-link ^| install-desktop ^| backend ^| frontend
echo   build ^| serve ^| freeze ^| desktop dev ^| desktop build ^| make ^| export ^| templates ^| cmd ^| commands ^| actions ^| tools ^| tool ^| run mcp [--attach] [--check] ^| mcp ^| mcpb check^|build DIR ^| claude ^| agents ^| build-app
echo   doctor ^| counts ^| clean [--all] ^| help
exit /b 0
