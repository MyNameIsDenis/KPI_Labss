# Lab 1 — аудит ER-моделі

Перевіряв першу версію `model.mmd`, яку згенерував ШІ ([промпт 1](ai/session.md#prompt-1)), проти свого `spec.md`. Діаграму вручну не правив — спочатку змінював критерії в `spec.md`, потім перегенеровував модель.

## Топ-3 розбіжності

| # | Що було не так у v1 | Слід у чаті | Що змінив у `spec.md` | Коміт |
|---|---|---|---|---|
| 1 | Зв'язок `CLIENT \|\|--o{ ACCOUNT` (1:N), через що зникли спільні рахунки й довірені особи з `spendingLimit` | [промпт 1](ai/session.md#prompt-1) → [фідбек 1](ai/session.md#feedback-1) | Переписав зв'язки через `ACCOUNT_HOLDER`, додав **AC-4** | `TODO_LAB1_FIX1` |
| 2 | Порушення 3НФ: у `TRANSFER` дублювалися `sourceIban`, `currency`, `recipientName`, `recipientIban`, а в `PAYEE` було похідне `bankName` | [промпт 1](ai/session.md#prompt-1) → [фідбек 2](ai/session.md#feedback-2) | Почистив атрибути `TRANSFER`/`PAYEE`, додав **AC-5** | `TODO_LAB1_FIX2` |
| 3 | Різні типи ключів (`int` у `TRANSFER`/`LEDGER_ENTRY` замість `uuid`), повний `cardNumber`, відкритий `code`, відсутній перелік `rejectReason` | [промпт 1](ai/session.md#prompt-1) → [фідбек 3](ai/session.md#feedback-3) | Додав **AC-6** (єдині `uuid`/`decimal`, `maskedPan`, `codeHash`, перелік `rejectReason`) | `TODO_LAB1_FIX3` |

## Перевірка після виправлень
- **AC-1 / AC-2:** 10 сутностей і 14 зв'язків, усі назви й кардинальності звірив построково зі `spec.md`.
- **AC-3:** `model.svg` перерендерено через `#TOOLS/render.py`.
- **AC-4:** порожніх сполучних таблиць немає, `ACCOUNT_HOLDER` має власні атрибути `role`, `spendingLimit`, `grantedAt`.
- **AC-5:** дублювання та похідного `bankName` немає; `ACCOUNT.balance` свідомо залишено як збережене значення (інваріант описано в [ADR-0001](adr/0001-account-holder-association.md)).
- **AC-6:** усі `*Id` мають тип `uuid`, суми — `decimal`, чутливі поля замінено на `maskedPan` і `codeHash`, перелік усіх 6 значень `TRANSFER.rejectReason` зафіксовано в `model.mmd`.
