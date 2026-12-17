# DEFENSE — Lab 5: компонентна архітектура

Дубчак Денис Олексійович, ІМ-51, варіант 14

## 1. Намір і критерії
Побудував UML компонентну діаграму в PlantUML ([components.puml](components.puml) → [components.svg](components.svg)), яка інтегрує весь ланцюг Lab 1–4. Критерії **AC-1…AC-6** зафіксовані в [spec.md](spec.md): справжня UML компонентна нотація з портами та lollipop/socket, 5 доменних пакетів модульного моноліту, чітка межа системи, асинхронна подія `«event»` і повне трасування до Lab 1–4.

## 2. Топ-3 розбіжності, які знайшов і виправив ([audit.md](audit.md))
| # | Розбіжність у v1 | Пункт `spec.md` | Слід AI | Коміт |
|---|---|---|---|---|
| 1 | `TS -( ISms`, синхронне `TS -( INot` замість події `«event»` (Тема 11.8), відсутня залежність `AccountService -( IConfirmation` (`UC-09 include UC-06`) | **AC-4** | [фідбек 1](ai/session.md#feedback-1) | `TODO_LAB5_FIX1` |
| 2 | Зовнішні шлюзи всередині `SYS` без портів і `BankID НБУ`, відсутнє групування в пакети модульного моноліту (`ADR-0005`) | **AC-2** + **AC-5** | [фідбек 2](ai/session.md#feedback-2) | `TODO_LAB5_FIX2` |
| 3 | Відсутній `ExpiryScheduler` / `IExpiry` — таймаут `expireOverdue()` із Lab 4 не мав джерела | **AC-6** | [фідбек 3](ai/session.md#feedback-3) | `TODO_LAB5_FIX3` |

## 3. Ключове рішення ([ADR-0005](adr/0005-modular-monolith.md))
Обирав між мікросервісами, модульним монолітом і шаровим монолітом без меж. Обрав **модульний моноліт на одній PostgreSQL 16**: атомарність подвійного запису (`FR-09`, `NFR-08`) дає локальна транзакція без саг, при навантаженні `NFR-03` (≥ 50 переказів/с) мікросервіси зайві. На діаграмі модульний моноліт показано 5 вертикальними пакетами (`Auth`, `Accounts`, `Transfers`, `Confirmation`, `Notifications`) із міжмодульними інтерфейсами lollipop/socket та прямим доступом до внутрішніх репозиторіїв без зайвих lollipop (Тема 11.3).

## 4. Перевірка: інтеграція ланцюга моделей Lab 1–4
Зведена таблиця трасування наведена в [audit.md](audit.md):
- **Дані (Lab 1):** кожна з 10 сутностей ER належить рівно одному з 5 репозиторіїв.
- **Вимоги (Lab 2):** усі `UC-01…UC-12` мають компоненти; `UC-09 «include» UC-06` відображено через `AccountService -( IConfirmation`; `Платіжна система` викликає `IPaymentInbound` через порт `sepIn`.
- **Взаємодія (Lab 3):** учасники `S1–S3` стали компонентами з тими самими назвами, а асинхронне `publishStatusChanged()` показано окремою стрілкою `«event»`.
- **Процес (Lab 4):** події клієнта йдуть через `MobileApp → BankingRestAPI`, перевірки `ParallelChecks` — через `LimitService`/`AccountRepository`, `expireOverdue()` — від `ExpiryScheduler -( IExpiry`, `sendSms` — від `ConfirmationService` через `smsOut`, `ParallelNotify` — від `NotificationService` через `pushOut`.

Лог роботи з AI: [ai/session.md](ai/session.md).
