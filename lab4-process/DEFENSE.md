# DEFENSE — Lab 4: процес «Переказ за IBAN»

Дубчак Денис Олексійович, ІМ-51, варіант 14

## 1. Намір і критерії
Описав бізнес-процес **UC-05 «Здійснити переказ за IBAN»** однією формою — машиною станів `TRANSFER`: [process.mmd](process.mmd) → [process.svg](process.svg). Критерії **AC-1…AC-6** зафіксовані в [spec.md](spec.md): досяжність станів, взаємовиключні guard-и, таймаут при відсутності відповіді, паралельні гілки в ортогональних регіонах складеного стану та збіг станів із `TRANSFER.status`.

## 2. Топ-3 розбіжності, які знайшов і виправив ([audit.md](audit.md))
| # | Розбіжність у v1 | Пункт `spec.md` | Слід AI | Коміт |
|---|---|---|---|---|
| 1 | Зависання в `AWAITING_CONFIRMATION` без відповіді клієнта (не було таймауту `expireOverdue()`) | «Повідомлення» + **AC-4** | [фідбек 1](ai/session.md#feedback-1) | `TODO_LAB4_FIX1` |
| 2 | Перетин guard-ів у `codeChoice`: у гілках невірного коду бракувало `now < expiresAt` | **AC-3** | [фідбек 2](ai/session.md#feedback-2) | `TODO_LAB4_FIX2` |
| 3 | `fork`/`join` вели на плоскі стани замість ортогональних регіонів складеного стану (Тема 12, 12.2.7), а перевірка виходила в `REJECTED` в обхід `join` | **AC-5** | [фідбек 3](ai/session.md#feedback-3) | `TODO_LAB4_FIX3` |

## 3. Ключове рішення ([ADR-0004](adr/0004-state-machine-form.md))
Обирав між Activity зі swimlanes, BPMN 2.0 і машиною станів. Обрав **машину станів (`stateDiagram-v2`)**, бо процес — це життєвий цикл сутності `TRANSFER`, збережені стани прямо збігаються зі статусами ER, а переходи й guard-и легко перевірити обходом графа.
Спірні місця:
- Обидві паралельні ділянки (`ParallelChecks` і `ParallelNotify`) оформлено як складені стани з ортогональними регіонами (`--`), куди входять `fork` і звідки виходять `join`.
- Якщо клієнт вводить код після `expiresAt` до спрацювання `ExpiryScheduler`, у `codeChoice` однозначно спрацьовує лише `[now ≥ expiresAt]` → `CANCELLED`.
- Push-сповіщення йдуть без очікування відповіді (`ADR-0003`), після них процес завершується.

## 4. Перевірка: узгодженість із ER (Lab 1), UC (Lab 2) і Sequence (Lab 3)
- `{CREATED, AWAITING_CONFIRMATION, PROCESSING, COMPLETED, REJECTED, CANCELLED}` точно дорівнює `TRANSFER.status` з ER.
- Усі сценарії `S1`, `S2/1–S2/4`, `S3/1–S3/2` і повідомлення `submitTransfer`, `sendSms(code)`, `confirmTransfer(code)`, `expireOverdue()`, `sendPush` звірені з Lab 2–3 у [audit.md](audit.md).

Лог роботи з AI: [ai/session.md](ai/session.md).
