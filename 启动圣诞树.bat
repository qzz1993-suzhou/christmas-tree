@echo off
chcp 65001 >nul
title 豪华圣诞树 - 本地服务器
cd /d "%~dp0"

echo ==============================================
echo   本机身份：%COMPUTERNAME%  目录：%CD%
echo ==============================================
echo.

where node >nul 2>nul
if errorlevel 1 (
  echo [错误] 这台电脑没装 Node.js，请先装 node 后再双击本文件。
  pause
  exit /b 1
)

rem 如果 8080 已经在跑（上次没关），先别重复启动
netstat -ano | findstr LISTENING | findstr :8080 >nul
if not errorlevel 1 (
  echo [提示] 8080 端口已经在运行，直接打开浏览器就行，不用重复启动。
  timeout /t 2 >nul
) else (
  start "" http://localhost:8080/
  rem 前台运行：关掉这个黑窗口就停止服务
  node server.js
)

echo.
echo 服务已结束。按任意键关闭。
pause >nul
