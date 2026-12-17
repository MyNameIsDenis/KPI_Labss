# Lab 4 — аудит машини станів

Перевіряв першу версію `process.mmd` від ШІ ([промпт 1](ai/session.md#prompt-1)) проти `spec.md`, ER Lab 1, UC/EARS Lab 2 і sequence Lab 3. Кожну проблему виправляв через зміну `spec.md` і перегенерацію `process.mmd` + `process.svg`.

## Топ-3 розбіжності

| # | Що було не так у v1 | Слід у чаті | Що змінив у `spec.md` | Коміт |
|---|---|---|---|---|
| 1 | Зі стану `AWAITING_CONFIRMATION` вів лише `confirmTransfer(code)` — без відповіді клієнта процес зависав назавжди (`FR-13`, `S3/2`) | [промпт 1](ai/session.md#prompt-1) → [фідбек 1](ai/session.md#feedback-1) | Додав колонку «Якщо відповіді немає» і **AC-4** (`expireOverdue()`) | `TODO_LAB4_FIX1` |
| 2 | Перетин guard-ів у `codeChoice`: у гілках невірного коду не було `now < expiresAt`, через що при невірному простроченому коді вони конфліктували з `[now ≥ expiresAt]` | [промпт 1](ai/session.md#prompt-1) → [фідбек 2](ai/session.md#feedback-2) | Уточнив **AC-3** (строга взаємовиключність guard-ів `codeChoice`) | `TODO_LAB4_FIX2` |
| 3 | `fork`/`join` вели на плоскі стани замість ортогональних регіонів складеного стану (UML Тема 12, п. 12.2.7), а `BalanceCheck` виходив у `REJECTED` в обхід `join` (порушує `FR-05`) | [промпт 1](ai/session.md#prompt-1) → [фідбек 3](ai/session.md#feedback-3) | Переписав **AC-5** (`ParallelChecks` і `ParallelNotify` з `--`, вихід лише через `join`) | `TODO_LAB4_FIX3` |

## Перевірка після виправлень
- **Досяжність (AC-3):** усі 6 збережених станів і обидва складені стани з 5 ортогональними регіонами досяжні від `[*]` і мають шлях до `[*]`; цикл `AWAITING_CONFIRMATION ↔ codeChoice` скінченний (`attemptsLeft ≤ 3`, TTL 5 хв).
- **Guard-и (AC-3):** `recipientChoice`, `checksChoice`, `debitChoice` і всі 4 гілки `codeChoice` взаємовиключні й повні.
- **Ортогональні регіони (AC-5):** `checksFork`/`checksJoin` працюють із 3 ортогональними регіонами `ParallelChecks`, `notifyFork`/`notifyJoin` — із 2 регіонами `ParallelNotify`, обходів `join` немає.
- **Узгодженість із Lab 1–3 (AC-6):** збережені стани = `TRANSFER.status`; усі повідомлення (`submitTransfer`, `sendSms(code)`, `confirmTransfer(code)`, `expireOverdue()`, `sendPush`) відповідають sequence-діаграмам `S1–S3` і сценаріям UC-05.
