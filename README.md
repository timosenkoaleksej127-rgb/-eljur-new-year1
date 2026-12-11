# Мой Элжур — новогодний Liquid Glass

Flask-приложение для просмотра расписания, домашних заданий и оценок через Eljur API.

## Деплой на Render

1. Открой https://dashboard.render.com/ и войди в аккаунт.
2. Нажми **New → Blueprint** и подключи GitHub, если потребуется.
3. Выбери репозиторий `timosenkoaleksej127-rgb/-eljur-new-year1` и ветку `main`.
4. Render прочитает `render.yaml`. Проверь настройки сервиса и подтверди создание. Если Blueprint недоступен, создай Web Service вручную с параметрами ниже.
5. Проверь параметры:
   - Runtime: **Python 3**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
   - Instance Type: **Free**
6. В Environment добавь:
   - `ELJUR_DEVKEY` — ключ Eljur API
   - `ELJUR_VENDOR` — vendor Eljur API
   - `ELJUR_DOMAIN` — поддомен школы (часть до `.eljur.ru`)
   - `SECRET_KEY` — случайная секретная строка
7. Нажми Deploy. После успешного запуска Render покажет адрес сайта.

**Не публикуй ключи API, SECRET_KEY, пароль или другие секреты в GitHub и чатах.** Вводи их только в настройках переменных окружения хостинга. Если у тебя нет ключей DEVKEY/VENDOR, их нужно получить у администратора/ответственного за Eljur API; обычный ученический логин не заменяет эти параметры.

## Локальный запуск

```bash
pip install -r requirements.txt
export ELJUR_DEVKEY="..."
export ELJUR_VENDOR="..."
export ELJUR_DOMAIN="school"
export SECRET_KEY="long-random-secret"
python app.py
```

Открой http://localhost:5000.

## Ограничения бесплатного тарифа

Бесплатные экземпляры могут засыпать при отсутствии запросов, поэтому первый запуск после простоя бывает медленнее. Условия бесплатного тарифа могут меняться — проверь их в панели хостинга.
