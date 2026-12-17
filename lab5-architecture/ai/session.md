# лог чату з ші по лабі 5 (компонентна архітектура)

Дубчак Денис, ІМ-51, варіант 14

---

### я (запит 1 - аналіз архітектури і нотації)

остання 5 лаба — компонентна діаграма банківського застосунку, має звести докупи все з лаб 1-4 (ER, UC/EARS/NFR, sequence і машину станів). тільки для 5 лаби треба справжня UML компонентна нотація з компонентами, портами, provided (lollipop) і required (socket), тобто не mermaid flowchart а PlantUML

поки діаграму не генеруй, глянь на лаби 1-4 і постав кілька питань що треба уточнити по стилю бекенду, модулях і зовнішніх інтеграціях

### ші

Проаналізував артефакти Lab 1–4. Ось 4 питання, які варто зафіксувати у `spec.md` перед генерацією `components.puml`:

1. **Організація бекенду:** робимо модульний моноліт на одній PostgreSQL (за `NFR-08` локальна транзакція і `NFR-03` 50 переказів/с) чи окремі мікросервіси? Якщо модульний моноліт, як покажемо модулі — вертикальними пакетами (`package`)?
2. **REST API:** об'єднуємо REST-вхід в один компонент (`BankingRestAPI`) чи малюємо три окремі контролери?
3. **Асинхронна подія `publishStatusChanged`:** у Lab 3 `TransferService` кидає подію в `NotificationService` асинхронно. Показуємо її окремою пунктирною стрілкою `«event»` (Тема 11.8)?
4. **Інтерфейси до репозиторіїв:** чи потрібні lollipop-інтерфейси на кожному внутрішньому репозиторії всередині модуля, якщо заміна БД не планується (Тема 11.3)?

---

### я (відповіді)

1. беремо модульний моноліт з однією PostgreSQL 16 (обґрунтую в adr-0005), і на діаграмі покажемо 5 доменних модулів пакетами: Auth, Accounts, Transfers, Confirmation, Notifications
2. REST API краще назвати одним компонентом BankingRestAPI щоб не ліпити через слеш три назви, і окремо IncomingPaymentAdapter для вхідних переказів СЕП (UC-11)
3. так, publishStatusChanged покажемо пунктиром з «event»
4. на внутрішніх репозиторіях всередині свого модуля lollipop-и не потрібні, просто стрілка залежності від сервісу до репозиторію, а lollipop/socket залишимо на міжмодульних інтерфейсах, портах і зовнішніх системах

записав свій spec.md, давай згенеруй першу версію components.puml

---

### я (промпт 1 - генерація v1) {#prompt-1}

зроби UML компонентну діаграму в PlantUML (lab5-architecture/components.puml) за моїм spec.md і моделями lab1-4. використай component, interface (lollipop і socket), portin/portout, межу системи через rectangle і модульний моноліт пакетами

### ші

Ось перша версія `lab5-architecture/components.puml` (ключові фрагменти):

```plantuml
@startuml
rectangle "«system» Мобільний банківський застосунок" as SYS {
    component "MobileApp" as App
    component "Core Backend" as BE {
        component "BankingRestAPI" as API
        component "TransferService" as TS
        component "AccountService" as ACC
        component "ConfirmationService" as CS
        component "NotificationService" as NS
        component "SmsGateway" as SMS
        component "PushProvider" as PUSH
        component "Платіжна система" as PAY

        interface "ISms" as ISms
        interface "INotify" as INot

        TS -( ISms
        TS -( INot
        ISms -- SMS
        INot -- NS
    }
}
@enduml
```

---

### я (фідбек 1 і промпт 2) {#feedback-1}

подивився цю першу версію і тут відразу три промахи по попередніх лабах:
1) ти провів залежність `TS -( ISms`, тобто TransferService сам шле смс, хоча в sequence S1 (лаба 3) смс відправляє ConfirmationService
2) ти зробив `TS -( INot` як звичайну синхронну залежність, а в sequence `publishStatusChanged` це асинхронна подія — за темою 11.8 її треба показувати пунктиром зі стереотипом `«event»`
3) в лабі 2 на UC діаграмі є `UC-09 «include» UC-06` (надання довіреного доступу підтверджується смс), тобто AccountService теж має вимагати інтерфейс `IConfirmation`, а ти цього не показав

я уточнив таблицю модулів і додав критерій AC-4 в spec.md. перегенеруй components.puml щоб це пофіксити

### ші

Оновив залежності в `components.puml` відповідно до `AC-4`:
- Прибрав `TS -( ISms`, залишив `ISms` тільки для `ConfirmationService` (через вихідний порт `smsOut`).
- Замінив `TS -( INot` на окремий маршрут асинхронної події:
```plantuml
TS ..> NS : «event»\npublishStatusChanged()
```
- Додав required-залежність `AccountService` від `IConfirmation` для `UC-09`:
```plantuml
ACC -down-( IConf : UC-09 include UC-06
```

---

### я (фідбек 2 і промпт 3) {#feedback-2}

ще одна штука — у v1 ти запхав SmsGateway, PushProvider і Платіжну систему прямо всередину `SYS`, і не додав BankID НБУ для реєстрації (UC-01). це зовнішні системи, вони мають бути за межею нашої системи і підключатись через порти `portin`/`portout`

плюс розклади всередині `Core Backend` сервіси й репозиторії по 5 пакетах модульного моноліту (Auth, Accounts, Transfers, Confirmation, Notifications), щоб відповідало ADR-0005, і не вішай зайві lollipop на репозиторії всередині свого модуля

додав AC-5 і уточнив AC-2 в spec.md, перегенеруй components.puml

### ші

Перегенерував `components.puml` згідно з `AC-2` і `AC-5`:
- Розбив `Core Backend` на 5 пакетів (`Модуль Auth`, `Модуль Accounts`, `Модуль Transfers`, `Модуль Confirmation`, `Модуль Notifications`) із прямими залежностями `сервіс ..> репозиторій` усередині модуля та lollipop/socket на міжмодульних інтерфейсах.
- Виніс `SmsGateway`, `PushProvider`, `Платіжну систему СЕП НБУ` та `BankID НБУ` у зовнішній блок `rectangle "Зовнішні системи (поза межею)" as EXT`, підключений через порти `restIn`, `sepIn`, `smsOut`, `pushOut`, `idpOut`.

---

### я (фідбек 3 і промпт 4) {#feedback-3}

і останнє — в діаграмі взагалі нема `ExpiryScheduler` і інтерфейсу `IExpiry`. а в нас і в лабі 3 (S3/2) і в машині станів лаби 4 перехід `AWAITING_CONFIRMATION -> CANCELLED` запускається саме подією `expireOverdue()` від `ExpiryScheduler`

додав `ExpiryScheduler` в spec.md і критерій AC-6, перегенеруй фінальний components.puml

### ші

Додав `ExpiryScheduler` у пакет `Модуль Confirmation` та інтерфейс `IExpiry` у `ConfirmationService`:

```plantuml
package "Модуль Confirmation" as modConf {
    component "ConfirmationService\n(UC-06)" as CS
    component "ExpiryScheduler\n(кожні 30 с, FR-13)" as SCH
    component "ConfirmationRepository\n(CONFIRMATION)" as CR
    CS ..> CR
}
IExp -down- CS
SCH -down-( IExp : expireOverdue()
```

---

### я (перевірка в кінці)

відрендерив components.svg через PlantUML і перевірив на картинці: компоненти, порти, lollipop/socket, 5 пакетів модульного моноліту, подія publishStatusChanged пунктиром і всі зовнішні системи за межею читаються нормально, перетинів нема
