@echo off
echo ========================================
echo OPENING HR MANAGEMENT DASHBOARD
echo ========================================
echo.

echo Clearing browser cache...
echo Please do this manually:
echo 1. Open browser: http://localhost:8069
echo 2. Press Ctrl+Shift+Delete
echo 3. Clear cached images and files
echo 4. OR Press Ctrl+Shift+R (hard refresh)
echo.

echo Login credentials:
echo Username: admin
echo Password: admin
echo.

echo Navigate to: HR Management -^> Dashboard
echo.

echo The dashboard should show:
echo - 25 Total Employees
echo - 23 Active Employees  
echo - 9 Departments
echo - 11 Approved Leaves
echo - 1 Attendance Record
echo - 302.91 Hours
echo.

start http://localhost:8069

echo.
echo Press any key to close...
pause
