@echo off
rem PUSHER-ZENODO-V25 — lanceur 1-clic (Windows)
rem Depose la version 25 du concept Zenodo 10.5281/zenodo.25227975 :
rem newversion -> upload -> metadonnees -> PUBLISH -> verification md5.
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
    py -3 pousseur_zenodo.py %*
    goto :fin
)
where python >nul 2>nul
if not errorlevel 1 (
    python pousseur_zenodo.py %*
    goto :fin
)
echo Python 3 introuvable. Installez-le depuis https://www.python.org/downloads/
:fin
echo.
pause
