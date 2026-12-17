# Lab 2 — вимоги до UC-05 «Здійснити переказ за IBAN»

**Підхід до вимог (Тема 6, п. 6.7.1):** сценарно-орієнтований підхід (**Use Cases → BDD/Gherkin → EARS**). Обрано його, бо він дає пряме трасування від потреб актора через конкретні приклади сценаріїв (`transfer.feature`) до однозначних тестованих правил EARS без надмірної формалізації.

Функціональні вимоги записано в EARS лише для сценаріїв `S1–S3` з [transfer.feature](transfer.feature). Назви сутностей, атрибутів, статусів і перелік причин `TRANSFER.rejectReason` взято з ER-моделі Lab 1 (`lab1-er/model.mmd`).
Доба = календарна доба `00:00:00–23:59:59` за київським часом (`Europe/Kyiv`).

## Функціональні вимоги (EARS)

| ID | Тип EARS | Вимога |
|---|---|---|
| FR-01 | Event-driven | WHEN клієнт надсилає переказ (рахунок списання, IBAN отримувача, `amount`, `purpose`), the system SHALL створити `TRANSFER` зі `status = CREATED` і `fee = 0,00`, пов'язаний із `CLIENT`-ініціатором, `ACCOUNT` списання та `PAYEE` (знайденим серед збережених або новим з `isSaved = false`). |
| FR-02 | Unwanted behaviour | IF IBAN отримувача не належить рахунку банку зі `status = ACTIVE`, THEN the system SHALL встановити `TRANSFER.status = REJECTED`, `TRANSFER.rejectReason = RECIPIENT_ACCOUNT_INACTIVE` і не виконувати перевірок `FR-03a`/`FR-03b`/`FR-04`. |
| FR-03a | Event-driven | WHEN перевірку активності рахунку отримувача пройдено (`FR-02`), the system SHALL перевірити, що `amount ≤ ACCOUNT.balance` рахунку списання. |
| FR-03b | Event-driven | WHEN перевірку активності рахунку отримувача пройдено (`FR-02`), the system SHALL перевірити, що сума `amount` `COMPLETED`-переказів з рахунку за поточну добу + `amount ≤ ACCOUNT.dailyTransferLimit`. |
| FR-04 | Optional feature | WHERE ініціатор має для рахунку списання `ACCOUNT_HOLDER.role = TRUSTEE`, the system SHALL перевірити, що сума `amount` `COMPLETED`-переказів цього ініціатора з цього рахунку за поточну добу + `amount ≤ ACCOUNT_HOLDER.spendingLimit`. |
| FR-05 | Unwanted behaviour | IF хоча б одна перевірка `FR-03a`/`FR-03b`/`FR-04` не пройдена, THEN the system SHALL встановити `TRANSFER.status = REJECTED` із `TRANSFER.rejectReason` першої непройденої перевірки в порядку `INSUFFICIENT_FUNDS → DAILY_LIMIT_EXCEEDED → SPENDING_LIMIT_EXCEEDED` (без створення `CONFIRMATION` і без зміни `balance`). |
| FR-06a | Event-driven | WHEN усі перевірки `FR-03a`/`FR-03b`/`FR-04` пройдено, the system SHALL створити `CONFIRMATION` (`method = SMS_OTP`, 6-значний код, `attemptsLeft = 3`, `expiresAt = createdAt + 5 хв`, зберігається лише `codeHash`) і встановити `TRANSFER.status = AWAITING_CONFIRMATION`. |
| FR-06b | Event-driven | WHEN запис `CONFIRMATION` зі `status = PENDING` створено (`FR-06a`), the system SHALL передати 6-значний код для надсилання SMS на `CLIENT.phone`. |
| FR-07 | State-driven | WHILE `TRANSFER.status = AWAITING_CONFIRMATION`, the system SHALL відхиляти будь-яку зміну `amount`, `PAYEE` і рахунку списання цього переказу. |
| FR-08 | Event-driven | WHEN клієнт вводить код, хеш якого збігається з `codeHash`, до `expiresAt`, the system SHALL встановити `CONFIRMATION.status = CONFIRMED` і `TRANSFER.status = PROCESSING`. |
| FR-09 | Event-driven | WHEN `TRANSFER.status` стає `PROCESSING`, the system SHALL в одній атомарній транзакції повторно перевірити `amount ≤ balance`, створити `LEDGER_ENTRY` (`DEBIT` і `CREDIT`) на `amount`, оновити `balance` обох рахунків і встановити `TRANSFER.status = COMPLETED` та `completedAt`. |
| FR-10 | Unwanted behaviour | IF під час `FR-09` виконується `amount > balance` рахунку списання, THEN the system SHALL відкотити транзакцію і встановити `TRANSFER.status = REJECTED`, `TRANSFER.rejectReason = INSUFFICIENT_FUNDS` без створення `LEDGER_ENTRY`. |
| FR-11 | Event-driven | WHEN клієнт вводить невірний код до `expiresAt` при `attemptsLeft > 1`, the system SHALL зменшити `attemptsLeft` на 1 і показати кількість спроб, що лишилися. |
| FR-12 | Unwanted behaviour | IF клієнт вводить невірний код до `expiresAt` при `attemptsLeft = 1`, THEN the system SHALL встановити `attemptsLeft = 0`, `CONFIRMATION.status = FAILED`, `TRANSFER.status = CANCELLED` і `TRANSFER.rejectReason = CONFIRMATION_FAILED`. |
| FR-13 | Unwanted behaviour | IF код не підтверджено до `expiresAt`, THEN the system SHALL не пізніше ніж через 60 с після `expiresAt` встановити `CONFIRMATION.status = EXPIRED`, `TRANSFER.status = CANCELLED` і `TRANSFER.rejectReason = CONFIRMATION_EXPIRED`. |
| FR-14 | Event-driven | WHEN `TRANSFER.status` стає `COMPLETED`, the system SHALL створити й надіслати `NOTIFICATION` (`channel = PUSH`) ініціатору та кожному клієнту з `ACCOUNT_HOLDER.role ∈ {OWNER, CO_OWNER}` рахунку отримувача. |
| FR-15 | Event-driven | WHEN `TRANSFER.status` стає `REJECTED` або `CANCELLED`, the system SHALL створити й надіслати ініціатору `NOTIFICATION` (`channel = PUSH`) із причиною `TRANSFER.rejectReason` (перелік зафіксовано в ER Lab 1). |

