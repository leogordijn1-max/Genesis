@echo off
rem Start de lopende mammoet in Unreal. Toetsen staan in beeld en in tools\unreal\loop_speel.py. Sluit eerst een open Unreal-editor als het beeld hapert.
for /f "delims=" %%p in ('dir /b /s "C:\Program Files\Blender Foundation\python.exe" 2^>nul') do set PY=%%p
"%PY%" "%~dp0looplab.py" speel
if errorlevel 1 pause
