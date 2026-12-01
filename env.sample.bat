@echo off
chcp 65001
rem Sets the environment variables the scripts need. The path below is the one used by the one-click installer
rem If you set up the environment with conda, change it to: %~dp0.conda\pythonw.exe
set PYTHON=%~dp0.venv\Scripts\pythonw.exe
rem pythonw runs without showing a console window
