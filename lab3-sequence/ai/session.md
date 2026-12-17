# лог чату з ші по лабі 3 (sequence діаграми)

Дубчак Денис, ІМ-51, варіант 14

---

### я (запит 1 - аналіз сценаріїв)

роблю третю лабу, треба sequence діаграми під кожен сценарій UC-05 з lab2-requirements/transfer.feature (S1, S2, S3) і опираючись на ER з лаби 1. поки діаграми не пиши, глянь на сценарії і постав кілька питань що краще уточнити по учасниках і викликах

### ші

Ось 4 моменти, які варто зафіксувати у `spec.md` перед генерацією діаграм:

1. **SMS та Push:** `TransferService` чекає синхронної відповіді від `SmsGateway` і `PushProvider`, чи відправляє їх асинхронно (`-)`), щоб не порушувати `NFR-04`?
2. **Паралельність перевірок:** баланс (`FR-03a`), денний ліміт (`FR-03b`) і ліміт `TRUSTEE` (`FR-04`) запускаються послідовно чи в `par`?
3. **Таймаут коду (`S3/2`, `FR-13`):** який учасник періодично перевіряє прострочені коди й запускає перехід у `CANCELLED`?
4. **Гонка балансу (`FR-10`):** чи додаємо гілку `alt` для `FR-10` всередині `executeTransfer()` у `S1`?

---

### я (відповіді)

1. sms і push тільки асинхронно, бо інакше при збої push провайдера переказ би падав або гальмував, я це окремо в adr-0003 поясню
2. перевірки в par бо вони незалежні, а далі сервіс бере першу помилку за порядком FR-05
3. для прострочення додаємо ExpiryScheduler який крутиться кожні 30 секунд (вкладається в <= 60 с з FR-13)
4. так, в S1 додаємо alt всередині executeTransfer для FR-09 і FR-10

написав свій spec.md, давай тепер генеруй першу версію трьох діаграм

---

### я (промпт 1 - генерація v1) {#prompt-1}

побудуй три mermaid sequenceDiagram (seq-s1-success.mmd, seq-s2-rejected.mmd, seq-s3-cancelled.mmd) за моїм lab3-sequence/spec.md, transfer.feature, requirements.md і lab1-er/model.mmd. з autonumber, return повідомленнями, activation bars і alt/opt/loop/par

### ші

Згенерував першу версію трьох діаграм. Проблемні фрагменти, що потрапили у v1:

У `seq-s1-success.mmd` v1:
```mermaid
    participant OS as OtpService
    participant OR as OtpRepository
    ...
    and FR-03b денний ліміт рахунку
        TS->>+LS: checkDailyLimit(sourceAccountId, amount)
        LS-->>-TS: OK
    ...
    TS->>+AR: executeTransfer(transferId, sourceAccountId, recipientAccountId, amount)
    alt amount ≤ balance (FR-09)
        AR->>AR: insert LEDGER_ENTRY DEBIT і CREDIT
        AR-->>-TS: POSTED
        TS->>+TR: updateStatus(transferId, COMPLETED, completedAt)
        TR-->>-TS: ok
    else баланс змінився (FR-10)
        AR-->>TS: INSUFFICIENT_FUNDS
```

У `seq-s3-cancelled.mmd` v1 був лише `loop` для тричі невірного коду (`S3/1`), без гілки прострочення `S3/2` (`FR-13`).

---

### я (фідбек 1 і промпт 2) {#feedback-1}

перевірив першу версію і відразу бачу нестиковку з ER лаби 1: ти назвав сервіс і репозиторій OtpService і OtpRepository, але в мене в ER немає сутності OTP, там CONFIRMATION. плюс не підписано які сутності ER обслуговує кожен репозиторій (я і сам у таблиці учасників в spec забув заповнити колонку для репозиторіїв)

я доповнив таблицю в spec.md для всіх репозиторіїв і додав критерій AC-4. перегенеруй діаграми з ConfirmationService і ConfirmationRepository і підписами сутностей

### ші

Оновив учасників і виклики у всіх трьох діаграмах відповідно до `AC-4`:

