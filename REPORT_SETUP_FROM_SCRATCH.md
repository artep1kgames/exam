# Отчёт: создание проекта с нуля (Django)

Проект: **портал клининговых услуг «Мой Не Сам»**  
Цель отчёта: показать, **как развернуть такой Django‑проект с нуля**, какие **консольные команды** выполнять, **когда/почему**, и какие **настройки** менять.

Путь проекта (пример): `/home/roman/Projects/web/de_exam_django_portal`

---

## 0) Требования

- Python 3.x (в проекте используется виртуальное окружение `.venv`)
- ОС: Linux
- Пакеты: `Django`, `python-dotenv`

---

## 1) Создание папки проекта и виртуального окружения

Выполнять в любой директории, где хотите хранить проект.

```bash
mkdir -p de_exam_django_portal
cd de_exam_django_portal

python3 -m venv .venv
source .venv/bin/activate
```

- Зачем: изоляция зависимостей. Все команды `python manage.py ...` должны выполняться **тем Python**, где установлен Django (обычно это `.venv/bin/python`).

---

## 2) Установка зависимостей

Выполнять **внутри активированного** `.venv`.

```bash
python -m pip install --upgrade pip
python -m pip install "Django>=5.2" python-dotenv
```

- `Django`: сам framework.
- `python-dotenv`: удобная загрузка переменных окружения из `.env` в `settings.py`.

---

## 3) Создание Django‑проекта и приложения

Выполнять в корне директории проекта (там, где будет `manage.py`).

```bash
django-admin startproject config .
python manage.py startapp portal
```

Что появится:
- `manage.py` (в корне)
- `config/` (настройки проекта: `settings.py`, `urls.py`, `wsgi.py`, `asgi.py`)
- `portal/` (приложение: модели, формы, представления, URL’ы)

Почему `startproject config .`:
- точка `.` означает “создавать файлы в текущей папке”, чтобы не было лишней вложенности (`de_exam_django_portal/de_exam_django_portal/...`).

---

## 4) Настройки Django (что и где менять)

Файл: `config/settings.py`.

### 4.1 Подключить приложение `portal`

Добавить в `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "portal.apps.PortalConfig",
]
```

Зачем: чтобы Django “видел” модели/шаблоны/сигналы/админку приложения.

### 4.2 Подключить `.env` и вынести ключевые настройки

Добавить импорты и загрузку `.env`:

```python
from pathlib import Path
from dotenv import load_dotenv
import os

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
```

Использовать переменные окружения:

```python
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "django-insecure-dev-only-change-me")
DEBUG = os.getenv("DJANGO_DEBUG", "1") == "1"

ALLOWED_HOSTS = [h for h in os.getenv("DJANGO_ALLOWED_HOSTS", "").split(",") if h] or [
    "127.0.0.1",
    "localhost",
]
```

Зачем:
- проще переносить проект между ПК/площадками;
- не хранить “боевые” секреты в коде.

### 4.3 Шаблоны и статика

Шаблоны в общей папке `templates/`:

```python
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]
```

Статика (для локальной разработки) в `static/`:

```python
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
```

### 4.4 Локализация

```python
LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Europe/Moscow"
USE_I18N = True
USE_TZ = True
```

---

## 5) Корневые маршруты (ВАЖНО для `/admin/requests/`)

Файл: `config/urls.py`.

Подключить URL’ы приложения и админку:

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("", include("portal.urls")),
    path("admin/", admin.site.urls),
]
```

Почему такой порядок:
- в приложении есть “своя админ‑страница” заявок по адресу **`/admin/requests/`**;
- если поставить `path("admin/", admin.site.urls)` выше, то Django‑admin перехватит `/admin/requests/` и отдаст 404.

---

## 6) URL’ы приложения `portal`

Файл: `portal/urls.py`.

```python
from django.urls import path
from . import views

app_name = "portal"

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", views.sign_in, name="login"),
    path("logout/", views.sign_out, name="logout"),
    path("requests/", views.requests_list, name="requests_list"),
    path("requests/new/", views.request_new, name="request_new"),
    path("admin/requests/", views.admin_requests, name="admin_requests"),
    path("admin/requests/<int:request_id>/", views.admin_request_edit, name="admin_request_edit"),
]
```

---

## 7) Модели и миграции

После того как создана модель заявки в `portal/models.py`, выполнить:

```bash
python manage.py makemigrations
python manage.py migrate
```

Зачем:
- `makemigrations`: создаёт миграции (описание изменений схемы).
- `migrate`: применяет миграции к БД (по умолчанию SQLite: `db.sqlite3`).

---

## 8) Создание администратора

Есть два подхода.

### Вариант A (стандартный): ручной суперпользователь

```bash
python manage.py createsuperuser
```

### Вариант B (как в проекте): автосоздание после `migrate`

Идея: после миграций срабатывает хук `post_migrate`, который создаёт пользователя:
- логин: `adminka`
- пароль: `password`

Команда остаётся та же:

```bash
python manage.py migrate
```

А “магия” реализуется кодом в приложении (например, в `portal/apps.py` через `ready()` + сигнал `post_migrate`).

---

## 9) Запуск проекта

```bash
python manage.py runserver
```

Адреса:
- Главная: `http://127.0.0.1:8000/`
- Django‑админка: `http://127.0.0.1:8000/admin/`
- Админ‑страница заявок (страница проекта): `http://127.0.0.1:8000/admin/requests/`

---

## 10) Полезные проверки (по желанию)

Проверка настроек Django:

```bash
python manage.py check
```

Если Django “не находится”, почти всегда причина — неактивное окружение.
Тогда используйте “явный” python из venv:

```bash
.venv/bin/python manage.py check
```

