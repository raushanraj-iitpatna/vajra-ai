@echo off
cd /d C:\vajra-ai
if not exist reports mkdir reports
"C:\Users\Raush\AppData\Local\Programs\Python\Python315\python.exe" run_all.py >> reports\auto_scan.log 2>&1