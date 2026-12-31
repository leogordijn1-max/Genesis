@echo off
rem Start de levende mammoet in Unreal. Toetsen staan in beeld (H haalt alle tekst weg) en in tools\unreal\leef_speel.py. Sluit eerst een open Unreal-editor als het beeld hapert.
for /f "delims=" %%p in ('dir /b /s "C:\Program Files\Blender Foundation\python.exe" 2^>nul') do set PY=%%p
"%PY%" "%~dp0looplab.py" speel_genesis
if errorlevel 1 pause
