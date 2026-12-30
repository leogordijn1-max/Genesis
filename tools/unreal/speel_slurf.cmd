@echo off
rem Start de speelbare slurf in Unreal. Toetsen staan in beeld en in tools\unreal\slurf_speel.py. Sluit eerst een open Unreal-editor als het beeld hapert.
for /f "delims=" %%p in ('dir /b /s "C:\Program Files\Blender Foundation\python.exe" 2^>nul') do set PY=%%p
"%PY%" "%~dp0slurflab.py" speel
if errorlevel 1 pause
