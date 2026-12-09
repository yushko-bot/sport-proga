# Локальная проверка

Только если готовые инструменты разрешены. Python 3, без pip. Компиляция вручную, например `g++ -std=c++17 -O2 -Wall solution.cpp -o solution` (проверить версию на месте). На Windows имя solution.exe. Команды задаются как JSON-массивы аргументов, без shell; пример ниже для Linux, на Windows заменить ./solution на ./solution.exe и python3 на python при необходимости.

```
python3 tools/check.py sample --sol '["./solution"]' --input input.txt --expected expected.txt
python3 tools/check.py stress --sol '["./solution"]' --oracle '["python3","brute.py"]' --gen '["python3","gen.py"]' --count 100 --seed 42
```

Генератор получает seed последним аргументом, выводит один валидный вход. Oracle и решение получают вход через stdin. Сравнение по токенам, только для задач с однозначным ответом без специальных допусков. При несовпадении выводит вход, seed, ожидаемый/фактический результат; сохраняет failing.in. Таймаут на каждый процесс 2 секунды по умолчанию, настройте --timeout. Локальный PASS не означает AC. Не запускать непроверенный код; runner не sandbox. Проверка не имитирует лимиты judge. На Windows синтаксис цитирования зависит от оболочки; JSON передавать как один аргумент.
