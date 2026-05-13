# Education CMS / LMS

Дипломный проект: **«Проектирование и разработка комплексной системы управления контентом CMS для образовательного учреждения с функциями онлайн-обучения»**.

Education CMS - это веб-приложение на Django для управления образовательным контентом, онлайн-курсами, уроками, тестированием, прогрессом студентов, коммуникацией и аналитикой учебного процесса.

## Основной Функционал

- **Роли пользователей**: администратор, преподаватель, студент.
- **Курсы**: категории, публикация, обложки, преподаватель курса, запись студентов.
- **Уроки**: структура курса, порядок уроков, публикация, текстовый контент и видео-ссылки.
- **Материалы уроков**: файлы, изображения, ссылки и видео-материалы.
- **Тесты**: вопросы, варианты ответов, прохождение теста студентом, результат и статус прохождения.
- **Прогресс обучения**: отметка уроков как пройденных, прогресс по курсу, завершение курса.
- **Сертификаты**: динамическая генерация PDF-сертификата после выполнения условий завершения курса.
- **Уведомления**: события по курсам, урокам, тестам и системным действиям.
- **Сообщения**: внутренняя переписка между студентами, преподавателями и администраторами.
- **Отзывы и рейтинги**: студент может оставить отзыв и оценку после завершения курса.
- **Activity Log**: централизованный журнал активности пользователей.
- **REST API**: API для пользователей, курсов, уроков, тестов, уведомлений и попыток тестов.
- **Swagger/OpenAPI**: автоматическая документация API через drf-spectacular.
- **Dashboard analytics**: аналитические панели с Chart.js для администратора, преподавателя и студента.

## Технологический Стек

- Python
- Django
- PostgreSQL
- Django Templates
- Bootstrap 5
- Django Crispy Forms
- Django REST Framework
- drf-spectacular
- Chart.js
- ReportLab
- python-decouple

## Архитектура Проекта

Проект построен по модульной архитектуре Django. Каждая предметная область вынесена в отдельное приложение внутри папки `apps`.

- `config` - конфигурация проекта, URL, ASGI/WSGI, settings.
- `apps/users` - кастомная модель пользователя, роли, регистрация, авторизация, профиль.
- `apps/courses` - категории, курсы, запись на курс, отзывы, сертификаты.
- `apps/lessons` - уроки, материалы уроков, прогресс прохождения.
- `apps/tests` - тесты, вопросы, ответы, попытки, результаты, CSV-экспорт.
- `apps/notifications` - уведомления и счётчик непрочитанных уведомлений.
- `apps/messages` - внутренняя система сообщений.
- `apps/activity` - журнал активности пользователей.
- `apps/dashboard` - главная страница и аналитические dashboard-страницы.
- `apps/api` - REST API, serializers, permissions, routers.

## Структура Папок

```text
DR/
├── apps/
│   ├── activity/
│   ├── api/
│   ├── courses/
│   ├── dashboard/
│   ├── lessons/
│   ├── messages/
│   ├── notifications/
│   ├── tests/
│   └── users/
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── development.py
│   │   └── production.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── requirements/
│   ├── base.txt
│   ├── development.txt
│   └── production.txt
├── static/
│   ├── css/
│   └── js/
├── templates/
├── media/
├── manage.py
├── .env.example
└── README.md
```

## Установка

1. Клонировать или открыть проект:

```bash
cd DR
```

2. Создать и активировать виртуальное окружение:

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

3. Установить зависимости:

```bash
pip install -r requirements/development.txt
```

## Настройка `.env`

Создайте файл `.env` в корне проекта рядом с `manage.py`.

Пример:

```env
SECRET_KEY=change-me
DJANGO_DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=education_cms_db
DB_USER=education_cms_user
DB_PASSWORD=education_cms_password
DB_HOST=localhost
DB_PORT=5432
```

В development-режиме письмо для восстановления пароля выводится в терминал, потому что используется console email backend.

## Создание PostgreSQL Базы

Пример SQL-команд:

```sql
CREATE DATABASE education_cms_db;
CREATE USER education_cms_user WITH PASSWORD 'education_cms_password';
ALTER ROLE education_cms_user SET client_encoding TO 'utf8';
ALTER ROLE education_cms_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE education_cms_user SET timezone TO 'Europe/Moscow';
GRANT ALL PRIVILEGES ON DATABASE education_cms_db TO education_cms_user;
```

Если PostgreSQL работает на нестандартном порту, измените `DB_PORT` в `.env`.

