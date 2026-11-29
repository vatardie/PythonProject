# ХВОСТ.

Figma: https://www.figma.com/design/3yHbCf1bI8VokZS4fodz3n/Untitled?node-id=0-1

## Запуск

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed
python manage.py runserver
```

Сайт: http://127.0.0.1:8000/  
Админка: http://127.0.0.1:8000/admin/ — доступ через `python manage.py createsuperuser`.
