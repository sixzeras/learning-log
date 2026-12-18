# Learning Log · Учебный дневник

Веб-приложение на Python 3.12 и Django 5.2 для ведения личных учебных записей. Пользователь создаёт аккаунт, заводит темы и добавляет или редактирует заметки. Главная страница и регистрация публичны; данные дневника доступны только владельцу. Для интерфейса используются Bootstrap 5 и собственный CSS.

## Запуск локально

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

В PowerShell: `py -3.12 -m venv .venv`, `.\.venv\Scripts\Activate.ps1`, `Copy-Item .env.example .env`. Откройте <http://127.0.0.1:8000/>. Django Admin доступен на `/admin/`: для создания отдельного администратора выполните `python manage.py createsuperuser`. Стартовых аккаунтов и паролей нет.

## Docker Compose / учебный сервер

Скопируйте `.env.example` в `.env`. Для учебного сервера установите `DJANGO_DEBUG=False`, создайте уникальный `DJANGO_SECRET_KEY`, добавьте IP сервера в `DJANGO_ALLOWED_HOSTS` и полный URL в `DJANGO_CSRF_TRUSTED_ORIGINS`. Используйте `APP_BIND_IP=0.0.0.0` и выделенный преподавателем `APP_PORT`. Для прямого доступа по HTTP оставьте `DJANGO_USE_HTTPS=False`; включайте HTTPS-настройки только за доверенным HTTPS-прокси.

```bash
docker compose up -d --build
docker compose ps
docker compose exec web python manage.py createsuperuser
```

Контейнер применяет миграции, собирает статику и запускает Gunicorn. Файлы SQLite лежат в именованном томе `journal_data`. Чтобы проверить сохранность, создайте тему, пересоздайте контейнер через `docker compose up -d --force-recreate` и откройте тему снова. Не используйте `docker compose down -v`, если хотите сохранить данные. По умолчанию слушает только `127.0.0.1:8000`; учебный адрес имеет вид `http://IP_УЧЕБНОГО_СЕРВЕРА:ПОРТ/`.

## Vercel / PostgreSQL

1. Импортируйте GitHub-репозиторий в отдельный проект Vercel с пресетом Django. Проверьте, что корневой каталог содержит `manage.py`.
2. Подключите отдельную постоянную PostgreSQL (например, Neon). Для Vercel SQLite не используется. Включите TLS и заведите отдельную ветку или базу для Preview, если будете его публиковать.
3. Добавьте в проект секрет `DJANGO_SECRET_KEY`; не загружайте его в Git. Развёртывание использует `DATABASE_URL` или `POSTGRES_URL` из интеграции. Служебные домены Vercel принимаются автоматически; пользовательский домен добавьте явно.
4. Vercel запускает Django через WSGI, собирает статику и запускает миграции через `[tool.vercel.scripts]` в `pyproject.toml`. Скрипт миграций выбирает прямое подключение, если его предоставляет интеграция. Для ручного запуска миграций используйте `python manage.py migrate --noinput` с production-настройками, установленными в защищённом окружении.
5. Проверьте публичность именно production-адреса без входа в Vercel, затем зарегистрируйте тестового пользователя и проверьте создание темы и записи.

Ключ для production можно получить локально через `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`. Сгенерированный ключ сохраните только в окружении. Для публикации используйте отдельную базу; не переносите в неё реальные локальные данные.

| Настройка | Назначение |
|---|---|
| `DJANGO_SECRET_KEY` | Секрет для подписи; обязателен при выключенной отладке |
| `DJANGO_DEBUG` | Локальная отладка; Vercel по умолчанию использует False |
| `DJANGO_ALLOWED_HOSTS` | Хосты через запятую, без протокола и порта |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Доверенные адреса со схемой и нестандартным портом, через запятую |
| `DJANGO_USE_HTTPS` | Безопасные cookie, перенаправление HTTPS и HSTS; включено на Vercel |
| `DJANGO_TRUST_PROXY` | Доверять заголовку схемы от прокси вне Vercel, только за доверенным прокси |
| `SQLITE_PATH` | Файл SQLite при разработке или путь внутри тома Docker |
| `DATABASE_URL` / `POSTGRES_URL` | Постоянная PostgreSQL, обязательна на Vercel |
| `DATABASE_URL_UNPOOLED` / `POSTGRES_URL_NON_POOLING` | Прямое подключение для миграций, если предоставлено базой |
| `APP_BIND_IP`, `APP_PORT` | Проброс порта в Docker |

## Устройство и проверка

`learning_log/` — настройки, маршруты и WSGI; `learning_logs/` — модели, формы, представления и проверки; `users/` — вход, регистрация и выход; `templates/` — страницы; `static_src/` — стили. Миграция создаёт связь «пользователь → темы → записи». Чужой объект не ищется вне набора текущего пользователя, поэтому прямой URL возвращает 404. Формы Django используют защиту CSRF; текст заметок выводится как текст, не HTML. SQLite, ключи и виртуальная среда исключены из Git.

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py collectstatic --noinput
python manage.py test
```

Контрольный сценарий: зарегистрировать пользователя → создать тему → добавить запись → отредактировать её → выйти → зайти под вторым пользователем и убедиться, что чужая тема не появляется в списке и не открывается напрямую. Команды проверок также запускаются в GitHub Actions.

Методика: [проект Learning Log, РКСИ](https://xn--80aaxhb0ahs.xn--h1adrf.xn--p1ai/proekt-learning_log.html).
