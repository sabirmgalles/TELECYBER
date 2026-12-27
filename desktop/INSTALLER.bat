@echo off
cd /d "%~dp0"
set "PYW="
for /f "delims=" %%i in ('where pythonw 2^>nul') do if not defined PYW set "PYW=%%i"
if not defined PYW (echo Installez Python depuis python.org ^(cochez "Add to PATH"^) & pause & exit /b 1)
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\TeleCyber.lnk');$s.TargetPath=$env:PYW;$s.Arguments=[char]34+(Join-Path $PWD 'server.py')+[char]34;$s.WorkingDirectory=$PWD.Path;$s.IconLocation=(Join-Path $PWD 'icon.ico');$s.Save()"
echo Raccourci TeleCyber cree sur le Bureau.
pause
