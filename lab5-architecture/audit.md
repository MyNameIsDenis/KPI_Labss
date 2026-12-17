# Lab 5 — аудит компонентної моделі

Перевіряв першу версію `components.puml` від ШІ ([промпт 1](ai/session.md#prompt-1)) проти `spec.md` та всього ланцюга Lab 1–4 (ER, UC/EARS/NFR, sequence, машина станів). Виправляв через зміну `spec.md` і перегенерацію `components.puml` + `components.svg`.

## Топ-3 розбіжності

| # | Що було не так у v1 | Слід у чаті | Що змінив у `spec.md` | Коміт |
|---|---|---|---|---|
| 1 | `TransferService` напряму вимагав `ISms` (хоча SMS шле `ConfirmationService`), `publishStatusChanged` було подано як синхронну залежність `TS -( INot` замість події `«event»` (Тема 11.8), а в `AccountService` бракувало `IConfirmation` для `UC-09 «include» UC-06` | [промпт 1](ai/session.md#prompt-1) → [фідбек 1](ai/session.md#feedback-1) | Уточнив модулі й додав **AC-4** (подія `«event»`, `UC-09 → IConfirmation`, `ISms` лише у `CS`) | `TODO_LAB5_FIX1` |
| 2 | `SmsGateway`, `PushProvider` і `Платіжна система` стояли всередині `SYS` без портів і без `BankID НБУ`, а сервіси не були згруповані в пакети модульного моноліту (`ADR-0005`) | [промпт 1](ai/session.md#prompt-1) → [фідбек 2](ai/session.md#feedback-2) | Уточнив **AC-2** (5 пакетів без зайвих lollipop на внутрішніх репозиторіях, Тема 11.3) і **AC-5** (`EXT` + порти) | `TODO_LAB5_FIX2` |
| 3 | Не було `ExpiryScheduler` і інтерфейсу `IExpiry` — подія таймауту `expireOverdue()` із Lab 3–4 не мала джерела в архітектурі | [промпт 1](ai/session.md#prompt-1) → [фідбек 3](ai/session.md#feedback-3) | Додав `ExpiryScheduler` / `IExpiry` і **AC-6** | `TODO_LAB5_FIX3` |

## Перевірка після виправлень: трасування Lab 1–4

| Компонент / пакет | ER (Lab 1) | UC / FR / NFR (Lab 2) | Sequence (Lab 3) | Процес (Lab 4) |
|---|---|---|---|---|
| `MobileApp` | — | `NFR-02`, `NFR-10`, `NFR-11` | `MobileApp` | `✉ submitTransfer`, `✉ confirmTransfer` |
| `BankingRestAPI` (`restIn`) | — | `UC-01…UC-10`, `UC-12` | `TransferAPI` | вхідні події клієнта |
| `IncomingPaymentAdapter` (`sepIn`) | `LEDGER_ENTRY` (`CREDIT` без `TRANSFER`) | `UC-11` | — *(UC не деталізовано)* | — |
| `Модуль Auth` (`AuthService`, `ClientRepository`) | `CLIENT`, `DEVICE` | `UC-01`, `02`, `10`, `NFR-07` | — | — |
| `Модуль Accounts` (`AccountService`, `AccountRepository`) | `ACCOUNT`, `ACCOUNT_HOLDER`, `CARD`, `LEDGER_ENTRY` | `UC-03`, `04`, `08`, `09` (`include` `UC-06`), `12` | `AccountRepository` | `recipientChoice`, `debitChoice` |
| `Модуль Transfers` (`TransferService`, `LimitService`, `TransferRepository`) | `TRANSFER`, `PAYEE`, `dailyTransferLimit`, `spendingLimit` | `UC-05`, `07`, `FR-01…FR-05`, `07`, `09`, `10` | `TransferService`, `LimitService`, `TransferRepository` | усі переходи `TRANSFER.status`, `ParallelChecks` |
| `Модуль Confirmation` (`ConfirmationService`, `ExpiryScheduler`, `ConfirmationRepository`) | `CONFIRMATION` | `UC-06`, `FR-06a/b`, `08`, `11–13` | `ConfirmationService`, `ExpiryScheduler`, `ConfirmationRepository` | `AWAITING_CONFIRMATION`, `codeChoice`, `✉ sendSms`, `✉ expireOverdue` |
| `Модуль Notifications` (`NotificationService`, `NotificationRepository`) | `NOTIFICATION` | `FR-14`, `FR-15`, `NFR-05` | `NotificationService` (`publishStatusChanged`) | `ParallelNotify`, push після `REJECTED`/`CANCELLED` |
| `Core Banking DB` | усі 10 сутностей | `NFR-08`, `09`, `11` | — | атомарна транзакція `executeTransfer()` |

- **UML нотація (AC-1, AC-2):** справжні `component`, `portin`/`portout`, `interface` (lollipop/socket), 5 пакетів модульного моноліту, прямі залежності до внутрішніх репозиторіїв без зайвих lollipop (Тема 11.3), окремий пунктир `«event» publishStatusChanged()` (Тема 11.8).
- **Межа системи (AC-5):** усередині `SYS` — `MobileApp`, `Core Backend` (15 компонентів у 5 модулях + API/Adapter) і БД; поза межею `EXT` — 4 зовнішні системи (`SmsGateway`, `PushProvider`, `Платіжна система СЕП НБУ`, `BankID НБУ`).
