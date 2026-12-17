# Lab 5 — spec: компонентна архітектура банківського застосунку

Дубчак Денис Олексійович, ІМ-51, варіант 14

## Намір і нотація
Звести в одній компонентній моделі результати всіх попередніх робіт (Lab 1–4): дані, вимоги, взаємодію й процес. Використовую справжню UML компонентну нотацію в **PlantUML (`components.puml` → `components.svg`)** із компонентами, портами (`portin`/`portout`), provided-інтерфейсами (lollipop), required-інтерфейсами (socket), межею системи (`rectangle`) і пакетами модульного моноліту (`package`).

## Межа системи, модулі та інтерфейси
Усередині системи `«system» Мобільний банківський застосунок`:
- **UI:** `MobileApp` (Flutter 3, iOS/Android) — викликає `IRestApi` на вхідному порті `restIn`.
- **Core Backend (Модульний моноліт: Java 21, Spring Boot 3):**
  - `BankingRestAPI` (єдиний компонент REST `/api/v1`) — підключений до `restIn`, вимагає `IAuth`, `IAccountQuery`, `ITransfer`.
  - `IncomingPaymentAdapter` (`UC-11`) — підключений до `sepIn` (`IPaymentInbound`), вимагає `IAccountLedger`, `INotify`.
  - **`Модуль Auth` (`package`):** `AuthService` (`UC-01`, `02`, `10`; надає `IAuth`, `IClientLookup`; звертається через порт `idpOut` до `IIdentity`) + внутрішній `ClientRepository` (`CLIENT`, `DEVICE`).
  - **`Модуль Accounts` (`package`):** `AccountService` (`UC-03`, `04`, `08`, `09`, `12`; надає `IAccountQuery`; вимагає `IConfirmation` для `UC-09 «include» UC-06`) + `AccountRepository` (`ACCOUNT`, `ACCOUNT_HOLDER`, `CARD`, `LEDGER_ENTRY`; надає `IAccountLedger` іншим модулям).
  - **`Модуль Transfers` (`package`):** `TransferService` (`UC-05`, `07`; надає `ITransfer`, `IConfirmationListener`; вимагає `ILimitCheck`, `IConfirmation`, `IAccountLedger`; публікує асинхронну подію `«event» publishStatusChanged()` у `NotificationService`), `LimitService` (`FR-03b`, `FR-04`; надає `ILimitCheck`, вимагає `IAccountLedger`) + внутрішній `TransferRepository` (`TRANSFER`, `PAYEE`).
  - **`Модуль Confirmation` (`package`):** `ConfirmationService` (`UC-06`; надає `IConfirmation`, `IExpiry`; вимагає `IConfirmationListener` для `onConfirmationExpired()`, звертається через порт `smsOut` до `ISms`), `ExpiryScheduler` (кожні 30 с, `FR-13`; вимагає `IExpiry`) + внутрішній `ConfirmationRepository` (`CONFIRMATION`).
  - **`Модуль Notifications` (`package`):** `NotificationService` (`FR-14`, `FR-15`; надає `INotify`, приймає `«event» publishStatusChanged()`; вимагає `IClientLookup`, звертається через порт `pushOut` до `IPush`) + внутрішній `NotificationRepository` (`NOTIFICATION`).
- **БД:** `Core Banking DB` (PostgreSQL 16) — спільна БД модульного моноліту (`JDBC` від 5 репозиторіїв).

**Зовнішні системи (поза межею `EXT`):** `SmsGateway` (надає `ISms`), `PushProvider` FCM/APNs (надає `IPush`), `Платіжна система СЕП НБУ` (викликає `IPaymentInbound`), `BankID НБУ` (надає `IIdentity`).

## Критерії прийняття
- **AC-1** Діаграма написана у справжній UML компонентній нотації (`components.puml`, PlantUML: `component`, `interface`, `portin`/`portout`, lollipop/socket, `rectangle`, `package`), `components.svg` згенеровано через `#TOOLS/render.py` без ручних правок.
- **AC-2** Модульний моноліт (`ADR-0005`) показано 5 доменними пакетами (`package`). Міжмодульні й зовнішні залежності йдуть через lollipop/socket та порти; усередині свого модуля сервіс звертається до репозиторію прямою залежністю без зайвого lollipop (Тема 11.3).
- **AC-3** Кожен компонент трасується щонайменше до однієї попередньої моделі Lab 1–4.
- **AC-4** Кожна залежність має джерело в Lab 2–3 (зокрема `AccountService -( IConfirmation` для `UC-09 include UC-06`, а `ISms` — лише в `ConfirmationService`). Асинхронну подію `publishStatusChanged()` показано окремо пунктиром зі стереотипом `«event»` (Тема 11.8).
- **AC-5** Чітка межа системи `SYS`: усередині лише власні компоненти й БД; усі 4 зовнішні системи винесено в `EXT` за межу й підключено через порти.
- **AC-6** Кожна подія-ініціатор переходу в Lab 4 (`submitTransfer`, `confirmTransfer`, `expireOverdue`) має компонент-джерело (`MobileApp`/`BankingRestAPI`, `ExpiryScheduler`).
