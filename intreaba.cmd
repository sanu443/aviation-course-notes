@echo off
rem Copilot CLI in the course folder only; the parent folder (app source, its AGENTS.md) stays hidden from it.
setlocal
set "GIT_CEILING_DIRECTORIES=%~dp0."
cd /d "%~dp0cunostinte"
copilot %*
