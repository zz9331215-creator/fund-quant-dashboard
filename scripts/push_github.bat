@echo off
chcp 65001 >nul
cd /d D:\fund-quant-dashboard

echo Checking GitHub CLI login...
gh auth status >nul 2>&1
if errorlevel 1 (
  echo.
  echo GitHub CLI not logged in. Run:
  echo   gh auth login
  echo Then run this script again.
  echo.
  pause
  exit /b 1
)

echo Creating GitHub repo and pushing...
gh repo create fund-quant-dashboard --private --source=. --remote=origin --push
if errorlevel 1 (
  echo.
  echo If repo already exists, try:
  echo   git push -u origin main
  pause
  exit /b 1
)

echo.
echo Done: https://github.com/zz9331215-creator/fund-quant-dashboard
pause
