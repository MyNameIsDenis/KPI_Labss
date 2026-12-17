# Lab 1 — spec: ER-модель мобільного банківського застосунку

Дубчак Денис Олексійович, ІМ-51, варіант 14

## Намір
Описати модель даних мобільного банку для фізичних осіб: клієнти, пристрої, рахунки зі спільним і довіреним доступом, картки, отримувачі, перекази з SMS-підтвердженням, проводки й сповіщення. Усі назви сутностей, атрибутів, статусів і причин відхилення/скасування далі використовуються в Lab 2–5.

## Сутності та атрибути
- **CLIENT** (клієнт банку): `clientId`, `fullName`, `taxId`, `phone`, `email`, `birthDate`, `status` (`ACTIVE | BLOCKED | CLOSED`), `registeredAt`
- **DEVICE** (пристрій клієнта): `deviceId`, `platform` (`IOS | ANDROID`), `model`, `pushToken`, `isTrusted`, `registeredAt`
- **ACCOUNT** (банківський рахунок): `accountId`, `iban`, `currency` (`UAH | USD | EUR`), `balance`, `dailyTransferLimit`, `type` (`CURRENT | SAVINGS`), `status` (`ACTIVE | FROZEN | CLOSED`), `openedAt`
- **ACCOUNT_HOLDER** (доступ клієнта до рахунку, асоціативна сутність): `role` (`OWNER | CO_OWNER | TRUSTEE`), `spendingLimit` (денний ліміт лише для `TRUSTEE`), `grantedAt`
- **CARD** (картка до рахунку): `cardId`, `maskedPan` (лише `**** 1234`), `paymentSystem` (`VISA | MASTERCARD`), `expiryDate`, `type` (`PHYSICAL | VIRTUAL`), `status` (`ACTIVE | BLOCKED | EXPIRED`)
- **PAYEE** (отримувач переказу): `payeeId`, `name`, `iban`, `isSaved`
- **TRANSFER** (переказ коштів): `transferId`, `amount`, `fee`, `purpose`, `status` (`CREATED | AWAITING_CONFIRMATION | PROCESSING | COMPLETED | REJECTED | CANCELLED`), `rejectReason` (`RECIPIENT_ACCOUNT_INACTIVE | INSUFFICIENT_FUNDS | DAILY_LIMIT_EXCEEDED | SPENDING_LIMIT_EXCEEDED | CONFIRMATION_FAILED | CONFIRMATION_EXPIRED`), `createdAt`, `completedAt`
- **CONFIRMATION** (підтвердження SMS-кодом): `confirmationId`, `method` (`SMS_OTP`), `codeHash`, `attemptsLeft`, `status` (`PENDING | CONFIRMED | FAILED | EXPIRED`), `createdAt`, `expiresAt`
- **LEDGER_ENTRY** (проводка по рахунку): `entryId`, `direction` (`DEBIT | CREDIT`), `amount`, `postedAt`
- **NOTIFICATION** (сповіщення клієнту): `notificationId`, `channel` (`PUSH | SMS`), `text`, `status` (`QUEUED | SENT | FAILED`), `sentAt`

## Зв'язки й кардинальності
- Клієнт ↔ Рахунок — `M:N` з власними атрибутами (`role`, `spendingLimit`, `grantedAt`), тому моделюється через асоціативну сутність `ACCOUNT_HOLDER`: `CLIENT 1 — 0..N ACCOUNT_HOLDER` і `ACCOUNT 1 — 1..N ACCOUNT_HOLDER` (у рахунку завжди є хоча б один запис доступу).
- `CLIENT 1 — 0..N DEVICE`, `CLIENT 1 — 0..N PAYEE` (і збережені, і разові отримувачі).
- `ACCOUNT 1 — 0..N CARD`, `CLIENT 1 — 0..N CARD` (держатель).
- `TRANSFER`: 1 ініціатор (`CLIENT 1 — 0..N TRANSFER`), 1 рахунок списання (`ACCOUNT 1 — 0..N TRANSFER`), 1 отримувач (`PAYEE 1 — 0..N TRANSFER`). Валюта переказу збігається з валютою рахунку списання.
- `TRANSFER 1 — 0..N CONFIRMATION`.
- `ACCOUNT 1 — 0..N LEDGER_ENTRY`, `TRANSFER 0..1 — 0..N LEDGER_ENTRY` (вхідний міжбанківський переказ створює проводку без `TRANSFER`, відхилений переказ проводок не має).
- `CLIENT 1 — 0..N NOTIFICATION`, `TRANSFER 0..1 — 0..N NOTIFICATION`.

## Критерії прийняття
- **AC-1** Усі 10 сутностей і їхні атрибути зі `spec.md` є в `model.mmd` дослівно, зайвих немає.
- **AC-2** Кардинальності всіх 14 зв'язків відповідають розділу «Зв'язки й кардинальності».
- **AC-3** `model.svg` згенеровано з `model.mmd` через `#TOOLS/render.py` без ручних правок.
- **AC-4** Немає порожніх сполучних таблиць і хибних `1:N`; `M:N` із власними атрибутами подано через `ACCOUNT_HOLDER`.
- **AC-5** Нормалізація до 3НФ: у `TRANSFER` немає дубльованих IBAN/валюти рахунку та реквізитів отримувача, похідні поля на кшталт `bankName` не зберігаються.
- **AC-6** Усі `*Id` мають тип `uuid`, грошові суми — `decimal`; повний номер картки не зберігається (лише `maskedPan`), OTP — лише як `codeHash`, а перелік `TRANSFER.rejectReason` явно зафіксовано в ER.
