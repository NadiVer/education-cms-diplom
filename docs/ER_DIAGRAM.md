# ER-диаграмма базы данных Education CMS

Документ описывает ER-структуру базы данных дипломного проекта **Education CMS / LMS**. Диаграмма отражает основные сущности системы, их назначение и связи между таблицами.

## Основные Сущности

### User

Пользователь системы. Используется кастомная модель пользователя на основе `AbstractUser`.

Основные поля:

- `username`
- `email`
- `role`
- `avatar`
- `bio`
- `phone_number`
- `created_at`

Роли:

- `ADMIN`
- `TEACHER`
- `STUDENT`

### Category

Категория курса. Нужна для группировки образовательных программ.

Основные поля:

- `name`
- `slug`
- `description`
- `created_at`

### Course

Курс образовательной платформы.

Основные поля:

- `title`
- `slug`
- `description`
- `category`
- `teacher`
- `cover_image`
- `is_published`
- `created_at`
- `updated_at`

### Enrollment

Запись студента на курс.

Основные поля:

- `student`
- `course`
- `enrolled_at`
- `is_active`

Ограничение:

- один студент может иметь только одну запись на один курс.

### Lesson

Урок внутри курса.

Основные поля:

- `course`
- `title`
- `slug`
- `content`
- `video_url`
- `order`
- `is_published`
- `created_at`

### LessonMaterial

Дополнительный материал урока.

Основные поля:

- `lesson`
- `title`
- `material_type`
- `file`
- `url`
- `description`
- `uploaded_at`

Типы материалов:

- `FILE`
- `LINK`
- `VIDEO`
- `IMAGE`

### LessonProgress

Прогресс прохождения урока студентом.

Основные поля:

- `student`
- `lesson`
- `is_completed`
- `completed_at`

Ограничение:

- один студент может иметь только одну запись прогресса для одного урока.

### Quiz

Тест, связанный с курсом и опционально с уроком.

Основные поля:

- `title`
- `course`
- `lesson`
- `description`
- `passing_score`
- `is_published`
- `created_at`

### Question

Вопрос теста.

Основные поля:

- `quiz`
- `text`
- `order`

### AnswerOption

Вариант ответа на вопрос.

Основные поля:

- `question`
- `text`
- `is_correct`

### QuizAttempt

Попытка прохождения теста студентом.

Основные поля:

- `quiz`
- `student`
- `score`
- `passed`
- `started_at`
- `completed_at`

Ограничение:

- один студент может иметь только одну попытку на один тест.

### StudentAnswer

Ответ студента на конкретный вопрос в рамках попытки теста.

Основные поля:

- `attempt`
- `question`
- `selected_option`

Ограничение:

- в одной попытке может быть только один ответ на один вопрос.

### Notification

Уведомление пользователя.

Основные поля:

- `recipient`
- `title`
- `message`
- `notification_type`
- `is_read`
- `created_at`

### Message

Внутреннее сообщение между пользователями.

Основные поля:

- `sender`
- `recipient`
- `course`
- `subject`
- `body`
- `is_read`
- `created_at`

### CourseReview

Отзыв студента о курсе.

Основные поля:

- `course`
- `student`
- `rating`
- `comment`
- `created_at`

Ограничение:

- один студент может оставить только один отзыв на один курс.

### ActivityLog

Централизованный журнал активности пользователя.

Основные поля:

- `user`
- `action_type`
- `description`
- `created_at`

Примеры действий:

- запись на курс;
- завершение урока;
- прохождение теста;
- отправка сообщения;
- добавление отзыва;
- получение сертификата;
- создание курса, урока или теста.

## Основные Связи

- `User -> Course` как `teacher`: один преподаватель может вести много курсов.
- `User -> Enrollment` как `student`: один студент может быть записан на много курсов.
- `Course -> Enrollment`: один курс может иметь много записей студентов.
- `Category -> Course`: одна категория содержит много курсов.
- `Course -> Lesson`: один курс содержит много уроков.
- `Course -> Quiz`: один курс содержит много тестов.
- `Lesson -> LessonMaterial`: один урок содержит много материалов.
- `Lesson -> LessonProgress`: один урок может иметь много записей прогресса разных студентов.
- `Quiz -> Question`: один тест содержит много вопросов.
- `Question -> AnswerOption`: один вопрос содержит много вариантов ответа.
- `Quiz -> QuizAttempt`: один тест имеет много попыток студентов.
- `QuizAttempt -> StudentAnswer`: одна попытка содержит много ответов студента.
- `User -> Notification`: один пользователь получает много уведомлений.
- `User -> Message` как `sender`: один пользователь может отправить много сообщений.
- `User -> Message` как `recipient`: один пользователь может получить много сообщений.
- `Course -> CourseReview`: один курс имеет много отзывов.
- `User -> ActivityLog`: один пользователь имеет много записей активности.

## Mermaid ER Diagram

