@echo off
rem Abre la app de escritorio (arrastra archivos -> MP3). Doble clic para usar.
start "" "%~dp0node_modules\electron\dist\electron.exe" "%~dp0app"