## Миграции

Создать миграции:

```bash
python manage.py makemigrations
```

Применить миграции:

```bash
python manage.py migrate
```

Проверить проект:

```bash
python manage.py check
```

## Создание Superuser

```bash
python manage.py createsuperuser
```

После создания администратора можно войти в Django Admin и назначать роли пользователям.

## Запуск Сервера

```bash
python manage.py runserver
```

По умолчанию проект использует настройки:

```text
config.settings.development
```

Приложение будет доступно по адресу:

```text
http://127.0.0.1:8000/
```

## Доступные URL

- `/` - главная страница.
- `/users/login/` - вход.
- `/users/register/` - регистрация.
- `/users/profile/` - профиль пользователя.
- `/users/profile/edit/` - редактирование профиля.
- `/dashboard/` - личный кабинет и аналитика.
- `/courses/` - список курсов.
- `/courses/<slug>/` - детальная страница курса.
- `/lessons/<course_slug>/<slug>/` - страница урока.
- `/tests/` - список тестов.
- `/tests/<id>/` - страница теста.
- `/tests/<id>/attempts/` - результаты теста.
- `/tests/<id>/attempts/export/` - экспорт результатов теста в CSV.
- `/notifications/` - уведомления.
- `/messages/` - входящие сообщения.
- `/activity/` - журнал активности.
- `/admin/` - Django Admin.

## API И Swagger

REST API подключён по адресу:

```text
/api/
```

Основные API endpoints:

- `/api/users/me/` - текущий пользователь.
- `/api/categories/` - категории курсов.
- `/api/courses/` - курсы.
- `/api/lessons/` - уроки.
- `/api/tests/` - тесты.
- `/api/quiz-attempts/` - попытки тестов.
- `/api/notifications/` - уведомления пользователя.

OpenAPI schema:

```text
/api/schema/
```

Swagger UI:

```text
/api/schema/swagger-ui/
```

ReDoc:

```text
/api/schema/redoc/
```

## Роли И Тестовые Сценарии

### ADMIN

- Управляет пользователями через Django Admin.
- Видит все курсы, уроки, тесты, попытки и активности.
- Может создавать, редактировать и удалять курсы.
- Видит общую dashboard-аналитику.
- Может экспортировать результаты тестов в CSV.

### TEACHER

- Создаёт и редактирует свои курсы.
- Создаёт уроки и материалы для своих курсов.
- Создаёт тесты, вопросы и варианты ответов.
- Видит результаты студентов по своим тестам.
- Видит отзывы по своим курсам.
- Видит аналитику по своим курсам, тестам и рейтингам.

### STUDENT

- Регистрируется и входит в систему.
- Записывается на опубликованные курсы.
- Проходит уроки и отмечает их завершёнными.
- Проходит тест один раз.
- Видит свой прогресс.
- Получает сертификат после завершения курса.
- Оставляет отзыв после завершения курса.
- Получает уведомления и может переписываться с преподавателем.

## Условия Получения Сертификата

Сертификат доступен студенту только если:

- студент записан на курс;
- в курсе есть хотя бы один опубликованный урок;
- все опубликованные уроки завершены;
- если в курсе есть опубликованные тесты, все они пройдены успешно.

PDF-сертификат генерируется динамически через ReportLab и не сохраняется в базе данных.

## Development И Production Settings

Настройки разделены на несколько файлов:

- `config/settings/base.py` - общие настройки проекта.
- `config/settings/development.py` - настройки локальной разработки.
- `config/settings/production.py` - production-настройки.

### Development

Используется по умолчанию в `manage.py`, `asgi.py` и `wsgi.py`.

Особенности:

- `DEBUG` включается через переменную окружения.
- PostgreSQL берётся из `.env`.
- Email backend выводит письма в консоль.
- Подходит для локальной разработки и демонстрации дипломного проекта.

### Production

Production settings должны использоваться при развёртывании:

```bash
set DJANGO_SETTINGS_MODULE=config.settings.production
```

Для production необходимо:

- отключить debug;
- настроить реальные `ALLOWED_HOSTS`;
- настроить защищённые cookies и HTTPS;
- настроить static/media serving;
- использовать сильный `SECRET_KEY`.

## Примечания

- Бизнес-логика разделена по приложениям.
- UI реализован на Django Templates и Bootstrap 5.
- Графики dashboard построены через Chart.js.
- API использует SessionAuthentication.
- JWT-аутентификация в текущей версии не используется.
