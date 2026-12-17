# лог чату з ші по лабі 4 (машина станів процесу)

Дубчак Денис, ІМ-51, варіант 14

---

### я (запит 1 - вибір форми і питання)

треба зробити 4 лабу по процесу UC-05 переказ за iban, там можна обрати одну форму — activity, bpmn або машину станів. головне щоб були розгалуження, мінімум одна паралельна гілка (fork/join) і повідомлення з реакцією на відповідь і без відповіді

поки не генеруй діаграму, просто порівняй ці три варіанти саме під мій переказ з лаб 1-3 і постав кілька уточнювальних питань

### ші

Коротке порівняння для вашого процесу з Lab 1–3:
- **Activity:** зручні доріжки ролей, але в Mermaid `flowchart` немає стандартних UML `fork`/`join`, а статуси `TRANSFER` змішуються з діями.
- **BPMN 2.0 XML:** стандартні message flow і timer events, але XML із координатами важко рев'ювати як текст і він вибивається з Mermaid-ланцюга.
- **Машина станів (`stateDiagram-v2`):** напряму відповідає `TRANSFER.status` із ER Lab 1, дозволяє формально перевірити досяжність станів і guard-и, а паралельність показується через `fork`/`join` і ортогональні регіони складеного стану (`--`).

Уточнювальні питання:
1. Яку форму обираєте і як покажете ролі?
2. Чи мають усі збережені стани точно збігатися з `TRANSFER.status` із Lab 1?
3. Що робити, якщо клієнт вводить код уже після `expiresAt`, але `ExpiryScheduler` ще не встиг спрацювати?
4. Чи чекає процес підтвердження доставки push-сповіщень після `COMPLETED`/`REJECTED`/`CANCELLED`?

---

### я (відповіді)

1. беру машину станів в mermaid stateDiagram-v2, бо статуси вже готові в ER, а ролі підпишу прямо на переходах повідомлень (від Клієнта, від ExpiryScheduler і тд), обґрунтую це в adr-0004
2. так, всі 6 статусів TRANSFER.status мають бути один в один
3. якщо клієнт прислав код після expiresAt до планувальника — одразу в codeChoice перевіряємо now >= expiresAt і переводимо в CANCELLED (EXPIRED)
4. ні, push іде без очікування як в adr-0003, після нього процес закінчується

я написав spec.md, давай згенеруй першу версію process.mmd

---

### я (промпт 1 - генерація v1) {#prompt-1}

за моїм lab4-process/spec.md і моделями з lab1-3 зроби mermaid stateDiagram-v2 у файлі process.mmd. збережені стани тільки з TRANSFER.status, повідомлення з значком ✉, розгалуження через <<choice>>, паралельні перевірки і push через <<fork>>/<<join>>

### ші

Ось перша версія `lab4-process/process.mmd` (ключові блоки):

```mermaid
stateDiagram-v2
    state checksFork <<fork>>
    state checksJoin <<join>>
    state codeChoice <<choice>>
    state notifyFork <<fork>>
    state notifyJoin <<join>>

    checksFork --> BalanceCheck
    checksFork --> DailyLimitCheck
    checksFork --> HolderLimitCheck
    BalanceCheck --> REJECTED : [amount > balance]
    BalanceCheck --> checksJoin : [OK]
    DailyLimitCheck --> checksJoin : OK або DAILY_LIMIT_EXCEEDED
    HolderLimitCheck --> checksJoin : OK або SPENDING_LIMIT_EXCEEDED
    checksJoin --> checksChoice

    AWAITING_CONFIRMATION --> codeChoice : ✉ confirmTransfer(code) від Клієнта

    codeChoice --> CANCELLED : [now ≥ expiresAt] / CONFIRMATION = EXPIRED
    codeChoice --> PROCESSING : [now < expiresAt і hash(code) = codeHash] / CONFIRMATION = CONFIRMED
    codeChoice --> AWAITING_CONFIRMATION : [невірний код, attemptsLeft > 1] / attemptsLeft − 1
    codeChoice --> CANCELLED : [невірний код, attemptsLeft = 1] / attemptsLeft = 0, CONFIRMATION = FAILED

    COMPLETED --> notifyFork
    notifyFork --> NotifyInitiator : ✉ sendPush → Ініціатор
    notifyFork --> NotifyRecipient : ✉ sendPush → Отримувач
    NotifyInitiator --> notifyJoin
    NotifyRecipient --> notifyJoin
    notifyJoin --> [*]
```

---

### я (фідбек 1 і промпт 2) {#feedback-1}

короче перевірив v1 і перше що кинулось в очі — зі стану AWAITING_CONFIRMATION є тільки перехід по confirmTransfer(code). тобто якщо клієнт взагалі не введе смс код то процес зависне назавжди, хоча у нас по FR-13 і S3/2 є таймаут 5 хв від ExpiryScheduler

