# Modern Calculator

Современный настольный калькулятор на Python с интерфейсом CustomTkinter.

## Возможности
- Сложение, вычитание, умножение и деление.
- Проценты, смена знака, очистка и удаление символа.
- Управление мышью и клавиатурой.
- Современный светлый интерфейс с аккуратными скруглёнными кнопками.

## Установка и запуск

Установи Python 3.10 или новее, затем в терминале папки проекта выполни:

```bash
python -m pip install -r requirements.txt
python app.py
```

На Windows можно использовать `py` вместо `python`.

## Сборка EXE (необязательно)

```bash
python -m pip install pyinstaller
pyinstaller --onefile --windowed --name Calculator app.py
```

Готовый файл появится в папке `dist`.

## Файлы
- `app.py` — код приложения.
- `requirements.txt` — необходимые библиотеки.
- `README.md` — инструкция.
- `.gitignore` — исключения Git.
- `LICENSE` — MIT.

## Лицензия
MIT.
