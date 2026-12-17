# Lab 3 — spec: sequence-діаграми для сценаріїв UC-05

Дубчак Денис Олексійович, ІМ-51, варіант 14

## Намір
Показати внутрішню взаємодію системи для кожного сценарію **UC-05 «Здійснити переказ за IBAN»** з Lab 2 (`S1`, `S2`, `S3`): учасників, послідовність викликів, return-повідомлення, activation bars і фрагменти `alt`/`opt`/`loop`/`par`.

## Сценарії (`lab2-requirements/transfer.feature`)
- **S1** (`seq-s1-success.mmd`): успішний переказ — `par` перевірок (`FR-03a`/`FR-03b`/`FR-04`), `alt` гонки балансу (`FR-09`/`FR-10`), `alt` + `par` push-сповіщень (`OWNER`/`CO_OWNER`).
- **S2** (`seq-s2-rejected.mmd`): відхилено до коду (`S2/1–S2/4`) — `alt` активність отримувача (`S2/4`), `par` перевірок, `opt` `role = TRUSTEE` (`S2/3`).
- **S3** (`seq-s3-cancelled.mmd`): скасовано (`S3/1–S3/2`) — зовнішній `alt` для `S3/1` (`loop` спроб + `alt` `FR-11`/`FR-12`) і `S3/2` (`loop` `ExpiryScheduler` + `opt` прострочення `FR-13`).

## Учасники
| Учасник | Роль | Дані (ER Lab 1) |
|---|---|---|
| `Клієнт` | актор (`OWNER` / `CO_OWNER` / `TRUSTEE`) | `CLIENT` |
| `MobileApp` | мобільний клієнт | — |
| `TransferAPI` | REST-вхід (`submitTransfer`, `confirmTransfer`) | — |
| `TransferService` | оркеструє переказ, змінює `TRANSFER.status` і `rejectReason` | `TRANSFER` |
| `LimitService` | денний ліміт рахунку та ліміт довіреної особи | `ACCOUNT.dailyTransferLimit`, `ACCOUNT_HOLDER.spendingLimit` |
| `ConfirmationService` | видає й перевіряє SMS-код | `CONFIRMATION` |
| `ExpiryScheduler` | кожні 30 с ініціює прострочення кодів (`FR-13`: ≤ 60 с) | — |
| `NotificationService` | створює й надсилає push | `NOTIFICATION` |
| `AccountRepository` | доступ до рахунків, прав і проводок | `ACCOUNT`, `ACCOUNT_HOLDER`, `LEDGER_ENTRY` |
| `TransferRepository` | доступ до переказів і отримувачів | `TRANSFER`, `PAYEE` |
| `ConfirmationRepository` | доступ до підтверджень | `CONFIRMATION` |
| `SmsGateway`, `PushProvider` | зовнішні шлюзи (не актори UC) | — |

## Критерії прийняття
- **AC-1** Окрема sequence-діаграма на кожен сценарій `S1–S3`; у кожній ≥ 1 фрагмент `alt`/`opt`/`loop`, загалом є й `par`.
- **AC-2** Кроки збігаються з Gherkin і EARS Lab 2; статуси й причини (`CONFIRMATION_FAILED`, `CONFIRMATION_EXPIRED` тощо) взяті дослівно з ER Lab 1; синхронні виклики мають return, SMS/push/події — асинхронні (`-)`).
- **AC-3** Усі `*.svg` згенеровано з `*.mmd` через `#TOOLS/render.py` без ручних правок.
- **AC-4** Назви сервісів і репозиторіїв відповідають ER (`Confirmation`, не `Otp`), у підписі кожного репозиторію вказано його сутності; колонка «Дані (ER)» заповнена для всіх сховищ.
- **AC-5** Activation bar учасника, що працює в кількох гілках `alt`/`opt`, відкривається до фрагмента й закривається після `end`; однакові сервіси (`LimitService`) у `S1` і `S2` роблять однакові запити до репозиторіїв (`sumCompletedToday`, `findHolder`).
- **AC-6** Кожен рядок `Examples` із `S2` і `S3` має окрему гілку на діаграмі.