додав у spec.md колонку «Якщо відповіді немає» і критерій AC-4. перегенеруй process.mmd з переходом по expireOverdue() і приміткою біля AWAITING_CONFIRMATION

### ші

Додав перехід за таймаутом із `AWAITING_CONFIRMATION` та примітку про `FR-07` згідно з `AC-4`:

```mermaid
    AWAITING_CONFIRMATION --> codeChoice : ✉ confirmTransfer(code) від Клієнта
    AWAITING_CONFIRMATION --> CANCELLED : ✉ expireOverdue() від ExpiryScheduler [now ≥ expiresAt, відповіді немає] / CONFIRMATION = EXPIRED
```

---

### я (фідбек 2 і промпт 3) {#feedback-2}

далі почав перевіряти guard-и на codeChoice і побачив баг: у гілках невірного коду (`[невірний код, attemptsLeft > 1]` і `[невірний код, attemptsLeft = 1]`) взагалі немає умови `now < expiresAt`. тобто якщо код прострочений і при цьому ще й невірний то одночасно підходять і `[now ≥ expiresAt]` і гілка невірного коду, guard-и перетинаються

я уточнив AC-3 у spec.md щоб усі guard-и були строго взаємовиключні і обидві гілки невірного коду мали `now < expiresAt і hash(code) ≠ codeHash`. перегенеруй process.mmd

### ші

Виправив усі 4 guard-и у `codeChoice` згідно з `AC-3` — тепер перетинів немає:

```mermaid
    codeChoice --> CANCELLED : [now ≥ expiresAt] / CONFIRMATION = EXPIRED
    codeChoice --> PROCESSING : [now < expiresAt і hash(code) = codeHash] / CONFIRMATION = CONFIRMED
    codeChoice --> AWAITING_CONFIRMATION : [now < expiresAt і hash(code) ≠ codeHash і attemptsLeft > 1] / attemptsLeft − 1 ✉ «лишилося N спроб» → Клієнт
    codeChoice --> CANCELLED : [now < expiresAt і hash(code) ≠ codeHash і attemptsLeft = 1] / attemptsLeft = 0, CONFIRMATION = FAILED
```

---

### я (фідбек 3 і промпт 4) {#feedback-3}

і третя серйозна штука по UML машині станів (тема 12, 12.2.7): зараз fork і join ведуть просто на звичайні плоскі стани верхнього рівня, а в машині станів fork/join мають вести в ортогональні регіони складеного стану (через `--` в stateDiagram-v2). плюс в v1 з BalanceCheck був вихід в REJECTED в обхід join, а це ламає порядок причин FR-05 бо вийде гонка хто перший впав

я переписав AC-5 в spec.md: загорни 3 перевірки в складений стан ParallelChecks з 3 ортогональними регіонами (через `--`) і 2 push-сповіщення в складений стан ParallelNotify з 2 ортогональними регіонами, щоб fork заходив у регіони а вихід був тільки через join. паралельні гілки не прибирай, перегенеруй process.mmd

### ші

Перегенерував `lab4-process/process.mmd` згідно з `AC-5` (UML 12.2.7) — обидві паралельні ділянки оформлено як складені стани з ортогональними регіонами (`--`), вихід із перевірок іде виключно через `checksJoin → checksChoice`:

```mermaid
    state "Паралельні перевірки (FR-03, FR-04)" as ParallelChecks {
        state "Перевірка балансу (FR-03a)" as BalanceCheck
        --
        state "Перевірка денного ліміту (FR-03b)" as DailyLimitCheck
        --
        state "Перевірка ліміту довіреної особи (FR-04)" as HolderLimitCheck
    }

    state "Паралельні push-сповіщення (FR-14)" as ParallelNotify {
        state "Push ініціатору" as NotifyInitiator
        --
        state "Push власнику рахунку отримувача" as NotifyRecipient
    }

    recipientChoice --> checksFork : [рахунок отримувача ACTIVE]
    checksFork --> BalanceCheck
    checksFork --> DailyLimitCheck
    checksFork --> HolderLimitCheck
    BalanceCheck --> checksJoin : OK або INSUFFICIENT_FUNDS
    DailyLimitCheck --> checksJoin : OK або DAILY_LIMIT_EXCEEDED
    HolderLimitCheck --> checksJoin : OK або SPENDING_LIMIT_EXCEEDED (лише TRUSTEE)
    checksJoin --> checksChoice
```

---

### я (перевірка в кінці)

відрендерив process.svg і глянув очима: обидва складені стани з пунктирними ортогональними регіонами норм малюються, guard-и в codeChoice не перетинаються, всі 6 станів TRANSFER.status і повідомлення на місці
