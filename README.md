# Proxy Server

Сервис прокси-доступа с веб-регистрацией, отправкой activation key на email, личным кабинетом и desktop-приложением для подключения к свободной виртуальной машине.

## Стек

- Backend: FastAPI, SQLAlchemy Async, PostgreSQL
- Async tasks: Celery, Redis
- WebSocket: FastAPI WebSocket
- Frontend: Vue 3, Vuetify, Vite
- Desktop: Python, Tkinter, websocket-client
- Docker: backend, celery worker, postgres, redis, frontend, mailpit

## Возможности

- регистрация пользователя по email и паролю;
- генерация одноразового activation key;
- асинхронная отправка ключа через Celery;
- вход в личный кабинет;
- обновление ключа;
- смена пароля;
- выдача свободной виртуальной машины по ключу;
- освобождение виртуальной машины при отключении;
- live-статус подключения через WebSocket;
- Swagger-документация API.

## Структура проекта

```text
proxy_server/
  backend/          FastAPI backend
  frontend/         Vue 3 + Vuetify frontend
  desktop/          Tkinter desktop app
  docker-compose.yml
  .env.example
```

## Быстрый запуск через Docker

Скопируйте пример переменных окружения:

```powershell
copy .env.example .env
```

Запустите проект:

```powershell
docker compose up --build -d
```

После запуска будут доступны:

```text
Frontend: http://127.0.0.1:5173
Register: http://127.0.0.1:5173/register
Login:    http://127.0.0.1:5173/login
Backend:  http://127.0.0.1:8000
Swagger:  http://127.0.0.1:8000/docs
Mailpit:  http://127.0.0.1:8025
```

PostgreSQL и Redis работают внутри Docker-сети и не пробрасываются наружу, чтобы не конфликтовать с локальными сервисами.

## Как проверить основной сценарий

1. Откройте `http://127.0.0.1:5173/register`.
2. Зарегистрируйте пользователя с любым email, например `test@example.com`.
3. Откройте Mailpit: `http://127.0.0.1:8025`.
4. Найдите письмо и скопируйте activation key.
5. Запустите desktop-приложение.
6. Вставьте ключ и нажмите `Подключиться`.

При первом запуске backend автоматически создает таблицы и добавляет тестовые виртуальные машины `proxy-1`, `proxy-2`, `proxy-3`, если их еще нет.

## Запуск desktop-приложения

Desktop-приложение запускается отдельно на компьютере пользователя. Перед этим backend должен быть доступен на `http://127.0.0.1:8000`.

Создайте виртуальное окружение для desktop, если его еще нет:

```powershell
python -m venv .venv
```

Установите зависимости:

```powershell
.\.venv\Scripts\python.exe -m pip install -r desktop\requirements.txt
```

Запустите приложение:

```powershell
.\.venv\Scripts\python.exe desktop\main.py
```

Если вы запускаете desktop из уже существующего окружения проекта, можно использовать:

```powershell
Scripts\python.exe desktop\main.py
```

Если backend запущен на другом адресе:

```powershell
$env:PROXY_DESKTOP_API_BASE_URL = "http://127.0.0.1:8000/api"
.\.venv\Scripts\python.exe desktop\main.py
```

## Email

По умолчанию Docker-запуск использует Mailpit. Это локальный SMTP-сервер для разработки: backend и Celery реально отправляют письмо через SMTP, но письмо попадает не во внешнюю почту, а в веб-интерфейс Mailpit.

Mailpit UI:

```text
http://127.0.0.1:8025
```

Для реальной отправки через Яндекс Почту или другой SMTP-сервис измените `.env`:

```env
PROXY_SMTP_HOST=smtp.yandex.com
PROXY_SMTP_PORT=465
PROXY_SMTP_USERNAME=your_email@yandex.ru
PROXY_SMTP_PASSWORD=your_app_password
PROXY_SMTP_FROM_EMAIL=your_email@yandex.ru
PROXY_SMTP_USE_TLS=false
PROXY_SMTP_USE_SSL=true
```

После изменения `.env` перезапустите сервисы:

```powershell
docker compose up --build -d
```

## Полезные команды Docker

Посмотреть запущенные контейнеры:

```powershell
docker compose ps
```

Посмотреть логи backend:

```powershell
docker compose logs -f backend
```

Посмотреть логи Celery:

```powershell
docker compose logs -f celery
```

Открыть PostgreSQL:

```powershell
docker compose exec postgres psql -U postgres -d proxy_server
```

Остановить проект:

```powershell
docker compose down
```

Полностью удалить контейнеры и данные БД:

```powershell
docker compose down -v
```

## Локальный запуск без Docker

Создайте `backend/.env` из примера:

```powershell
copy backend\.env.example backend\.env
```

Запустите PostgreSQL и Redis локально или через Docker, затем создайте таблицы и тестовые виртуальные машины:

```powershell
cd backend
..\Scripts\python.exe -m app.db.create_tables
..\Scripts\python.exe -m app.db.seed
```

Backend:

```powershell
..\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Celery:

```powershell
..\Scripts\celery.exe -A app.tasks.celery_app.celery_app worker --loglevel=info --pool=solo
```

Frontend:

```powershell
cd ..\frontend
npm.cmd install
npm.cmd run dev -- --port 5173
```

## Основные API endpoints

```text
POST /api/auth/register
POST /api/auth/login
GET  /api/users/me
POST /api/users/me/activation-key
POST /api/users/me/change-password
GET  /api/virtual-machines
POST /api/connections/activate-key
POST /api/connections/disconnect
WS   /api/ws/connection-status/{user_id}
```

Полная документация доступна в Swagger:

```text
http://127.0.0.1:8000/docs
```
