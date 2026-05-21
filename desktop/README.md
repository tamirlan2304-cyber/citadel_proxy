# Proxy Desktop

Простое десктопное приложение для подключения к прокси по ключу активации.

## Запуск

Установите зависимости в виртуальное окружение проекта:

```powershell
cd C:\Users\galee\PycharmProjects\proxy_server
Scripts\python.exe -m pip install -r desktop\requirements.txt
```

Запустите приложение:

```powershell
Scripts\python.exe desktop\main.py
```

Перед запуском приложения должны работать backend, PostgreSQL и Redis.

## Настройка backend URL

По умолчанию приложение обращается к:

```text
http://127.0.0.1:8000/api
```

Если backend запущен на другом адресе, укажите переменную окружения:

```powershell
$env:PROXY_DESKTOP_API_BASE_URL = "http://127.0.0.1:8000/api"
Scripts\python.exe desktop\main.py
```
