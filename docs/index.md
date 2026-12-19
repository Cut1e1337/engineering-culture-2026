# Бронювання аудиторій: документація

Сервіс, через який викладачі й старости подають заявки на аудиторію, а
диспетчер їх підтверджує. Код, issue і релізи:
[репозиторій на GitHub](https://github.com/Cut1e1337/engineering-culture-2026).

## Для того, хто запускає сервіс

- [Runbook](runbook.md): запуск, перевірка, логи, відкат.
- [Відкат v0.1.1 до v0.1.0](rollback.md): як це вже робилось і скільки зайняло.
- [Postmortem 2026-12-19: 500 на списку](postmortems/2026-12-19-list-window-500.md).
- [SLO і error budget](slo.md)
- [Onboarding в обидва боки](onboarding.md)
- [Метрики DORA](metrics.md) і [ретро](retro.md).: що обіцяємо і що робимо, коли не тримаємо.
- [Безпека](security.md): модель загроз, витік ключа, залежності.

## Для того, хто змінює код

- [Пайплайн CI](ci.md): що перевіряється на кожному pull request.
- Архітектурні рішення:
  - [0001. Ruff як лінтер і форматер](adr/0001-ruff-as-formatter.md)
  - [0002. Розрахунок вартості як чотири кроки](adr/0002-pricing-steps-and-constants.md)
  - [0003. Документація як код на GitHub Pages](adr/0003-docs-as-code-on-pages.md)
- [Рев'ю патча асистента](ai-review.md) і [журнал роботи з AI](ai-log/2026-12-19-reports-patch.md).
- [Журнал рев'ю](review-log.md): чужі pull request, які я рев'ював.
