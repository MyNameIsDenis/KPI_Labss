# DEFENSE — Lab 3: sequence-діаграми UC-05

Дубчак Денис Олексійович, ІМ-51, варіант 14

## 1. Намір і критерії
Деталізував внутрішню взаємодію системи для кожного сценарію **UC-05 «Здійснити переказ за IBAN»** з Lab 2: [S1 успіх](seq-s1-success.svg) · [S2 відхилено](seq-s2-rejected.svg) · [S3 скасовано](seq-s3-cancelled.svg). Критерії **AC-1…AC-6** зафіксовані в [spec.md](spec.md).

## 2. Топ-3 розбіжності, які знайшов і виправив ([audit.md](audit.md))
| # | Розбіжність у v1 | Пункт `spec.md` | Слід AI | Коміт |
|---|---|---|---|---|
| 1 | `OtpService`/`OtpRepository` замість `CONFIRMATION` і порожня колонка ER для репозиторіїв | «Учасники» + **AC-4** | [фідбек 1](ai/session.md#feedback-1) | `TODO_LAB3_FIX1` |
| 2 | Activation bar `AR` обривався всередині `alt` у `S1`, а `checkDailyLimit`/`checkHolderLimit` у `S1` пропускали виклики `sumCompletedToday`/`findHolder` | **AC-5** | [фідбек 2](ai/session.md#feedback-2) | `TODO_LAB3_FIX2` |
| 3 | У `S3` не було гілки прострочення `S3/2` (`FR-13`) та `ExpiryScheduler` | `ExpiryScheduler` + **AC-6** | [фідбек 3](ai/session.md#feedback-3) | `TODO_LAB3_FIX3` |

## 3. Ключове рішення ([ADR-0003](adr/0003-async-notifications.md))
Зважив синхронні послідовні виклики, асинхронні повідомлення з `par`-перевірками та окремий брокер. Обрав **асинхронні SMS/push (`-)`) + `par` перевірок**, щоб виконувати `NFR-04` (`p95 ≤ 1–2 с`) і не залежати від збоїв push-провайдера, не додаючи зайвий брокер при навантаженні `NFR-03` (50 переказів/с).

Деталізація сценаріїв: `S1` — `par` перевірок із запитами до `TR`/`AR`, `alt` `FR-09`/`FR-10`, `alt`+`par` push (`OWNER`/`CO_OWNER`); `S2` — `alt` неактивного отримувача (`S2/4`), `par` перевірок, `opt` `TRUSTEE`; `S3` — `alt` `S3/1`/`S3/2` із циклом спроб і циклом `ExpiryScheduler`.

## 4. Перевірка: узгодженість із ER (Lab 1) і сценаріями (Lab 2)
- Усі репозиторії явно перелічують свої сутності ER; причини `CONFIRMATION_FAILED` і `CONFIRMATION_EXPIRED` узгоджені з переліком `TRANSFER.rejectReason` у `lab1-er/model.mmd` та `FR-12`/`FR-13` у `lab2-requirements/requirements.md`.
- Кожен крок Gherkin і кожен рядок `Examples` перевірено проти викликів і гілок ([audit.md](audit.md)); усі `.svg` відповідають фінальним `.mmd`.

Лог роботи з AI: [ai/session.md](ai/session.md).
