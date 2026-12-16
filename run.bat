@echo off
setlocal
pushd "%~dp0" || exit /b 1
call npm ci --ignore-scripts
if errorlevel 1 goto failed
call npm run build
if errorlevel 1 goto failed
start "" "%CD%\Module_18.html"
popd
exit /b 0

:failed
popd
exit /b 1