## Нефункціональні вимоги (NFR)
NFR не наносяться на UC-діаграму і не включаються в матрицю трасування.

| ID | Категорія | Вимога (з числами, межами та умовами вимірювання) |
|---|---|---|
| NFR-01 | Користувачі | Фізичні особи від 18 років. Система гарантовано підтримує щонайменше 200 000 зареєстрованих клієнтів і щонайменше 5 000 одночасних сесій (очікуваний робочий діапазон — 500–3 000 сесій). При перевищенні 5 000 одночасних сесій нові спроби входу отримують HTTP 429 із пропозицією повторити пізніше, наявні активні сесії не перериваються. |
| NFR-02 | Платформи | Мобільний клієнт для iOS 16+ та Android 10+ (API 29+). Екрани від 4,7″. Веб-версія поза обсягом. |
| NFR-03 | Навантаження | Гарантована пропускна здатність — щонайменше 50 нових переказів/с і щонайменше 300 000 переказів на добу (очікуваний робочий діапазон — 5–30 переказів/с у пікові години 10:00–20:00, у середньому 5/с). Понад 50 переказів/с вмикається rate limiting (HTTP 429 з `Retry-After`) для нових запитів без втрати вже прийнятих переказів. |
| NFR-04 | Час відгуку | Під навантаженням NFR-03 на сервері: створення переказу з перевірками (`FR-01…FR-06b`) `p95 ≤ 1 с`; підтвердження коду до `COMPLETED` (`FR-08`, `FR-09`) `p95 ≤ 2 с`, `p99 ≤ 5 с`. Перцентилі вимірюються на ковзному вікні 15 хв за вибіркою щонайменше 1 000 запитів кожного типу. |
| NFR-05 | Доставка повідомлень | SMS з кодом доставлено клієнту протягом 10 с у ≥ 95 % випадків (вибірка ≥ 500 SMS за добу). Push передано провайдеру протягом 5 с після зміни статусу. |
| NFR-06 | Доступність | ≥ 99,9 % на місяць (≤ 43 хв непланового простою). Планові роботи лише 02:00–04:00, не частіше 2 разів на місяць. |
| NFR-07 | Безпека | TLS 1.2+. Вхід за PIN (4 цифри) або біометрією. Сесія завершується після 5 хв неактивності. OTP: 6 цифр, TTL 5 хв, 3 спроби, зберігається лише хеш (SHA-256 + сіль). Повний номер картки (PAN) не зберігається. |
| NFR-08 | Цілісність | Частково виконаний переказ неможливий. `Σ DEBIT = Σ CREDIT` для кожного `COMPLETED`-переказу. Гроші — десяткове число з 2 знаками після коми, без float. |
| NFR-09 | Зберігання й аудит | `TRANSFER` і `LEDGER_ENTRY` зберігаються ≥ 5 років. Усі зміни статусу журналюються з часом (мс) та ідентифікатором ініціатора. |
| NFR-10 | Мова й формат | Інтерфейс українською (основна) та англійською. Суми у форматі «1 234,56 ₴», дати ДД.ММ.РРРР, час за `Europe/Kyiv`. |
| NFR-11 | Технології | Мобільний клієнт — Flutter 3. Бекенд — Java 21 + Spring Boot 3. БД — PostgreSQL 16. Розгортання в одному регіоні (Україна). |

## Поза обсягом
| Що | Чому свідомо не робиться |
|---|---|
| Міжбанківські перекази (через СЕП НБУ) у сценаріях UC-05 | Асинхронний кліринг з окремим життєвим циклом. Вхідні міжбанківські зарахування показано лише як `UC-11` (його ініціює платіжна система) |
| Переказ за номером картки (P2P) | Вимагає обробки повного PAN і відповідності PCI DSS. У моделі даних зберігається лише `maskedPan` |
| Валютні перекази та конвертація | Немає моделі курсів валют. Переказ лише між рахунками в однаковій валюті |
| Регулярні та відкладені платежі | Окремий UC з розкладом. Не потрібен для глибини UC-05 |
| Веб-версія та бек-офіс (фінмоніторинг, підтримка) | Інші користувачі й канали. Обсяг роботи — мобільний клієнт |
| Відкриття рахунку та KYC (деталізація UC-01) | UC показано на діаграмі, але сценарії не деталізуються |