```mermaid
erDiagram
    User ||--o{ Course : teaches
    User ||--o{ Enrollment : enrolls
    User ||--o{ LessonProgress : completes
    User ||--o{ QuizAttempt : takes
    User ||--o{ Notification : receives
    User ||--o{ Message : sends
    User ||--o{ Message : receives
    User ||--o{ CourseReview : writes
    User ||--o{ ActivityLog : creates

    Category ||--o{ Course : contains
    Course ||--o{ Enrollment : has
    Course ||--o{ Lesson : contains
    Course ||--o{ Quiz : contains
    Course ||--o{ Message : relates_to
    Course ||--o{ CourseReview : receives

    Lesson ||--o{ LessonMaterial : has
    Lesson ||--o{ LessonProgress : tracked_by
    Lesson ||--o{ Quiz : may_have

    Quiz ||--o{ Question : contains
    Quiz ||--o{ QuizAttempt : has

    Question ||--o{ AnswerOption : has
    Question ||--o{ StudentAnswer : answered_by

    QuizAttempt ||--o{ StudentAnswer : contains
    AnswerOption ||--o{ StudentAnswer : selected_as

    User {
        bigint id PK
        string username
        string email
        string role
        string avatar
        text bio
        string phone_number
        datetime created_at
    }

    Category {
        bigint id PK
        string name
        string slug
        text description
        datetime created_at
    }

    Course {
        bigint id PK
        bigint category_id FK
        bigint teacher_id FK
        string title
        string slug
        text description
        string cover_image
        boolean is_published
        datetime created_at
        datetime updated_at
    }

    Enrollment {
        bigint id PK
        bigint student_id FK
        bigint course_id FK
        datetime enrolled_at
        boolean is_active
    }

    Lesson {
        bigint id PK
        bigint course_id FK
        string title
        string slug
        text content
        string video_url
        int order
        boolean is_published
        datetime created_at
    }

    LessonMaterial {
        bigint id PK
        bigint lesson_id FK
        string title
        string material_type
        string file
        string url
        text description
        datetime uploaded_at
    }

    LessonProgress {
        bigint id PK
        bigint student_id FK
        bigint lesson_id FK
        boolean is_completed
        datetime completed_at
    }

    Quiz {
        bigint id PK
        bigint course_id FK
        bigint lesson_id FK
        string title
        text description
        int passing_score
        boolean is_published
        datetime created_at
    }

    Question {
        bigint id PK
        bigint quiz_id FK
        text text
        int order
    }

    AnswerOption {
        bigint id PK
        bigint question_id FK
        string text
        boolean is_correct
    }

    QuizAttempt {
        bigint id PK
        bigint quiz_id FK
        bigint student_id FK
        int score
        boolean passed
        datetime started_at
        datetime completed_at
    }

    StudentAnswer {
        bigint id PK
        bigint attempt_id FK
        bigint question_id FK
        bigint selected_option_id FK
    }

    Notification {
        bigint id PK
        bigint recipient_id FK
        string title
        text message
        string notification_type
        boolean is_read
        datetime created_at
    }

    Message {
        bigint id PK
        bigint sender_id FK
        bigint recipient_id FK
        bigint course_id FK
        string subject
        text body
        boolean is_read
        datetime created_at
    }

    CourseReview {
        bigint id PK
        bigint course_id FK
        bigint student_id FK
        int rating
        text comment
        datetime created_at
    }

    ActivityLog {
        bigint id PK
        bigint user_id FK
        string action_type
        text description
        datetime created_at
    }
```

## Краткое Описание Таблиц

| Таблица | Назначение |
|---|---|
| `User` | Хранит пользователей системы и их роли. |
| `Category` | Хранит категории курсов. |
| `Course` | Хранит образовательные курсы. |
| `Enrollment` | Хранит записи студентов на курсы. |
| `Lesson` | Хранит уроки внутри курсов. |
| `LessonMaterial` | Хранит дополнительные материалы уроков. |
| `LessonProgress` | Хранит прогресс прохождения уроков студентами. |
| `Quiz` | Хранит тесты по курсам и урокам. |
| `Question` | Хранит вопросы тестов. |
| `AnswerOption` | Хранит варианты ответов на вопросы. |
| `QuizAttempt` | Хранит попытки прохождения тестов студентами. |
| `StudentAnswer` | Хранит ответы студентов в рамках попытки теста. |
| `Notification` | Хранит уведомления пользователей. |
| `Message` | Хранит внутренние сообщения между пользователями. |
| `CourseReview` | Хранит отзывы и рейтинги курсов. |
| `ActivityLog` | Хранит централизованный журнал активности пользователей. |

## Как Использовать Диаграмму В Дипломе

Эту ER-диаграмму можно использовать в разделе дипломной работы, посвящённом проектированию базы данных.

Рекомендуемый порядок описания:

1. Объяснить, что система построена вокруг пользователей с разными ролями.
2. Показать, что основная учебная структура состоит из категорий, курсов, уроков и материалов.
3. Описать подсистему тестирования: тесты, вопросы, варианты ответов, попытки и ответы студентов.
4. Показать, как отслеживается прогресс обучения через `Enrollment`, `LessonProgress` и `QuizAttempt`.
5. Объяснить дополнительные сервисные подсистемы: уведомления, сообщения, отзывы и журнал активности.
6. Указать ограничения целостности данных:
   - один студент не может повторно записаться на один курс;
   - один студент не может пройти один тест несколько раз;
   - один студент не может оставить несколько отзывов на один курс;
   - один студент имеет только одну запись прогресса для одного урока.

Mermaid-блок можно вставить в Markdown-документацию или использовать как основу для переноса диаграммы в графический редактор.
