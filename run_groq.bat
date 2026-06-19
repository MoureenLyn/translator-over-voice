@echo off
call "C:\Users\flyji\Documents\_shared\secrets.bat"
venv\Scripts\python main.py --chunk 3 %*
pause
