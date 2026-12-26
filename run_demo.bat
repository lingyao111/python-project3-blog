@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv || python -m venv .venv || goto fail
)
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip install -r requirements.txt || goto fail
"%PY%" manage.py migrate || goto fail
"%PY%" manage.py setup_demo --with-posts || goto fail
echo Local blog: http://127.0.0.1:8000/
echo Keep this window open. Press Ctrl+C to stop.
"%PY%" manage.py runserver
exit /b
:fail
echo Check Python 3.12 and your Internet connection. See README.md.
pause
exit /b 1
