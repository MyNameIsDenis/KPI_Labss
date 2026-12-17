# Lab 3 — аудит sequence-діаграм

Перевіряв перші версії `seq-s1-success.mmd`, `seq-s2-rejected.mmd`, `seq-s3-cancelled.mmd` від ШІ ([промпт 1](ai/session.md#prompt-1)) проти `spec.md`, ER Lab 1 і Gherkin/EARS Lab 2. Виправляв зміною `spec.md` і перегенерацією.

## Топ-3 розбіжності

| # | Що було не так у v1 | Слід у чаті | Що змінив у `spec.md` | Коміт |
|---|---|---|---|---|
| 1 | `OtpService`/`OtpRepository` замість термінів ER (`CONFIRMATION`); не було списку сутностей у підписах репозиторіїв і в колонці «Дані (ER)» для 3 репозиторіїв | [промпт 1](ai/session.md#prompt-1) → [фідбек 1](ai/session.md#feedback-1) | Заповнив колонку ER для всіх репозиторіїв і додав **AC-4** | `TODO_LAB3_FIX1` |
| 2 | У `S1` activation bar `AccountRepository` обривався в першій гілці `alt`; крім того, `checkDailyLimit`/`checkHolderLimit` у `S1` не зверталися до `sumCompletedToday`/`findHolder`, хоча в `S2` звертаються | [промпт 1](ai/session.md#prompt-1) → [фідбек 2](ai/session.md#feedback-2) | Уточнив **AC-5** (activation bars після `end` + однакова робота `LimitService` у `S1`/`S2`) | `TODO_LAB3_FIX2` |
| 3 | У `S3` не було гілки `S3/2` (код прострочено за 5 хв, `FR-13`) та `ExpiryScheduler` | [промпт 1](ai/session.md#prompt-1) → [фідбек 3](ai/session.md#feedback-3) | Додав `ExpiryScheduler` і **AC-6** | `TODO_LAB3_FIX3` |

## Перевірка після виправлень
- **Учасники ↔ ER:** кожен сервіс і репозиторій прямо прив'язаний до сутностей ER Lab 1; причини `CONFIRMATION_FAILED` і `CONFIRMATION_EXPIRED` тепер зафіксовані і в ER (`TRANSFER.rejectReason`), і в `FR-12`/`FR-13` Lab 2.
- **Узгодженість `S1` і `S2`:** у `seq-s1-success.mmd` `LimitService` тепер так само викликає `sumCompletedToday` і `findHolder`, як у `seq-s2-rejected.mmd`; push у `S1` враховує `OWNER / CO_OWNER` (`FR-14`).
- **Gherkin / EARS:** усі 3 сценарії й усі 6 рядків `Examples` (`S2/1–S2/4`, `S3/1–S3/2`) мають відповідні гілки; `FR-07` як інваріант не виноситься в кроки.
- **Activation bars і рендери:** усі activation bars закриваються після `end`; усі три `.svg` перерендерено з оновлених `.mmd`.
