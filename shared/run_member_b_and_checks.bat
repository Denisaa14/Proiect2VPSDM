@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -m venv .venv
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m pip install -r member_b\requirements.txt
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe member_b\table_extractor.py
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe member_b\table_extractor.py --baseline
if errorlevel 1 exit /b 1
copy /Y member_b\output\tmr_datasheet_rev0.9_draft.json results\student_b_tmr.json >nul
.venv\Scripts\python.exe member_b\evaluate.py
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m src.scorer
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m pytest -q
