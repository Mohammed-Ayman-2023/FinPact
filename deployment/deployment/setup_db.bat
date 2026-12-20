@echo off
REM Creates the FinPact database, all tables and the demo data.
REM Usage (from the project root): deployment\setup_db.bat [mysql_user]
set USER=%1
if "%USER%"=="" set USER=root
mysql -u %USER% -p < src\database\schema.sql || exit /b 1
mysql -u %USER% -p < src\database\seed.sql || exit /b 1
echo FinPact database ready.
