@echo off
chcp 65001 >nul
title EduRAG - 课程智能问答助手

cd /d "%~dp0"

echo.
echo ╔══════════════════════════════════════════════╗
echo ║     🎓 EduRAG v2.0 — 课程智能问答助手        ║
echo ║  方向三：个性化学习与知识管理Agent            ║
echo ╚══════════════════════════════════════════════╝
echo.
echo 🔄 正在启动服务...

call venv\Scripts\activate.bat
python run.py

pause
