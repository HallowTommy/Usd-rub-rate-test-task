# Usd-rub-rate test task

Небольшой Django-сервис, который по запросу  
`GET /get-current-usd/` возвращает:

- актуальный курс **USD → RUB** (с внешнего API ЦБ РФ);
- список **10 последних запросов** курсов из БД.

Между обращениями к внешнему API выдерживается пауза **не менее 10 секунд**:  
если запросов к нашему эндпоинту много, сервис отдаёт кэшированный курс,  
а к внешнему API ходит не чаще, чем раз в 10 секунд.

---

## Стек

- Python 3.11
- Django 5.x
- SQLite (по умолчанию)
- `requests` — HTTP-клиент  
Внешний источник курса: `https://www.cbr-xml-daily.ru/daily_json.js`

---

## Установка и запуск

```bash
git clone <url_репозитория>
cd Usd-rub-rate-test-task

python -m venv venv
# Windows:
venv\Scripts\activate
# Linux / macOS:
source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver

Сервис будет доступен по адресу:
http://127.0.0.1:8000/get-current-usd/