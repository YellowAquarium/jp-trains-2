@echo off
chcp 65001 >nul
title Bake the trains
pushd "%~dp0" || goto folder
if not exist "bake.py" goto folder
if exist "python\ready.txt" goto run

echo First start: this fetches Python and three packages into the folder "python" beside this file.
echo About 70 MB, once. Nothing is installed on the computer itself.
echo.
if not exist "python" mkdir "python"
if not exist "python" goto denied
echo   Fetching Python (11 MB) ...
curl.exe -L --fail --silent --show-error --retry 3 -o "python\python.zip" "https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip" || goto net
tar.exe -xf "python\python.zip" -C "python" || goto net
del "python\python.zip"
"python\python.exe" first_run.py || goto end

:run
"python\python.exe" bake.py --open %*
goto end

:folder
echo This file has to stay in its folder, next to bake.py.
echo If you opened it inside a .zip file: extract the whole .zip first, then start it from the extracted folder.
goto end
:denied
echo Windows doesn't let this tool write in its own folder.
echo Move the project to a place of your own, such as Documents, and start again.
goto end
:net
echo.
echo Python could not be fetched. Check that the internet works, and start again.

:end
echo.
echo You can close this window.
pause >nul
