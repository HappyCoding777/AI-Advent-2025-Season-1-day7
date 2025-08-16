@echo off
echo Устанавливаю переменную окружения DEEPSEEK_API_KEY...
set DEEPSEEK_API_KEY=KEY_HERE

echo.
echo Переменная окружения установлена: %DEEPSEEK_API_KEY%
echo.

echo Запускаю клиент...
python client.py

echo.
echo Клиент завершен. Нажмите любую клавишу для выхода...
pause >nul
