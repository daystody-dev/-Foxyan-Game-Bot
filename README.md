# Foxyan Game Bot

Telegram-бот с игровым питомцем-лисичкой. Проект использует Python, aiogram 3 и PostgreSQL.

## Подготовка

1. Установите Python 3.10+ и PostgreSQL.
2. Создайте виртуальное окружение и установите зависимости:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
   pip install -r requirements.txt
   ```

3. Создайте базу данных и экспортируйте настройки. Используйте **новый**, не опубликованный ранее токен бота и пароль БД:

   ```bash
   export FOXYAN_BOT_TOKEN='...'
   export FOXYAN_DB_PASSWORD='...'
   export FOXYAN_DB_HOST='localhost'  # необязательно
   export FOXYAN_DB_PORT='5432'       # необязательно
   export FOXYAN_DB_NAME='postgres'   # необязательно
   export FOXYAN_DB_USER='postgres'   # необязательно
   ```

   Для PowerShell используйте `$env:FOXYAN_BOT_TOKEN="..."` и аналогичные переменные.

4. Запускайте из каталога `foxyan`, так как существующие модули используют импорты относительно этого каталога:

   ```bash
   cd foxyan
   python main.py
   ```

При запуске `database/db.py` создаёт таблицы и добавляет некоторые отсутствующие столбцы в существующие таблицы. Перед запуском на важной базе сделайте резервную копию. В текущем коде ещё есть старые запросы/колонки, поэтому сначала проверяйте на отдельной тестовой базе.

## Тесты

Из корня репозитория:

```bash
python -m unittest discover -s tests -v
```

Тесты игровых правил не требуют Telegram-токена или PostgreSQL. Полный интеграционный запуск требует настроенной БД и переменных окружения.
