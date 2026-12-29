@echo off
set "F=%~dp0web3d\dist\Manjing3D.html"
if not exist "%F%" (echo Berkas game belum ada. Jalankan: cd web3d, npm install, node build.mjs & pause & exit /b 1)
set "U=file:///%F:\=/%"
start "" msedge --app="%U%" --start-maximized 2>nul || start "" "%F%"
