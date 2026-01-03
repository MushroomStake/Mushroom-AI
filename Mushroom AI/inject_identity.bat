@echo off
call .venv\Scripts\activate
python training/inject_identity.py
pause
