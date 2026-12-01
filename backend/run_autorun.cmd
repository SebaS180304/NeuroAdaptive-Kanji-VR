@echo off
rem Opens autorun in its own PowerShell window with QuickEdit off, so a click cannot freeze it (D-F6-348 (1)).
rem   run_autorun.cmd        -> autorun
rem   run_autorun.cmd test   -> 60 s click test: click and drag inside the window; it reports the longest gap
start "autorun" powershell -NoExit -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_autorun.ps1" %*
