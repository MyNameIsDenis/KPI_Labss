# лог чату з ші по лабі 1 (er модель)

Дубчак Денис, ІМ-51, варіант 14

---

### я (запит 1 - аналіз домену)

короче роблю першу лабу, er модель для мобільного банку для фізосіб. хочу там показати клієнтів, пристрої з яких заходять, рахунки (і щоб могли бути спільні рахунки і довірені особи з лімітом), картки, отримувачів, перекази з смс кодом, проводки і сповіщення

поки нічого не генеруй і вимоги за мене не вигадуй, просто глянь на цей список і скажи де тут прогалини і які питання треба уточнити щоб зв'язки норм вийшли

### ші

Ось 5 питань, які варто уточнити перед тим, як фіксувати сутності та зв'язки у `spec.md`:

1. **Доступ до рахунків:** якщо до одного рахунку можуть мати доступ власник, співвласник і довірені особи, і ліміт витрат задається саме для конкретної людини на конкретному рахунку — це зв'язок `M:N` із власними атрибутами. Які саме ролі та атрибути будуть на цьому зв'язку?
2. **Чутливі дані:** чи зберігаються повний номер картки (PAN) і текст одноразового SMS-коду, чи лише маска та хеш?
3. **Проводки (`LEDGER_ENTRY`):** чи можуть існувати проводки без запису `TRANSFER` (наприклад, вхідне міжбанківське зарахування)? Від цього залежить кардинальність `0..1` чи `1`.
4. **Отримувачі (`PAYEE`):** разові перекази також посилаються на `PAYEE`, чи тільки збережені?
5. **Причини відхилення та скасування переказу:** чи фіксуємо перелік можливих значень `rejectReason` одразу в ER-моделі, щоб наступні роботи посилалися на один список?

---

### я (відповіді на питання)

1. ну да, там ролі OWNER, CO_OWNER і TRUSTEE, і для TRUSTEE є денний spendingLimit плюс дата grantedAt, тобто це реально багато до багатьох з атрибутами
2. повний номер картки ні, тільки останні 4 цифри типу maskedPan, а смс код тільки хеш codeHash
3. так, може бути вхідне зарахування з іншого банку без нашого TRANSFER, тому там 0..1
4. разові теж в PAYEE, просто прапорець isSaved false
5. так, причини теж зафіксуємо, і ще валюта переказу завжди як у рахунку списання, конвертацію не робимо

я записав першу версію spec.md, тепер давай згенеруй першу версію model.mmd

---

### я (промпт 1 - генерація v1) {#prompt-1}

зроби er діаграму в mermaid erDiagram за моїм lab1-er/spec.md, тільки те що там є, без sql і без сполучних таблиць, підписи зв'язків українською

### ші

Ось перша версія `lab1-er/model.mmd`:

```mermaid
erDiagram
    CLIENT {
        uuid clientId
        string fullName
        string taxId
        string phone
        string email
        date birthDate
        string status "ACTIVE | BLOCKED | CLOSED"
        datetime registeredAt
    }
    DEVICE {
        uuid deviceId
        string platform "IOS | ANDROID"
        string model
        string pushToken
        bool isTrusted
        datetime registeredAt
    }
    ACCOUNT {
        uuid accountId
        string iban
        string currency "UAH | USD | EUR"
        decimal balance
        decimal dailyTransferLimit
        string type "CURRENT | SAVINGS"
        string status "ACTIVE | FROZEN | CLOSED"
        datetime openedAt
    }
    CARD {
        string cardNumber
        string paymentSystem
        date expiryDate
        string type
        string status
    }
    PAYEE {
        uuid payeeId
        string name
        string iban
        string bankName
        bool isSaved
    }
    TRANSFER {
        int transferId
        string sourceIban
        string currency
        string recipientName
        string recipientIban
        decimal amount
        decimal fee
        string purpose
        string status
        string rejectReason
        datetime createdAt
        datetime completedAt
    }
    CONFIRMATION {
        uuid confirmationId
        string method
        string code
        int attemptsLeft
        string status
        datetime createdAt
        datetime expiresAt
    }
    LEDGER_ENTRY {
        int entryId
        string direction
        decimal amount
        datetime postedAt
    }
    NOTIFICATION {
        uuid notificationId
        string channel
        string text
        string status
        datetime sentAt
    }

    CLIENT ||--o{ DEVICE : "реєструє"
    CLIENT ||--o{ ACCOUNT : "володіє"
    ACCOUNT ||--o{ CARD : "обслуговується"
    CLIENT ||--o{ CARD : "є держателем"
    CLIENT ||--o{ PAYEE : "зберігає"
    CLIENT ||--o{ TRANSFER : "ініціює"
    ACCOUNT ||--o{ TRANSFER : "є джерелом"
    PAYEE ||--o{ TRANSFER : "отримує"
    TRANSFER ||--o{ CONFIRMATION : "підтверджується"
    TRANSFER |o--o{ LEDGER_ENTRY : "породжує"
    ACCOUNT ||--o{ LEDGER_ENTRY : "відображає рух"
    CLIENT ||--o{ NOTIFICATION : "отримує"
    TRANSFER |o--o{ NOTIFICATION : "стосується"
```