```mermaid
    participant AR as AccountRepository<br/>(ACCOUNT, ACCOUNT_HOLDER, LEDGER_ENTRY)
    participant TR as TransferRepository<br/>(TRANSFER, PAYEE)
    participant CS as ConfirmationService
    participant CR as ConfirmationRepository<br/>(CONFIRMATION)
    participant NS as NotificationService<br/>(NOTIFICATION)
```

Усі методи переведено на `issueConfirmation`, `saveConfirmation`, `verifyCode`, `findConfirmation`.

---

### я (фідбек 2 і промпт 3) {#feedback-2}

ще дві штуки в S1 знайшов:
1) всередині alt в executeTransfer ти закрив activation bar AccountRepository в першій гілці (`AR-->>-TS: POSTED`), тобто для гілки else (FR-10) смуга вже обірвалась
2) в S1 у блоці par перевірки checkDailyLimit і checkHolderLimit не звертаються до TransferRepository (`sumCompletedToday`) і AccountRepository (`findHolder`), хоча в S2 вони це роблять. якось нелогічно що той самий сервіс в S1 і S2 працює по-різному

додав в spec.md критерій AC-5 про activation bars і узгодженість викликів, перегенеруй seq-s1-success.mmd

### ші

Перегенерував `seq-s1-success.mmd`:
- Додав виклики `LS->>+TR: sumCompletedToday(sourceAccountId, Europe/Kyiv)` та `LS->>+AR: findHolder(clientId, sourceAccountId)` у блок `par`, щоб логіка збігалася з `S2`.
- Прибрав деактивацію з внутрішніх гілок `alt` і виніс `deactivate AR` після `end`:
```mermaid
    TS->>+AR: executeTransfer(transferId, sourceAccountId, recipientAccountId, amount) — атомарна транзакція
    alt amount ≤ balance (FR-09)
        AR->>AR: insert LEDGER_ENTRY DEBIT і CREDIT, update balance обох рахунків
        AR-->>TS: POSTED
        TS->>+TR: updateStatus(transferId, COMPLETED, completedAt)
        TR-->>-TS: ok
    else баланс змінився між перевіркою і проведенням (FR-10)
        AR-->>TS: INSUFFICIENT_FUNDS — rollback, проводок немає
        TS->>+TR: updateStatus(transferId, REJECTED, INSUFFICIENT_FUNDS)
        TR-->>-TS: ok
    end
    deactivate AR
```

---

### я (фідбек 3 і промпт 4) {#feedback-3}

і третє — в seq-s3-cancelled.mmd взагалі пропав рядок S3/2 з transfer.feature де код прострочується через 5 хв, там лишились тільки 3 невірні спроби. треба додати зовнішній alt для S3/1 і S3/2 з циклом ExpiryScheduler і причинами CONFIRMATION_FAILED і CONFIRMATION_EXPIRED як ми зафіксували в ER і FR-12/FR-13

я додав AC-6 в spec.md, перегенеруй seq-s3-cancelled.mmd

### ші

Перегенерував `seq-s3-cancelled.mmd` за `AC-6` — додав зовнішній `alt` для `S3/1` і `S3/2` з `ExpiryScheduler`:

```mermaid
    else S3/2 — код не введено протягом 5 хв (FR-13)
        loop кожні 30 с
            SCH->>+CS: expireOverdue(now)
            CS->>+CR: findPendingExpiredBefore(now)
            CR-->>-CS: [confirmationId] або []
            opt знайдено підтвердження з expiresAt < now
                CS->>+CR: updateStatus(confirmationId, EXPIRED)
                CR-->>-CS: ok
                CS->>+TS: onConfirmationExpired(transferId)
                TS->>+TR: updateStatus(transferId, CANCELLED, CONFIRMATION_EXPIRED)
                TR-->>-TS: ok
                TS-)NS: publishStatusChanged(transferId, CANCELLED, CONFIRMATION_EXPIRED)
                TS-->>-CS: ok
            end
            CS-->>-SCH: done
        end
    end
```

---

### я (перевірка в кінці)

перевірив всі три діаграми, всі activation bars закриваються після end, S1 і S2 тепер узгоджені по sumCompletedToday, причини CONFIRMATION_FAILED і CONFIRMATION_EXPIRED є скрізь в Lab 1-3. рендерю svg
