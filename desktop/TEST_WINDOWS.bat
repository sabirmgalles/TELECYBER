@echo off
cd /d "%~dp0"
(where pythonw
python --version
python -m unittest test_app.T
powershell -NoProfile -Command "Test-Path ([Environment]::GetFolderPath('Desktop')+'\TeleCyber.lnk')") > diag.txt 2>&1
notepad diag.txt