---

### я (фідбек 1 і промпт 2) {#feedback-1}

слухай я подивився цю v1 і тут є косяк, ти зробив `CLIENT ||--o{ ACCOUNT : "володіє"`, тобто вийшло 1 до багатьох і спільні рахунки з довіреними особами взагалі пропали. ну я і сам в першому spec забув окремим критерієм це прописати

я переписав розділ про зв'язки в spec.md і додав критерій AC-4 про асоціативну сутність ACCOUNT_HOLDER з role, spendingLimit і grantedAt. перегенеруй model.mmd за оновленим spec

### ші

Оновив `model.mmd` відповідно до `AC-4` — замінив `CLIENT ||--o{ ACCOUNT` на асоціативну сутність `ACCOUNT_HOLDER`:

```mermaid
    ACCOUNT_HOLDER {
        string role "OWNER | CO_OWNER | TRUSTEE"
        decimal spendingLimit "денний ліміт, лише для TRUSTEE"
        datetime grantedAt
    }

    CLIENT ||--o{ ACCOUNT_HOLDER : "має доступ як"
    ACCOUNT ||--|{ ACCOUNT_HOLDER : "доступний через"
```

---

### я (фідбек 2 і промпт 3) {#feedback-2}

ще помітив що в TRANSFER ти накидав sourceIban, currency, recipientName, recipientIban а в PAYEE є bankName. це порушення 3НФ бо iban і валюта вже є в ACCOUNT, реквізити отримувача в PAYEE, а банк і так видно з iban

я почистив таблицю в spec.md і додав критерій AC-5 про 3НФ без дублювання полів. перегенеруй model.mmd ще раз

### ші

Прибрав дубльовані та похідні атрибути з `TRANSFER` і `PAYEE` згідно з `AC-5`:

```mermaid
    PAYEE {
        uuid payeeId
        string name
        string iban
        bool isSaved
    }
    TRANSFER {
        int transferId
        decimal amount "у валюті рахунку списання"
        decimal fee
        string purpose
        string status "CREATED | AWAITING_CONFIRMATION | PROCESSING | COMPLETED | REJECTED | CANCELLED"
        string rejectReason
        datetime createdAt
        datetime completedAt
    }
```

---

### я (фідбек 3 і промпт 4) {#feedback-3}

і третє що знайшов: в TRANSFER і LEDGER_ENTRY чомусь стоїть int для id хоча скрізь uuid, в CARD лишився повний cardNumber замість maskedPan, в CONFIRMATION відкритий code замість codeHash, і ще в rejectReason треба прописати перелік можливих причин (і для відхилення і для скасування) щоб далі в лабі 2 і 3 не було розбіжностей

я додав це в spec.md як критерій AC-6 і в таблицю сутностей. перегенеруй фінальний model.mmd щоб все збігалось з AC-1..AC-6

### ші

Ось оновлена фінальна версія `lab1-er/model.mmd` з уніфікованими `uuid`, `maskedPan`, `codeHash` та переліком значень `rejectReason`:

```mermaid
    CARD {
        uuid cardId
        string maskedPan "лише **** 1234"
        string paymentSystem "VISA | MASTERCARD"
        date expiryDate
        string type "PHYSICAL | VIRTUAL"
        string status "ACTIVE | BLOCKED | EXPIRED"
    }
    TRANSFER {
        uuid transferId
        decimal amount "у валюті рахунку списання"
        decimal fee
        string purpose
        string status "CREATED | AWAITING_CONFIRMATION | PROCESSING | COMPLETED | REJECTED | CANCELLED"
        string rejectReason "RECIPIENT_ACCOUNT_INACTIVE | INSUFFICIENT_FUNDS | DAILY_LIMIT_EXCEEDED | SPENDING_LIMIT_EXCEEDED | CONFIRMATION_FAILED | CONFIRMATION_EXPIRED"
        datetime createdAt
        datetime completedAt
    }
    CONFIRMATION {
        uuid confirmationId
        string method "SMS_OTP"
        string codeHash
        int attemptsLeft
        string status "PENDING | CONFIRMED | FAILED | EXPIRED"
        datetime createdAt
        datetime expiresAt
    }
    LEDGER_ENTRY {
        uuid entryId
        string direction "DEBIT | CREDIT"
        decimal amount
        datetime postedAt
    }
```

---

### я (перевірка в кінці)

звірив всі 10 сутностей і 14 зв'язків з spec.md, все збігається, зараз зроблю рендер model.svg
