# Моделювання ПЗ — лабораторні роботи 1–5

**Автор:** Дубчак Денис Олексійович, група ІМ-51, варіант 14.
**Домен:** мобільний банківський застосунок для фізичних осіб (детальніше — у [lab1-er/README.md](lab1-er/README.md)).

Усі п'ять робіт описують один домен і утворюють узгоджений ланцюг моделей.

| # | Робота | Модель і нотація | Точка входу для рев'ю |
|---|---|---|---|
| 1 | Дані | ER-модель (Mermaid `erDiagram`) | [lab1-er/DEFENSE.md](lab1-er/DEFENSE.md) |
| 2 | Вимоги | Use Case, Gherkin, EARS, NFR, трасування | [lab2-requirements/DEFENSE.md](lab2-requirements/DEFENSE.md) |
| 3 | Взаємодія | Sequence-діаграми сценаріїв UC-05 (Mermaid) | [lab3-sequence/DEFENSE.md](lab3-sequence/DEFENSE.md) |
| 4 | Процес | Машина станів переказу (Mermaid `stateDiagram-v2`) | [lab4-process/DEFENSE.md](lab4-process/DEFENSE.md) |
| 5 | Архітектура | UML Component Diagram (PlantUML `components.puml`) | [lab5-architecture/DEFENSE.md](lab5-architecture/DEFENSE.md) |

## Структура кожної роботи
- `spec.md` — специфікація (≤ 1 стор.): намір, сутності/кроки, критерії прийняття `AC-n`.
- `*.mmd` / `*.puml` → `*.svg` — декларативна модель та її автоматичний рендер.
- `audit.md` — аудит першої версії моделі (виходу AI), топ-3 розбіжності й перевірка після виправлень.
- `ai/session.md` — дослівний лог чату з AI (питання, відповіді, промпти, фідбек).
- `adr/` — ключове рішення у форматі MADR (`ADR-0001`…`ADR-0005`).
- `DEFENSE.md` — стислий захист роботи (1 стор.).

## Рендер діаграм
Усі `.mmd` (Mermaid) і `.puml` (PlantUML) рендеряться в SVG поруч із джерелом командою:
```bash
python "#TOOLS/render.py"
```
(для `.mmd` потрібен Node.js з `@mermaid-js/mermaid-cli`, для `.puml` — Java і `#TOOLS/plantuml.jar`).
