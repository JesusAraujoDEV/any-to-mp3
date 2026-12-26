@echo off
REM Lanza el menu interactivo para elegir que audio transcribir.
REM %~dp0 = carpeta de este .cmd, asi funciona desde cualquier cwd o con doble-clic.
python "%~dp0transcribir_menu.py" %*
