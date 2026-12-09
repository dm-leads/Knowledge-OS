# Дистилляция: [Максим Храповицкий] DrMax Промптоведение для SEO-стратегов (2026)

- **Волна:** В2
- **Источник:** `D:\Курсы\_текст\[Максим Храповицкий] DrMax Промптоведение для SEO-стратегов (2026) — только текст\`
- **Фокус извлечения:** промпты и порядок работы SEO-стратега с моделью; проверка ответов модели.
- **Разметка:** `[факт: <файл>, <место>]` — сказано в источнике; `[вывод]` — обобщение; `[гипотеза]` — предположение/неподтверждённое; «скоропортящееся — проверить по первоисточнику» — цены, интерфейсы, правила площадок, модели/версии LLM.

---

## Основная книга — `DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt` (ч. 1, стр. 1–18, строки 1–800)

- **Состав книги и связь с базой:** Pocketbook является продолжением 2-й части книги «DrMax: Доказательное SEO 2026» («Введение в промптоведение») и содержит методику работы со сборником из 25 аналитических промптов (плюс сценарии, матрица 30 задач, описания 25 промптов, глоссарий и 5 приложений-чеклистов/шаблонов) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 2–5, 7, 11]`.
- **Позиционирование промптов (рамка работы с LLM):**
  - LLM производят не только полезные выводы, но и «убедительные заблуждения»; промпт — не «готовый отчёт» и не замена специалиста, а инструмент управляемой аналитики и генерации гипотез `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 5, 7]`.
  - Критический разрыв между слабым и сильным пользователем: слабый видит в ответе ИИ готовый отчёт; сильный видит гипотезы, уровень уверенности, пробелы в данных, зоны риска, потенциальные ошибки интерпретации и последствия для стратегии `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 7]`.
  - При подготовке книги автор использовал GPT 5.4 как вспомогательный инструмент (структура, черновики, систематизация) с обязательной ручной проверкой и редактурой (скоропортящееся — проверить по первоисточнику) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 12]`.
- **Где не работает / риски неправильного применения:**
  - Методологически вредно применять сборник без базового владения SEO и без навыка валидации/разделения фактов и гипотез: «иллюзия глубины» красиво оформленного отчёта масштабирует ошибки на уровне стратегии (неверная структура, лишние страницы, потеря месяцев бюджета) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 7–10]`.
  - Анти-паттерн «бесконечные красивые отчёты»: без дисциплины команда производит интеллектуальный шум вместо решений и подменяет стратегию документами `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 10]`.
  - В чувствительных/YMYL нишах (деньги, здоровье, право, безопасность) некритичная интерпретация даёт репутационные и юридические риски `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 10]`.
- **4 проблемы SEO, которые закрывает аналитический блок из 25 промптов:** (1) работа с нишей «вслепую» (широкий инфошум вместо ценного спроса), (2) разрыв между трафиком и бизнесом/монетизацией, (3) грубое деление интента (инфо/коммерч/навиг вместо стадий пути, задач, доверия, терминологии), (4) слабая приоритизация задач `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 15–16]`.
- **Полный перечень 25 аналитических промптов системы:**
  1. Niche Landscape Analyzer 3.0; 2. Market Opportunity Finder 3.0; 3. Search Demand Mapper 3.0; 4. Trend Discovery Prompt 3.0; 5. Audience Problem Finder 3.0; 6. Audience Segmentation Mapper; 7. Jobs-to-Be-Done SEO Mapper 3.0; 8. Buyer Journey Query Mapper 3.0; 9. Niche Terminology & Language Map 3.0; 10. SERP Reality Check; 11. Niche Seasonality Analyzer; 12. Geo & Locale Opportunity Mapper; 13. Commercial Intent Opportunity Finder; 14. White Space Topic Finder; 15. Buyer Journey Query Mapper v.2.1 (базовая версия карты пути покупателя); 16. Platform Ecosystem Analyzer; 17. E-E-A-T & Trust Requirement Scanner; 18. Entity Landscape Builder; 19. Regulatory & Risk Scanner; 20. Linkability Potential Assessor; 21. Niche Entry Difficulty Scorer; 22. Niche Monetization Fit Analyzer; 23. Community Voice Miner; 24. Content Format Fit Analyzer; 25. AI Search Opportunity Scanner `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 14]`.

## Основная книга — `DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt` (ч. 2, стр. 19–33, строки 801–1600)

- **Выбор модели для запуска:**
  - Стратегические аналитические промпты запускать только на самой сильной доступной модели с веб-доступом, большим контекстным окном и высоким лимитом выходных токенов; экономия на модели или длине ответа даёт поверхностные выводы и потерю контекста `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 19]`.
  - Для задач по текущей выдаче, трендам, конкурентам, доверию, гео и ИИ-поиску обязателен веб-доступ `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 19]`.
- **Подготовка входных данных — «Паспорт проекта» и 4 уровня данных:**
  - Минимальный пакет вводных (12 переменных): ниша, география, язык, тип бизнеса, модель монетизации, основной продукт/услуга/категории, ЦА, стадия сайта (новый/растущий/зрелый), приоритетная цель, ключевые конкуренты, ограничения проекта, горизонт планирования `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 20]`.
  - Дополнительные реальные данные: выгрузки GSC и Яндекс Вебмастера, платная реклама, инфо от отдела продаж, частые вопросы поддержки, отзывы клиентов, обсуждения сообществ, внутренний поиск по сайту, текущая структура, приоритетные коммерческие страницы `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 20]`.
  - Единый «паспорт проекта» используется во всех связках, чтобы не возникали противоречия между запусками `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 20–21]`.
  - Входные данные делятся на 4 уровня: (1) подтверждённые факты, (2) внутренние гипотезы команды, (3) рыночные предположения, (4) неизвестные зоны — чтобы модель не принимала гипотезу за факт `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 21]`.
- **Порядок запуска промптов (цепочка) и перенос контекста:**
  - Базовая последовательность: ниша → спрос → аудитория и её проблемы → сегменты и задачи (JTBD) → путь покупателя → язык ниши, выдача, доверие, монетизация, точки роста → только потом контент, архитектура и приоритеты `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 21]`.
  - Передавать между промптами не весь текст ответа целиком, а сжатый «контекстный блок» (смысл без литературщины): подтверждённые выводы, главные гипотезы, приоритетные сегменты, приоритетные кластеры спроса, главные риски, ограничения проекта, что проверить в этом запуске, что нельзя считать доказанным без проверки `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 22–23, 29]`.
- **Снижение галлюцинаций и повышение валидности ответов:**
  - Явные правила достоверности в промпте: разделять факты / гипотезы / логические выводы / предположения (или подтверждённые / вероятные / спекулятивные); не выдумывать цифры, статистику, названия исследований, ссылки; не приписывать свойства конкурентам без проверки; при нехватке данных писать «неизвестно»; указывать уровень уверенности `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 23]`.
  - Четыре приёма повышения валидности: (1) сначала рамка анализа, потом выводы; (2) требовать базу вывода, альтернативные трактовки, степень надёжности и список нужных данных; (3) строгий формат (Подтверждённые наблюдения / Интерпретация / Риски ошибки / Что проверить вручную); (4) «контрольный вопрос» после основного ответа (наиболее уязвимые выводы, сильные допущения, топ-5 тезисов для внешней проверки, риски нехватки входных данных) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 23–24]`.
- **5 уровней перекрёстной проверки результатов:**
  - Уровень 1 — между промптами (конфликт между промптами, напр. большой спрос в #3 vs слабая монетизация в #22, не баг, а сигнал реальной сложности ниши — выносить в блок «аналитические расхождения») `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 24, 27–29]`.
  - Уровень 2 — через реальную выдачу (типы страниц, коммерческие/сравнения/категории, доминирующие типы сайтов) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 24]`.
  - Уровень 3 — через данные проекта (GSC, лиды, CRM, поддержка, платный трафик, поведение текущих страниц) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 24–25]`.
  - Уровень 4 — через живой рынок (отзывы, Reddit, форумы, профильные сообщества, комментарии YouTube, вопросы на маркетплейсах, отзывы конкурентов, разговоры отдела продаж) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 25]`.
  - Уровень 5 — альтернативный запуск / «адвокат дьявола» (перезапуск с жёсткой доказательностью, урезанным числом гипотез, фокусом на одном сегменте или задачей оспорить предыдущие выводы) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 25]`.
- **Интерпретация и перевод в SEO-процесс:**
  - Делить выводы на 4 слоя: почти наверняка верно / вероятно / требует проверки / пока не должно влиять на решения `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 25–26]`.
  - Читать многослойно: «высокий спрос» сам по себе ничего не решает без проверки доступности новому сайту, близости к деньгам, закрытия ИИ-ответом, занятости брендами/агрегаторами и доверительного барьера `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 26]`.
  - Цепочка внедрения: `Аналитика → Решение → Артефакт → Действие`; тест полезности вывода — ответ на вопрос «Что именно мы теперь делаем по-другому в SEO?» (тип страницы, сегмент, стадия пути, тип доверия, цель) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 26–27, 29–30]`.
- **Три уровня готовых связок промптов:**
  - *Минимальная (5 промптов):* #1 Niche Landscape, #3 Search Demand, #10 SERP Reality Check, #21 Entry Difficulty, #22 Monetization Fit `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 28]`.
  - *Рабочая (9 промптов):* #1, #3, #5 Audience Problem, #6 Segmentation, #7 JTBD, #8 Buyer Journey 3.0, #10 SERP Reality Check, #13 Commercial Intent, #24 Content Format Fit `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 28]`.
  - *Расширенная стратегическая (18 промптов):* #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #12, #17, #18, #19, #22, #23, #24, #25 `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 28–29]`.
- **9 запретов («Что нельзя делать»):** слабые модели без актуальных данных; мало входных данных; считать красивый ответ доказанным; не различать факт/гипотезу/интерпретацию; выводы по 1 промпту; не проверять через выдачу и данные проекта; не переносить контекст; не переводить в SEO-артефакты; использовать как генератор текстов `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 30]`.
- **Сценарии 1–2 (начало раздела):**
  - *Запуск нового проекта в РФ (14 промптов):* #1, #2, #3, #5, #6, #7, #8, #9, #10, #17, #21, #22, #24, #25 `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 31]`.
  - *Глобальный рынок (12 промптов):* #1, #2, #3, #4, #9, #12, #16, #17, #18, #21, #22, #25 `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 32]`.

## Основная книга — `DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt` (ч. 3, стр. 33–54, строки 1601–2400)

- **Типовые сценарии 3–12 (готовые связки промптов по номерам):**
  - 3. Поиск точек роста действующего сайта: #1, #2, #3, #5, #8, #10, #13, #14, #20, #22, #24, #25 `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 32–33]`.
  - 4. Наращивание лидов для услуг/B2B: #3, #5, #6, #7, #8, #13, #17, #19, #22, #24, #25 `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 33]`.
  - 5. Перезапуск контент-стратегии: #3, #5, #6, #7, #8, #9, #14, #18, #23, #24, #25 `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 34]`.
  - 6. Выход в новые регионы/города: #3, #9, #11, #12, #16, #17, #19, #21, #22, #24 `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 34–35]`.
  - 7. Поиск коммерческих кластеров в инфо-перегруженной нише: #3, #5, #7, #8, #10, #13, #14, #22, #24, #25 `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 35]`.
  - 8. Заход в сложную/чувствительную к доверию (YMYL) нишу: #1, #3, #5, #9, #10, #17, #19, #21, #22, #25 `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 35–36]`.
  - 9. Темы для быстрого роста слабого/нового сайта: #2, #3, #10, #14, #20, #21, #24, #25 `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 36]`.
  - 10. Усиление SEO через живой язык аудитории: #5, #6, #9, #18, #23, #24, #25 `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 36–37]`.
  - 11. Адаптация под ИИ-поиск: #3, #4, #8, #9, #16, #17, #18, #24, #25 `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 37]`.
  - 12. Стратегический SEO-аудит для клиента/руководства: #1, #3, #5, #8, #10, #17, #21, #22, #24, #25 `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 37–38]`.
- **Разница двух версий Buyer Journey Query Mapper (#8 vs #15):** #8 (v3.0) — для максимальной глубины; #15 (v2.1) — более ранняя, простая и быстрая версия методики или для сравнения подходов между версиями `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 38, 41]`.
- **Матрица применения (30 типовых SEO-задач → Основная + Расширенная связки):** структурирует выбор 2–5 основных промптов + 3–5 расширенных под конкретную задачу (в т.ч. YMYL #10+#17+#19+#21; адаптация под ИИ-поиск #25+#3+#18; проверка «где трафик не совпадает с деньгами» #3+#13+#22; карта сущностей #18+#9+#3; быстрый вход фрилансера #1+#3+#10+#21) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 44–54]`.
- `[вывод]` Во всех 12 сценариях и матрице промпт #3 (Search Demand Mapper) выступает центральным хабом, а #25 (AI Search Opportunity Scanner) включён почти во все сценарии (10 из 12) как сквозной фильтр рисков ИИ-ответов.

## Основная книга — `DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt` (ч. 4, стр. 55–78, строки 2401–3200)

- **Задача 30 матрицы («Минимальный набор перед контент-планом»):** основная связка #3, #5, #8, #24; расширенная #6, #7, #9, #13 `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 54–55]`.
- **Карточки промптов #1–#5 (структура карточек, специфика, связки):**
  - **#1 Niche Landscape Analyzer 3.0:** стартовый master-level слой; разделяет `traffic opportunity`, `monetization opportunity`, `trust complexity`, `entry difficulty`; определяет `semantic core / commercial core / trust core`, `wedge-entry` vs `broad-first`; оптимальная связка из 12 шагов включает внешний промпт `Site Structure Builder` (не входит в 25 промптов данного сборника) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 56–60]`.
  - **#2 Market Opportunity Finder 3.0:** оценивает соотношение спрос / бизнес-ценность / доступность входа / trust feasibility / authority scalability / AI visibility / resource realism; разделяет quick wins, scalable wins, long-game, false promises; выбор стратегии входа (`wedge-first / commercial-first / glossary-first / comparison-first / local-first / AI-first / hybrid`); рекомендуется запускать после #1 и базовой оценки спроса/SERP/монетизации/доверия (#11-й шаг в 12-шаговой связке) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 61–65]`.
  - **#3 Search Demand Mapper 3.0:** разделяет `raw volume` и `usable demand`; выявляет `misleading / vanity / false-opportunity demand`; раскладывает спрос по слоям (`informational, definitional, problem-solving, commercial, comparison, transactional, local, support, retention-driven`); упоминает внешние промпты `Site Structure Builder` и `Revenue-Focused Content Planner` `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 66–69]`.
  - **#4 Trend Discovery Prompt 3.0:** разделяет `durable/structural trends`, `emerging`, `cyclical`, `hype waves`, `weak signals`; распределяет на `act on now / monitor / ignore` по горизонтам near/mid/long-term; защита от hype chasing `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 70–74]`.
  - **#5 Audience Problem Finder 3.0:** разделяет `surface symptoms` и `underlying problems`, 5 классов проблем (`informational, commercial, implementation, support, perception`), выявляет разрыв языка бренда и аудитории, даёт `problem language` для H1/intros/FAQs/CTA `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 75–78]`.

## Основная книга — `DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt` (ч. 5, стр. 79–101, строки 3201–4000)

- **Карточки промптов #6–#10:**
  - **#6 Audience Segmentation Mapper:** делит аудиторию на сегменты по ценности, зрелости, боли, языку, trust sensitivity, срочности, бюджету; выявляет overlooked / underserved / false segments; уходит от «усреднённой ЦА» к segment-led SEO (отдельные use-case, industry, local, comparison, FAQ-слои); упоминает внешний промпт `Conversion Copy Angle Planner` `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 80–84]`.
  - **#7 Jobs-to-Be-Done SEO Mapper 3.0:** разделяет 7 типов работ (`functional, emotional, social, switching, validation, implementation, retention jobs`); отличает `symptom search` от `progress-seeking behavior`; переводит рынок из `topic map` в `progress map` `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 85–89]`.
  - **#8 Buyer Journey Query Mapper 3.0:** раскладывает запросы по стадиям `awareness, evaluation, comparison, decision, onboarding, support, retention`; ищет разрывы (`bridge-page needs`) между инфо-контентом и коммерческими страницами, строит логику внутренней перелинковки и определяет, где ИИ-поиск сжимает клик, а где клик критичен `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 90–94]`.
  - **#9 Niche Terminology & Language Map 3.0:** картирует 6 слоёв языка (`official, market, user, expert, community, commercial`), разделяет термины на `mainstream / emerging / outdated / ambiguous / misleading`; выявляет `brand-language mismatch`, точки для глоссария, definition/disambiguation pages и high-value modifiers `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 95–99]`.
  - **#10 SERP Reality Check:** отделяет «в нише есть спрос» от «в нише реально можно ранжироваться»; оценивает доминирование брендов, агрегаторов, маркетплейсов, медиа и UGC; даёт вердикт `go / selective go / no-go` для нового/слабого сайта и список неподходящих стратегий для раннего этапа `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 100–101]`.

## Основная книга — `DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt` (ч. 6, стр. 102–124, строки 4001–4800)

- **Карточки промптов #11–#16:**
  - **#11 Niche Seasonality Analyzer:** разделяет `evergreen / seasonal / cyclical / event-driven / spike-driven` спрос; определяет lead time публикации/обновления (за 1–6 месяцев до пика) и тип страниц (сезонные лендинги, evergreen, annual refresh); в связке упоминается внешний промпт `Content Calendar Generator` `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 102–105]`.
  - **#12 Geo & Locale Opportunity Mapper:** отличает перевод от реальной локализации под спрос/интент; определяет выбор архитектуры (country / regional / city / location pages, поддомены/подпапки/языковые версии, national vs local SEO) и локальные SERP-паттерны (local pack, карты, каталоги, агрегаторы) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 106–109]`.
  - **#13 Commercial Intent Opportunity Finder:** разделяет `soft commercial / strong commercial / transactional / post-purchase` слои; отличает `traffic opportunity` от `revenue opportunity`; связывает деньги с типами страниц (service/category/landing/comparison/BOFU-статьи) и supporting content вокруг money pages; упоминает внешние `Keyword Clustering`, `Content Funnel Builder` `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 110–113]`.
  - **#14 White Space Topic Finder:** ищет реальные gaps (слабый intent match, слабая глубина/локализация/сегментация, устаревший контент у конкурентов) и предупреждает о рисках `false gaps / low-value topics / thin opportunities / misread SERP intent`; упоминает внешний `Competitor Landscape Analyzer` `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 114–117]`.
  - **#15 Buyer Journey Query Mapper v.2.1:** базовая версия воронки (`awareness, consideration, decision, purchase, onboarding, retention, advocacy`); упоминает внешний `Search Intent Classifier` `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 118–121]`.
  - **#16 Platform Ecosystem Analyzer:** строит multi-surface presence (Google/поиск, YouTube, Reddit, TikTok, LinkedIn, Pinterest, маркетплейсы, App Store, review-площадки, AI assistants); определяет, какой контент живёт на сайте, а какой на внешних платформах, и какие платформы перехватывают спрос и влияют на LLM retrieval / AI citations `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 122–124]`.

## Основная книга — `DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt` (ч. 7, стр. 125–146, строки 4801–5600)

- **Карточки промптов #17–#21:**
  - **#17 E-E-A-T & Trust Requirement Scanner:** определяет YMYL / частично YMYL, обязательные vs желательные trust signals, требуемые роли (автор-эксперт, редактор, рецензент, advisory board), архитектуру доверия (`author pages, about, editorial policy, methodology, review policy, contact, legal, proof pages`), и trust gaps конкурентов; упоминает внешний промпт `Authority Building Strategy` `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 126–129]`.
  - **#18 Entity Landscape Builder:** переводит с keyword SEO на semantic SEO; разделяет сущности на `core / supporting / peripheral` по типам (продукты, компании, технологии, процессы, роли, категории, метрики, проблемы, решения, регуляторы, стандарты, эксперты), определяет какие требуют отдельных страниц vs context layer, проектирует entity-aware перелинковку; упоминает внешние `Topic Cluster Builder`, `AI Citation Optimizer` `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 130–133]`.
  - **#19 Regulatory & Risk Scanner:** отделяет `legal risk / compliance risk / platform risk / brand risk / SEO-risk`; выявляет опасные claims, требования к дисклеймерам и reviewer layers, а также зоны «избыточной осторожности» конкурентов vs их уязвимости от агрессивных claims `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 134–137]`.
  - **#20 Linkability Potential Assessor:** разделяет темы на `inherently linkable / conditionally linkable / weak-linkability`; отличает контент для ранжирования от linkable assets (research, tool, glossary, methodology, benchmark, template, checklist, calculator, map, directory), строит внутреннюю перелинковку от link magnets к money pages и AI-citable assets; упоминает внешний `Digital PR Angle Generator` `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 138–141]`.
  - **#21 Niche Entry Difficulty Scorer:** оценивает реальную сложность входа (не только keyword difficulty), разделяя общую сложность ниши и сложность для конкретного типа сайта; выделяет 6 типов «клиньев» входа (`content wedge, geo wedge, intent wedge, format wedge, commercial wedge, trust wedge`), даёт score и вердикт `go / no-go / phased-entry`; упоминает внешний `Wedge Strategy Planner` `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 142–145]`.

## Основная книга — `DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt` (ч. 8, стр. 146–166, строки 5601–6400)

- **Карточки промптов #22–#25:**
  - **#22 Niche Monetization Fit Analyzer:** оценивает экономическую жизнеспособность ниши под выбранную и альтернативные модели (лиды, подписка, продажи, affiliate, реклама, marketplace fee, hybrid); выявляет `revenue density` vs дешёвый трафик и скрытые барьеры монетизации (длинный цикл, слабая willingness to pay, platform dependence, high CAC-like SEO cost, low-margin trap) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 146–149]`.
  - **#23 Community Voice Miner:** извлекает живой язык рынка (VoC) из Reddit, Quora, форумов, YouTube comments, отзывов приложений, Trustpilot, G2, Telegram, Discord, Facebook groups; фиксирует recurring pains/objections/triggers и фразы, вызывающие доверие vs скепсис, для H1/titles/FAQ/CTA/comparison copy `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 150–153]`.
  - **#24 Content Format Fit Analyzer:** подбирает форматы (статья, гайд, comparison, glossary, calculator, category page, video, template, FAQ hub, local page) под интент и SERP-архетип; отделяет «легко произвести» от «реально нужно рынку» и устраняет `format mismatch` `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 154–157]`.
  - **#25 AI Search Opportunity Scanner:** разделяет `AI-risk zones` (сжатие клика AI-ответами) и `AI-opportunity zones` (`citation capture` vs `click preservation / click-defense`); проектирует dual strategy (classic SEO + AI-search visibility) и canonical knowledge assets (definitions, comparisons, FAQs, methodology) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 158–161]`.
- **Глоссарий (начало, A–P):** фиксирует терминологию книги (в т.ч. `bridge queries`, `click-defense`, `handoff`, `dead ends`, `GEO`) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 162–166]`.

## Основная книга — `DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt` (ч. 9, стр. 166–183, строки 6401–7287 — финал книги)

- **Приложение 1. Чек-лист запуска аналитического промпта (10 блоков):** (1) цель запуска, (2) модель (сильная, веб-доступ, большой контекст, без экономии на длине), (3) 11 базовых переменных, (4) 6 расширенных переменных, (5) качество входных данных (отделение фактов от гипотез, непротиворечивость), (6) сжатый контекст из предыдущих промптов (не весь ответ целиком), (7) блок управления достоверностью (готовая вставка из 5 правил: факты/вероятное/предположения, запрет выдумывать статистику/ссылки/свойства конкурентов, пометка гипотез, уровень уверенности высокий/средний/низкий, список на ручную проверку), (8) соответствие промпта задаче, (9) целевой потребитель и артефакт выхода, (10) 4 контрольных вопроса + «Мини-шаблон перед запуском» `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 169–170]`.
- **Приложение 2. Чек-лист валидации результата перед использованием в SEO-стратегии (17 блоков):**
  - Проверки 1–4: базовая адекватность (не универсальный шаблон), отсутствие галлюцинаций, уровень уверенности, логика вывода (нет логического скачка, видно границу между анализом и интерпретацией) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 171]`.
  - Проверки 5–8 (перекрёстные): другие промпты, ручная выдача SERP, данные проекта (GSC/лиды/поддержка), живой рынок (отзывы/сообщества) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 171–172]`.
  - Проверки 9–14: практическая ценность для SEO, связь с бизнесом, применимость к стадии сайта, защита от переоценки возможностей и недооценки рисков (доверие, регуляторика, ИИ-ответы), готовность к переводу в задачу `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 172]`.
  - **Правило двух источников (блок 16):** перед включением вывода в стратегию проверять наличие подтверждения минимум из 2 источников (промпт, выдача, данные проекта, живой рынок) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 172]`.
  - **5 финальных статусов вывода (блок 17):** Готов к использованию в стратегии / Рабочая гипотеза / Нуждается в ручной проверке / Нуждается в проверке через другие промпты / Пока не использовать + формат перевода в рабочую задачу (10 полей) и «Мини-шаблон валидации результата» `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 172–173]`.
- **Приложения 3–5. Шаблоны передачи контекста (handoff) между промптами:**
  - *Приложение 3 (11-секционный универсальный шаблон):* текущая задача, данные проекта, 5 подтверждённых выводов, главные гипотезы, что не подтверждено, приоритетные зоны, риски/ограничения, инструкции следующему промпту (не пересобирать подтверждённое, не усиливать слабые гипотезы без оснований, при противоречии сначала зафиксировать противоречие) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 174–175]`.
  - *Приложение 4:* короткий 11-строчный шаблон для быстрой передачи `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 176]`.
  - *Приложение 5:* 10 парных handoff-шаблонов (`#1→#3`, `#3→#5`, `#5→#6`, `#6→#7`, `#7→#8`, `#8→#13`, `#9→#24`, `#10→#21`, `#23→#9`, `#25→стратегический вывод`) + «Шаблон итоговой выжимки после любого промпта» и «Мини-шаблон для ежедневной работы» (3–5 главных выводов, факт/гипотеза, что проверить вручную, следующий промпт) `[факт: DrMax - Prompt Engineering for SEO Strategists 2026 .pdf.txt, стр. 177–183]`.

## БОНУСЫ — `Prompts\БОНУСЫ\ОПИСАНИЕ .pdf.txt`

- **«Нулевой уровень» (подготовка паспорта проекта до запуска 25 промптов):** два вспомогательных промпта превращают сырые данные о проекте в канонический блок `Project Profile for Analysis` `[факт: Prompts\БОНУСЫ\ОПИСАНИЕ .pdf.txt, стр. 1, 3, 6]`.
- **1. Universal Project Data Collector 2.0:** по URL сайта (+ бренд/гео/язык/1–3 предложения) собирает черновую карточку по сайту и внешним источникам (карты, каталоги, соцсети, отзывы), разделяет данные по уверенности (`подтверждено / вероятно / спорно / неизвестно`), выдаёт список полей для ручного уточнения (цели, приоритеты, внутренние ограничения, аналитика/продажи). Без ручной проверки использовать как опору для стратегии нельзя `[факт: Prompts\БОНУСЫ\ОПИСАНИЕ .pdf.txt, стр. 1–2]`.
- **2. Project Data Validator & Normalizer 1.0:** принимает сырую карточку (от Collector или заметки клиента), ищет противоречия (напр. «локальный бизнес» vs «работаем по всему миру») и критичные пробелы (неизвестна монетизация/ЦА), проставляет статусы (`подтверждено / вероятно / гипотеза / неизвестно`), формирует 8-блочный `Project Profile for Analysis` (Basic data, Product & offer, Audience & segments, Site & content, Trust & risk, External presence, Constraints & goals, Data reliability summary), список вопросов к владельцу и оценку готовности данных (низкая/средняя/высокая) `[факт: Prompts\БОНУСЫ\ОПИСАНИЕ .pdf.txt, стр. 3–4]`.
- **3 сценария пайплайна слоя 0:**
  - *Новый проект:* Collector 2.0 → ручная проверка и внутренние данные → Validator & Normalizer 1.0 → 25 промптов `[факт: Prompts\БОНУСЫ\ОПИСАНИЕ .pdf.txt, стр. 5]`.
  - *Известный проект с разрозненными заметками:* свести заметки → сразу Validator & Normalizer 1.0 → опционально Collector для внешних сигналов → обновление профиля `[факт: Prompts\БОНУСЫ\ОПИСАНИЕ .pdf.txt, стр. 5]`.
  - *Агентство/фрилансер:* Collector до созвона с клиентом → Validator & Normalizer после созвона `[факт: Prompts\БОНУСЫ\ОПИСАНИЕ .pdf.txt, стр. 6]`.

## БОНУСЫ — `Prompts\БОНУСЫ\Universal Project Data Collector v2.pdf.txt`

- **Механика fail-closed гейта (Этап 0):** перед анализом модель обязана получить HTML главной страницы и сделать ≥1 внешний поиск (`site:домен`, `[бренд] отзывы`). При отсутствии доступа к внешним источникам — обязательная остановка внешней части, пометка всех выводов как предварительных/низконадёжных и запрет использования в стратегии без внешней валидации `[факт: Prompts\БОНУСЫ\Universal Project Data Collector v2.pdf.txt, стр. 1–2]`.
- **Пайплайн 5 этапов:**
  - *Этап 1 (сайт):* обязательный обход 14 типов страниц (главная, О нас, Контакты, Услуги, Продукты, Категории, Цены, Блог, FAQ, Кейсы, Отзывы, Доставка/Оплата/Возврат, Правовые/Лицензии, Филиалы/Локальные) с извлечением атрибутов, продуктов, аудитории, структуры и сигналов доверия `[факт: Prompts\БОНУСЫ\Universal Project Data Collector v2.pdf.txt, стр. 2–3]`.
  - *Этап 2 (внешняя валидация):* проверка 8 типов внешних площадок (Google Maps / Яндекс Карты / 2ГИС; каталоги Clutch, G2, Capterra, Yelp, Yell, Flamp; соцсети; Wikipedia/Wikidata; отзовики Trustpilot/агрегаторы; Reddit/форумы; СМИ; App Store/Google Play/GitHub/Product Hunt) с оценкой надёжности каждого источника (высокая/средняя/низкая) `[факт: Prompts\БОНУСЫ\Universal Project Data Collector v2.pdf.txt, стр. 3]`.
  - *Этап 3 (Универсальная карточка, 3.1–3.8):* для каждого поля тройка `Значение / Статус [подтверждено сайтом / подтверждено внешними источниками / вероятно / спорно / неизвестно] / Источник`; предварительные конкуренты разделяются на `вероятный / сомнительный / просто тематический сайт` `[факт: Prompts\БОНУСЫ\Universal Project Data Collector v2.pdf.txt, стр. 4–5]`.
  - *Этапы 4–5:* обязательные блоки «Что обязательно заполнить вручную» (бизнес-цель на 3–12 мес., приоритеты, реальные сегменты по выручке, ограничения бюджета/юридики, данные GSC/CRM/продаж, запрещённые к продвижению темы), «Риски и ограничения» и «Общий дисклеймер» (пропускать разделы 1, 4, 5, 6 запрещено) `[факт: Prompts\БОНУСЫ\Universal Project Data Collector v2.pdf.txt, стр. 5–6]`.

## БОНУСЫ — `Prompts\БОНУСЫ\Project Data Validator & Normalizer.pdf.txt`

- **Роль и анти-галлюцинационное ограничение:** строгий редактор данных и методолог; прямой запрет додумывать факты, которых нет во входе («лучше `unknown`, чем придумать», не замазывать противоречия и не «выравнивать» профиль ценой точности) `[факт: Prompts\БОНУСЫ\Project Data Validator & Normalizer.pdf.txt, стр. 1, 4–5]`.
- **7-этапная механика:**
  - Этап 1: пересказ проекта (5–10 строк) строго из входа; разметка фактов/гипотез/противоречий/пропусков `[факт: Prompts\БОНУСЫ\Project Data Validator & Normalizer.pdf.txt, стр. 1]`.
  - Этапы 2–3: раскладка по 8 блокам (2.1–2.8) с обязательной тройкой `Значение / Статус [подтверждено / вероятно / гипотеза / неизвестно] / Комментарий (опора, что может быть не так, что проверить)` `[факт: Prompts\БОНУСЫ\Project Data Validator & Normalizer.pdf.txt, стр. 1–3]`.
  - Этап 4: выявление явных противоречий (с оценкой влияния на дальнейшую аналитику и пометкой «обязательно перепроверить вручную») и критичных «дыр» (6 критичных полей: ниша, география, тип бизнеса, модель монетизации, аудитория, цели) `[факт: Prompts\БОНУСЫ\Project Data Validator & Normalizer.pdf.txt, стр. 3]`.
  - Этап 5: генерация канонического 8-блочного `Project Profile for Analysis` (включая 8-й блок `Data reliability summary`) `[факт: Prompts\БОНУСЫ\Project Data Validator & Normalizer.pdf.txt, стр. 3–4]`.
  - Этапы 6–7: `Questions for manual clarification` (вопрос / почему важен / на какие решения повлияет / риск не уточнить) + оценка готовности (низкая/средняя/высокая) с разделением «какие промпты можно запускать уже сейчас» vs «для каких нужен более точный профиль» `[факт: Prompts\БОНУСЫ\Project Data Validator & Normalizer.pdf.txt, стр. 5]`.

## Prompts 01 — `Prompts\01-Niche Landscape Analyzer v3.pdf.txt`

- **Архитектура промпта (эталонный паттерн v3):** роль + негативное ограничение роли («не как keyword researcher») → 14 входных переменных + правило пометки гипотез → 28 последовательных фаз анализа → 18 правил анализа → жёсткий 26-секционный формат ответа → 8 вертикальных модификаторов (`broad / SaaS / e-commerce / B2B / local / affiliate / media / YMYL`) `[факт: Prompts\01-Niche Landscape Analyzer v3.pdf.txt, стр. 1–17]`.
- **Ключевые аналитические конструкции внутри промпта:**
  - *Фазы 1–3:* границы (`in-scope / out-of-scope / distractions`), 8 уровней абстракции (от macro niche до format-specific), 12 осей выделения subniches `[факт: Prompts\01-Niche Landscape Analyzer v3.pdf.txt, стр. 2–3]`.
  - *Фазы 4–10:* 10 типов JTBD, 14 ролей/аудиторий, 11 стадий buyer journey, 14 слоёв интента, 12 слоёв формы спроса, 12 слоёв бизнес-ценности, экономика ниши `[факт: Prompts\01-Niche Landscape Analyzer v3.pdf.txt, стр. 3–5]`.
  - *Фазы 11–24:* SERP reality, 12 архетипов конкурентов, порог content depth, E-E-A-T, регуляторика, entity density, 23 формата контента, linkability, AI-search relevance, 8 моделей монетизации, 12 барьеров входа, 15 типов wedge-точек входа, white space vs overhyped zones, 9 стратегических слоёв (`semantic/commercial/trust/authority/AI core + wedge/expansion/low-priority/avoid`) `[факт: Prompts\01-Niche Landscape Analyzer v3.pdf.txt, стр. 5–11]`.
  - *Фаза 26 (Scoring Model):* 15 частных оценок (1–10 или 1–100) + 9 сводных (вкл. `site-specific niche fit`, `monetization-adjusted`, `AI-adjusted`, `phased-go feasibility`) с обязательным обоснованием факторов каждого балла `[факт: Prompts\01-Niche Landscape Analyzer v3.pdf.txt, стр. 11]`.
  - *Фаза 28 (Final Recommendation):* 10 наблюдений, 10 подниш, 5 wedges, 5 барьеров, 5 стартовых типов страниц, 5 переоценённых зон, вердикт `go / cautious go / phased go / no-go`, roadmap на 3/6/12/24 мес `[факт: Prompts\01-Niche Landscape Analyzer v3.pdf.txt, стр. 12, 16–17]`.
- `[вывод]` Промпт v3 запрашивает 26 объёмных разделов за один проход; на практике без максимального лимита выходных токенов или разбиения на части высок риск поверхностного заполнения поздних разделов.

## Prompts 01 — `Prompts\01-Niche Landscape Analyzer v3 (lite).pdf.txt`

- **Отличие lite от полной версии:** сохраняет все 28 фаз, 14 входных переменных (с подсказками-примерами в скобках) и 7 вертикальных модификаторов, но сжимает описание фаз и убирает 26-секционную схему «Формат ответа», сокращая размер промпта в ~3 раза (12.8 КБ против 38.3 КБ) `[факт: Prompts\01-Niche Landscape Analyzer v3 (lite).pdf.txt, стр. 1–4]`.
- **Дефект сжатия (артефакт):** в блоке «Формат вывода» осталась висячая ссылка `(как описано в структуре "Формат ответа" оригинального ТЗ)`, которой нет в самом lite-файле `[факт: Prompts\01-Niche Landscape Analyzer v3 (lite).pdf.txt, стр. 4]`.

## Prompts 02 — `Prompts\02-Market Opportunity Finder v3.pdf.txt`

- **Структура:** 28 фаз, 26 разделов выхода, 15 входных переменных (добавляются «существующие сильные страницы» и «доступные ресурсы»), 8 вертикальных модификаторов `[факт: Prompts\02-Market Opportunity Finder v3.pdf.txt, стр. 1–17]`.
- **Уникальная аналитическая механика (поверх #1):**
  - *Матрица demand-to-opportunity (Фаза 5):* делит сегменты на 6 классов (`high/high`, `high/low`, `moderate/strong`, `low/high-value niche`, `misleading demand zone`, `hidden opportunity zone`) `[факт: Prompts\02-Market Opportunity Finder v3.pdf.txt, стр. 3]`.
  - *Корректировка сырой возможности через 3 фильтра (Фазы 11–13):* `trust-adjusted`, `monetization-adjusted`, `AI-adjusted` (стратегии `citation-first / click-defense / hybrid / deprioritize`) `[факт: Prompts\02-Market Opportunity Finder v3.pdf.txt, стр. 5–6]`.
  - *Compounding opportunities (Фаза 16):* связки усиливающих друг друга активов (глоссарий → авторитет, linkable assets → money pages, trust assets → открытие дорогих сегментов) `[факт: Prompts\02-Market Opportunity Finder v3.pdf.txt, стр. 7]`.
  - *Портфельная модель (Фаза 22) + скоринг (Фаза 23):* 10 портфельных корзин (вкл. `experimental`, `defer-for-later`, `avoid`); 16 частных баллов (вкл. `false-opportunity penalty`) + 9 сводных; 5-шаговый sequencing (`30 дней / Q1 / Q2 / 6–12 мес / 12–24 мес`) и сравнение 8 моделей запуска (`traffic/commercial/authority/wedge/local/trust/AI-first/hybrid`) `[факт: Prompts\02-Market Opportunity Finder v3.pdf.txt, стр. 9–11]`.

## Prompts 02 — `Prompts\02-Market Opportunity Finder v3 (lite).pdf.txt`

- **Отличие lite от полной версии:** убирает подробные тексты 28 фаз («проведи анализ из 28 фаз в уме»), оставляет 7 правил (с тегом `[ПРЕДПОЛОЖЕНИЕ]` и 7 вертикальными модификаторами) и сжатую 26-секционную схему вывода в компактной строчной записи (`|`) (13.2 КБ против 37.9 КБ) `[факт: Prompts\02-Market Opportunity Finder v3 (lite).pdf.txt, стр. 1–4]`.

## Prompts 03 — `Prompts\03-Search Demand Mapper v3.pdf.txt`

- **Структура:** 29 фаз, 29 разделов выхода, 15 входных переменных (добавляется «существующие данные о спросе: keyword lists / Search Console / paid search / internal search / sales insights»), 8 вертикальных модификаторов `[факт: Prompts\03-Search Demand Mapper v3.pdf.txt, стр. 1–18]`.
- **Уникальная аналитическая механика:**
  - *11 типов спроса (Фаза 1)* — включая `latent`, `implicit problem`, `AI-mediated conversational`, `false/vanity` `[факт: Prompts\03-Search Demand Mapper v3.pdf.txt, стр. 2]`.
  - *18 классов запросов (Фаза 8):* `what is/definition`, `how-to`, `problem-identification`, `symptom/issue`, `best/top`, `alternatives`, `versus`, `pricing`, `local service`, `reviews/trust`, `feature/attribute`, `brand vs generic`, `implementation`, `troubleshooting`, `support`, `use-case`, `industry-specific`, `stakeholder-specific` `[факт: Prompts\03-Search Demand Mapper v3.pdf.txt, стр. 4]`.
  - *Срочность и удержание (Фазы 12–13):* отделяет `buy now` от `understand first` и выводит post-purchase спрос (onboarding, troubleshooting, renewal/upgrade, switch-back/migration) `[факт: Prompts\03-Search Demand Mapper v3.pdf.txt, стр. 6]`.
  - *3 корректирующих фильтра (Фазы 15–17):* `trust-adjusted`, `SERP-adjusted` (`raw demand` vs `realistic organic demand`), `AI-adjusted` (`capture clicks / capture citations / hybrid / deprioritize`) `[факт: Prompts\03-Search Demand Mapper v3.pdf.txt, стр. 7–8]`.
  - *Скоринг (Фаза 24):* 15 частных оценок (вкл. `false-demand penalty`) + 9 сводных `[факт: Prompts\03-Search Demand Mapper v3.pdf.txt, стр. 10]`.

## Prompts 03 — `Prompts\03-Search Demand Mapper (lite).pdf.txt`

- **Отличие lite от полной версии:** сверхсжатая копия (7.7 КБ против 36.9 КБ) — все 29 фаз сжаты до 1 строки на фазу, схема вывода заменена указанием выводить ровно 29 пунктов с H2/H3, списками и таблицами; без висячих ссылок `[факт: Prompts\03-Search Demand Mapper (lite).pdf.txt, стр. 1–2]`.

## Prompts 04 — `Prompts\04-Trend Discovery Prompt v3.pdf.txt`

- **Структура:** 31 фаза, 30 разделов выхода, 14 входных переменных (добавляется `Known trend hypotheses`), 8 вертикальных модификаторов `[факт: Prompts\04-Trend Discovery Prompt v3.pdf.txt, стр. 1–18]`.
- **Уникальная аналитическая механика:**
  - *Классификация сигналов (Фаза 4):* 13 типов (strong/moderate/weak/early adoption/narrative/volume/language/platform/conversion/trust/operational/hype/false-positive) с требованием логической верификации `[факт: Prompts\04-Trend Discovery Prompt v3.pdf.txt, стр. 3]`.
  - *Разведение hype traps (Фаза 19) и underappreciated durable shifts (Фаза 20):* 9 типов хайп-ловушек (`ignore / monitor / lightly test`) vs 10 тихих устойчивых сдвигов (упрощение языка, рост ожиданий доверия, усталость от поверхностного AI-контента) `[факт: Prompts\04-Trend Discovery Prompt v3.pdf.txt, стр. 6, 8–9]`.
  - *Тройная конверсия тренда (Фазы 22–24):* `trend-to-demand`, `trend-to-format`, `trend-to-monetization` `[факт: Prompts\04-Trend Discovery Prompt v3.pdf.txt, стр. 9–10]`.
  - *Скоринг (Фаза 26):* 15 частных оценок с двумя штрафами (`hype-risk penalty` и `false-positive penalty`) + 9 сводных; вердикт `pursue aggressively / pursue selectively / monitor heavily / limited testing / defer` `[факт: Prompts\04-Trend Discovery Prompt v3.pdf.txt, стр. 10–12]`.

## Prompts 04 — `Prompts\04-Trend Discovery Prompt (lite).pdf.txt`

- **Отличие lite от полной версии:** сжатая в 5× копия (8.0 КБ против 39.7 КБ), 31 фаза по 1 строке; добавлен важный приём управления длинным выводом — инструкция остановки при лимите токенов (`Если объем ответа превышает лимиты, остановись и спроси "Продолжить?", чтобы вывести все 31 фазу до конца`) `[факт: Prompts\04-Trend Discovery Prompt (lite).pdf.txt, стр. 1–2]`.

## Prompts 05 — `Prompts\05-Audience Problem Finder v3.pdf.txt`

- **Структура:** 32 фазы, 32 раздела выхода, 15 входных переменных (вкл. `Known audience hypotheses`, `Known support/sales/review data`), 8 вертикальных модификаторов `[факт: Prompts\05-Audience Problem Finder v3.pdf.txt, стр. 1–20]`.
- **Уникальная аналитическая механика:**
  - *Разделение симптомов и корневых причин (Фаза 5):* `observed symptom → user-described frustration → underlying root cause → environmental trigger → capability gap → trust/perception layer → why market misdiagnoses it` `[факт: Prompts\05-Audience Problem Finder v3.pdf.txt, стр. 3]`.
  - *15 типов боли (Фаза 9):* inconvenience, financial, time, complexity, uncertainty, trust, social risk, performance, opportunity-cost, implementation, maintenance, switching, regret-avoidance, embarrassment/confidence, decision fatigue `[факт: Prompts\05-Audience Problem Finder v3.pdf.txt, стр. 5]`.
  - *Скрытые проблемы vs ложные/надуманные (Фазы 11–12):* 12 типов скрытых (`shame-based`, «не знаю что спросить», «работает в теории, ломается на практике», замаскированные под сравнения) vs 10 типов `false-assumed` (marketer-invented, founder-centric, brand-biased clichés) `[факт: Prompts\05-Audience Problem Finder v3.pdf.txt, стр. 5–6]`.
  - *Двойной перевод (Фазы 14–15) + скоринг (Фаза 27):* `problem-to-search` (11 классов запросов) и `problem-to-conversion`; 16 частных баллов (вкл. `false-problem penalty`) + 9 сводных `[факт: Prompts\05-Audience Problem Finder v3.pdf.txt, стр. 7, 11–12]`.

## Prompts 05 — `Prompts\05-Audience Problem Finder (lite).pdf.txt`

- **Отличие lite от полной версии:** сжатая в 3.4× копия (12.5 КБ против 42.1 КБ) — убирает тексты 32 фаз, оставляет 5 ключевых правил и строчную 32-секционную схему вывода через `|` `[факт: Prompts\05-Audience Problem Finder (lite).pdf.txt, стр. 1–4]`.

## Prompts 06 — `Prompts\06-Audience Segmentation Mapper.pdf.txt`

- **Структура:** 30 фаз, 30 разделов выхода, 15 входных переменных (вкл. `Known segments/personas`, `customer/sales/support/review/community data`), 8 вертикальных модификаторов `[факт: Prompts\06-Audience Segmentation Mapper.pdf.txt, стр. 1–19]`.
- **Уникальная аналитическая механика:**
  - *Отказ от демографических «аватаров»:* 16 осей стратегической сегментации (Фаза 1: role, JTBD, problem, sophistication, urgency, budget, trust-sensitivity, lifecycle, use-case, channel-discovery, отсечение `false segment`) `[факт: Prompts\06-Audience Segmentation Mapper.pdf.txt, стр. 1–2]`.
  - *Профилирование сегментов по 6 ключевым срезам (Фазы 6–12):* зрелость/осведомлённость (10 уровней), поисковое поведение (13 типов), порог доверия (11 типов), экономический профиль (10 типов), use-case, B2B-стейкхолдеры (10 ролей: end user, buyer, recommender, approver, technical evaluator, finance, ops, executive, practitioner, support) `[факт: Prompts\06-Audience Segmentation Mapper.pdf.txt, стр. 4–6]`.
  - *Связки fit (Фазы 16–19) + скоринг (Фаза 25):* `segment-to-demand / page / conversion / AI-search`; 16 частных баллов (вкл. `false-segment penalty`) + 9 сводных `[факт: Prompts\06-Audience Segmentation Mapper.pdf.txt, стр. 7–11]`.

## Prompts 06 — `Prompts\06-Audience Segmentation Mapper (lite).pdf.txt`

- **Отличие lite от полной версии:** сжатая в 3.8× копия (10.5 КБ против 39.5 КБ), 30 фаз в 1–2 строки + инструкция пагинации при лимите токенов вывода («остановись на логической паузе и предложи написать "Продолжай"») `[факт: Prompts\06-Audience Segmentation Mapper (lite).pdf.txt, стр. 1–3]`.

## Prompts 07 — `Prompts\07-Jobs-to-Be-Done SEO Mapper v3.pdf.txt`

- **Структура:** 33 фазы, 33 раздела выхода, 15 входных переменных (вкл. `Known use cases/JTBD hypotheses`), 8 вертикальных модификаторов `[факт: Prompts\07-Jobs-to-Be-Done SEO Mapper v3.pdf.txt, стр. 1–20]`.
- **Уникальная аналитическая механика:**
  - *13 векторов прогресса (Фаза 4):* от `confusion → clarity` и `vendor overload → shortlist` до `setup friction → implementation` и `one-time → repeatable success` `[факт: Prompts\07-Jobs-to-Be-Done SEO Mapper v3.pdf.txt, стр. 3]`.
  - *Классическая матрица сил прогресса JTBD (Фаза 5):* `push of current situation`, `pull of new solution`, `habit of present`, `anxiety of change`, `trust barrier`, `perceived switching cost`, `complexity fear`, `stakeholder resistance` `[факт: Prompts\07-Jobs-to-Be-Done SEO Mapper v3.pdf.txt, стр. 3]`.
  - *Критерии успеха (Фаза 10):* `immediate vs long-term outcome`, `minimum acceptable ("good enough") vs ideal success`, `emotional/social/practical markers`, `what failure means` `[факт: Prompts\07-Jobs-to-Be-Done SEO Mapper v3.pdf.txt, стр. 5]`.
  - *Картирование `job → problem / demand / query-class / page / format / conversion` (Фазы 13–18) + скоринг (Фаза 28):* 17 частных баллов (вкл. `false-job penalty`) + 9 сводных `[факт: Prompts\07-Jobs-to-Be-Done SEO Mapper v3.pdf.txt, стр. 6–12]`.

## Prompts 07 — `Prompts\07-Jobs-to-Be-Done SEO Mapper (lite).pdf.txt`

- **Отличие lite от полной версии:** сжатая в 4.8× копия (8.5 КБ против 40.9 КБ) — убирает тексты 33 фаз, оставляет 6 вертикальных модификаторов и компактный 33-секционный формат вывода (по 1–2 строки в скобках на раздел) `[факт: Prompts\07-Jobs-to-Be-Done SEO Mapper (lite).pdf.txt, стр. 1–4]`.

## Prompts 08 — `Prompts\08-Buyer Journey Query Mapper v3.pdf.txt`

- **Структура:** 32 фазы, 32 раздела выхода, 15 входных переменных (вкл. `Known segments/JTBD/problems`, `Current site sections`, `CRM/support/review data`), 8 вертикальных модификаторов `[факт: Prompts\08-Buyer Journey Query Mapper v3.pdf.txt, стр. 1–20]`.
- **Уникальная аналитическая механика:**
  - *Отказ от упрощённого TOFU/MOFU/BOFU:* 16 стадий пути (включая `latent need`, `diagnosis`, `onboarding`, `implementation`, `support/troubleshooting`, `retention`, `expansion`, `switching/migration`, `advocacy`) + 13 паттернов пути (в т.ч. `non-linear`, `urgent compression`, `AI-influenced`, `hybrid digital+human`) `[факт: Prompts\08-Buyer Journey Query Mapper v3.pdf.txt, стр. 1–2]`.
  - *Bridge queries (Фаза 13):* 10 типов запросов-мостов между соседними стадиями (`awareness→education`, `comparison→decision`, `support→retention`, `switching→migration` и др.) с привязкой к внутренней перелинковке `[факт: Prompts\08-Buyer Journey Query Mapper v3.pdf.txt, стр. 6–7]`.
  - *Dead ends & journey gaps (Фаза 14):* 9 типовых тупиков (decision-stage на обычном блоге, pricing anxiety без страницы объяснения цены, AI-answerable стадии без click-defense) с оценкой бизнес-стоимости провала `[факт: Prompts\08-Buyer Journey Query Mapper v3.pdf.txt, стр. 7]`.
  - *Stage-specific conversion mechanics (Фаза 18) + скоринг (Фаза 27):* разделяет micro-conversion vs direct conversion и фиксирует «что нельзя форсировать слишком рано»; 17 частных баллов (вкл. `bridge-value score`, `commoditization penalty`) + 9 сводных `[факт: Prompts\08-Buyer Journey Query Mapper v3.pdf.txt, стр. 8–9, 11–12]`.

## Prompts 08 — `Prompts\08-Buyer Journey Query Mapper v3 (lite).pdf.txt`

- **Отличие lite от полной версии:** сжатая в 3.2× копия (12.7 КБ против 40.9 КБ) — убирает подробные тексты 32 фаз, оставляет 6 правил анализа + 6 вертикальных модификаторов и полную 32-секционную схему вывода `[факт: Prompts\08-Buyer Journey Query Mapper v3 (lite).pdf.txt, стр. 1–7]`.

## Prompts 09 — `Prompts\09-Niche Terminology & Language Map v3.pdf.txt`

- **Структура:** 34 фазы, 34 раздела выхода, 15 входных переменных (вкл. `Known terms/brand vocabulary/internal naming`, `glossary/category naming`), 8 вертикальных модификаторов `[факт: Prompts\09-Niche Terminology & Language Map v3.pdf.txt, стр. 1–20]`.
- **Уникальная аналитическая механика:**
  - *Кластеры синонимов и конфликты двусмысленности (Фазы 7–8):* `exact synonym / near-synonym / false synonym risk`; 9 типов конфликтов (`one-to-many`, `many-to-one`, `acronym confusion`, `branded vs generic`, `translation ambiguity`) с решением, нужен ли глоссарий или disambiguation page `[факт: Prompts\09-Niche Terminology & Language Map v3.pdf.txt, стр. 4–5]`.
  - *Барьеры жаргона и перевод между словарями (Фазы 9–10, 20):* 8 типов jargon barriers; 4-уровневая матрица формулировок (`beginner / intermediate / expert / buyer`); аудит `brand-language mismatch` с выбором тактики `replace / blend / translate` `[факт: Prompts\09-Niche Terminology & Language Map v3.pdf.txt, стр. 5, 8]`.
  - *Терминология → сущности и ИИ-поиск (Фазы 19, 23):* 10 разговорных AI-паттернов («what’s the difference», «best option for», `outcome-first`, `trust-check`) + `entity-defining / canonical / alias / parent-child` связи `[факт: Prompts\09-Niche Terminology & Language Map v3.pdf.txt, стр. 8–10]`.
  - *Скоринг (Фаза 29):* 17 частных баллов (вкл. `ambiguity risk`, `localization complexity`, `commoditization penalty`) + 9 сводных `[факт: Prompts\09-Niche Terminology & Language Map v3.pdf.txt, стр. 11–12]`.

## Prompts 09 — `Prompts\09-Niche Terminology & Language Map (lite).pdf.txt`

- **Отличие lite от полной версии:** сжатая в 3.4× копия (12.4 КБ против 42.1 КБ) — убирает подробные описания 34 фаз, оставляет тег `[Гипотеза]`, 5 правил и строчную 34-секционную схему вывода через `|` `[факт: Prompts\09-Niche Terminology & Language Map (lite).pdf.txt, стр. 1–4]`.

## Prompts 10 — `Prompts\10-SERP Reality Check.pdf.txt`

- **Структура (формат 15 фаз / 16 разделов выхода):** 12 входных переменных (вкл. `приоритетные типы страниц`, `особенности ниши`), 15 фаз, 16 правил рассуждения, 16 разделов выхода, 9 вертикальных модификаторов `[факт: Prompts\10-SERP Reality Check.pdf.txt, стр. 1–14]`.
- **Уникальная аналитическая механика:**
  - *Запрет общих штампов («высокая конкуренция / нужен качественный контент»):* требование объяснять, где именно конкуренция, из-за кого, какой реальный барьер (бренд, ссылки, интент, формат, trust, UGC, локальность, AI blocks, product depth) `[факт: Prompts\10-SERP Reality Check.pdf.txt, стр. 2]`.
  - *Глубокая таксономия выдачи (Фазы 2–8):* 26 типов игроков, 36 типов страниц, 20 SERP features (оценка zero-click давления), 9 классов брендозависимости ниши, 26 барьеров входа с обходными путями (`workaround`) `[факт: Prompts\10-SERP Reality Check.pdf.txt, стр. 3–7]`.
  - *7-уровневая шкала сложности входа (Фаза 10) + 18 моделей входа (Фаза 11):* от «очень низкая» до «очень высокая» раздельно для инфо/коммерч/транзакц/локальных/comparison/бренд-кластеров и для нового/растущего/сильного без бренда сайта; 18 моделей входа (`informational-first`, `glossary-first`, `BOFU-first`, `programmatic`, `tool-led`, `data-led`, `hybrid` и др.) `[факт: Prompts\10-SERP Reality Check.pdf.txt, стр. 8–9]`.
  - *5 групп приоритизации типов страниц (Фаза 12) + 20 режимов отказа (Фаза 14) + раздел 15 «What not to do first»:* 10–20 первых шагов, 5 лучших/5 худших точек входа, 5 стартовых/5 отложенных типов страниц, вердикт `заходить / выборочно / не заходить сейчас` `[факт: Prompts\10-SERP Reality Check.pdf.txt, стр. 9–14]`.

## Prompts 10 — `Prompts\10-SERP Reality Check (lite).pdf.txt`

- **Отличие lite от полной версии:** сжатая в 4.6× копия (9.3 КБ против 42.5 КБ), сохраняет запрет общих штампов, вертикальные модификаторы и все 16 блоков выхода в таблично-строчной форме (включая `What NOT To Do First` и `Final Decision`) `[факт: Prompts\10-SERP Reality Check (lite).pdf.txt, стр. 1–3]`.

## Prompts 11 — `Prompts\11-Niche Seasonality Analyzer.pdf.txt`

- **Структура:** 15 фаз, 12 разделов выхода, 12 входных переменных (вкл. `важные события/отчётные периоды/климатические пики`), 5 вертикальных модификаторов `[факт: Prompts\11-Niche Seasonality Analyzer.pdf.txt, стр. 1–9]`.
- **Уникальная аналитическая механика:**
  - *15 типов временной динамики (Фаза 2)* + *5 фаз цикла (Фаза 3)*: `pre-season / growth / peak / decline / off-season` + поиск обратного исследовательского спроса вне сезона `[факт: Prompts\11-Niche Seasonality Analyzer.pdf.txt, стр. 2–3, 7]`.
  - *5 окон lead time (Фаза 9):* 1–2 недели / 1 месяц / 2–3 месяца / 4–6 месяцев / долгий цикл (раздельно для новой публикации, обновления, внутренней перелинковки, усиления CTA, PR) `[факт: Prompts\11-Niche Seasonality Analyzer.pdf.txt, стр. 5]`.
  - *Двухслойная архитектура (Фаза 10) и анти-паттерны (Фаза 12):* `evergreen core + seasonal support + annual refresh + event + opportunistic`; запрещено удалять seasonal page после сезона и плодить новый URL каждый год вместо annual refresh `[факт: Prompts\11-Niche Seasonality Analyzer.pdf.txt, стр. 5–6]`.

## Prompts 11 — `Prompts\11-Niche Seasonality Analyzer (lite).pdf.txt`

- **Отличие lite от полной версии:** сжатая в 3.1× копия (8.7 КБ против 27.0 КБ), сохраняет 15 фаз по 1–2 строки и все 12 разделов вывода `[факт: Prompts\11-Niche Seasonality Analyzer (lite).pdf.txt, стр. 1–3]`.

## Prompts 12 — `Prompts\12-Geo & Locale Opportunity Mapper.pdf.txt`

- **Структура:** 15 фаз, 12 разделов выхода, 12 входных переменных (вкл. `Дополнительные гео`, `Локали en-US/de-DE`, `Модель работы`), 5 вертикальных модификаторов `[факт: Prompts\12-Geo & Locale Opportunity Mapper.pdf.txt, стр. 1–9]`.
- **Уникальная аналитическая механика:**
  - *Неявный локальный интент (Фаза 5):* выделяет `intent without location modifier, но с implicit local expectation` и гибридный выбор `local vs remote` `[факт: Prompts\12-Geo & Locale Opportunity Mapper.pdf.txt, стр. 3]`.
  - *Архитектура гео и защита от псевдолокализации (Фазы 9–10, 14):* разводит `country / regional / city / location / language versions / universal content`; отделяет перевод от локализации (примеры, валюта, единицы, право, CTA, social proof, доставка, Title/H1/URL/schema/anchors); предупреждает против `thin location pages / pseudo-local spam` `[факт: Prompts\12-Geo & Locale Opportunity Mapper.pdf.txt, стр. 4–6]`.
  - *Приоритизация рынков (Фаза 11):* 4 тира (`Tier 1 сразу / Tier 2 после первых результатов / Tier 3 выборочный тест / Low priority`) + отдельная оценка, где локализация важнее для конверсии, чем для ранжирования (Фаза 12) `[факт: Prompts\12-Geo & Locale Opportunity Mapper.pdf.txt, стр. 5–7]`.

## Prompts 12 — `Prompts\12-Geo & Locale Opportunity Mapper (lite).pdf.txt`

- **Отличие lite от полной версии:** переупакована в 8 сжатых фаз и 8 блоков вывода в чистом Markdown (6.3 КБ против 27.4 КБ), с тегом `[Hypothesis]` и табличной `Geo-Dependency Map` `[факт: Prompts\12-Geo & Locale Opportunity Mapper (lite).pdf.txt, стр. 1–2]`.

## Prompts 13 — `Prompts\13-Commercial Intent Opportunity Finder.pdf.txt`

- **Структура:** 15 фаз, 13 разделов выхода, 12 входных переменных (вкл. `конверсионные точки`), 5 вертикальных модификаторов `[факт: Prompts\13-Commercial Intent Opportunity Finder.pdf.txt, стр. 1–10]`.
- **Уникальная аналитическая механика:**
  - *6 уровней коммерческого интента (Фаза 2)* + *13 языковых коммерческих сигналов (Фаза 4)* (`best/top`, `pricing`, `купить/заказать`, `near me`, `vs/alternatives`, `review`, `software/provider`, `для [отрасль]`, `enterprise/SMB`, `trial/demo`, `срочно`, `перейти с/switch from`, `discount`) `[факт: Prompts\13-Commercial Intent Opportunity Finder.pdf.txt, стр. 2–3]`.
  - *Отсев misleading traffic (Фаза 6) + 10 типов supporting content (Фаза 10):* распределяет слабые по выручке темы на роли (`authority / funnel support / internal linking / retargeting / brand education`) и привязывает supporting layers к конкретным money pages `[факт: Prompts\13-Commercial Intent Opportunity Finder.pdf.txt, стр. 3–5]`.
  - *Оценка кластера по 14 бизнес-метрикам (Фаза 8) + 5 групп приоритизации (Фаза 13):* выбор модели запуска `BOFU-first / full-funnel / hybrid / authority-first with commercial layer` `[факт: Prompts\13-Commercial Intent Opportunity Finder.pdf.txt, стр. 4–6, 9]`.

## Prompts 13 — `Prompts\13-Commercial Intent Opportunity Finder (lite).pdf.txt`

- **Отличие lite от полной версии:** сжатая в 4.4× копия в Markdown (6.3 КБ против 27.9 КБ), сохраняет 15 этапов по 1 строке и 13 разделов вывода с тегом `[Предположение]`; упоминает `Perplexity, Google SGE` (скоропортящееся — проверить по первоисточнику) `[факт: Prompts\13-Commercial Intent Opportunity Finder (lite).pdf.txt, стр. 1–2]`.

## Prompts 14 — `Prompts\14-White Space Topic Finder.pdf.txt`

- **Структура:** 16 фаз, 14 разделов выхода, 11 входных переменных (вкл. `уже покрытые темы на сайте`), 5 вертикальных модификаторов `[факт: Prompts\14-White Space Topic Finder.pdf.txt, стр. 1–10]`.
- **Уникальная аналитическая механика:**
  - *21 тип пробелов (Фаза 2):* topic, subtopic, intent, audience, funnel, format, page-type, depth, freshness, localization, terminology, use-case, industry, geo, trust, AI-answerability, entity coverage, comparison, objection-handling, implementation/how-to, post-purchase `[факт: Prompts\14-White Space Topic Finder.pdf.txt, стр. 2]`.
  - *AI-search white spaces (Фаза 13):* поиск тем без чётких определений, без разведения похожих понятий, без retrieval-friendly структуры (factual blocks, steps, checklists) `[факт: Prompts\14-White Space Topic Finder.pdf.txt, стр. 6]`.
  - *Фильтр ложных white spaces (Фаза 14) и ключевое правило:* «не путай absence of content с real opportunity» — для каждой пустой темы обязательно различать реальный пробел и отсутствие спроса/бизнес-ценности `[факт: Prompts\14-White Space Topic Finder.pdf.txt, стр. 6–7]`.

## Prompts 14 — `Prompts\14-White Space Topic Finder (lite).pdf.txt`

- **Отличие lite от полной версии:** сжатая в 3.5× копия (8.3 КБ против 28.7 КБ), сохраняет 16 фаз по 1 строке, правило «absence of content ≠ real opportunity» и 14 пунктов вывода `[факт: Prompts\14-White Space Topic Finder (lite).pdf.txt, стр. 1–2]`.

## Prompts 15 — `Prompts\15-Buyer Journey Query Mapper.pdf.txt`

- **Структура (версия v2.1 против #8 v3.0):** 15 фаз, 14 разделов выхода, 13 входных переменных, 5 вертикальных модификаторов (26.8 КБ против 40.9 КБ у #8 v3.0) `[факт: Prompts\15-Buyer Journey Query Mapper.pdf.txt, стр. 1–10]`.
- **Отличия от #8 v3.0:** работает с 10 базовыми этапами (а не 16), без 17-параметрового скоринга и портфеля, но делает сильный практический акцент на 7 переходах между этапами (Фаза 7: триггер, вопросы, CTA, internal linking bridge, drop-off) и на модели внутренней перелинковки и next-step модулей (Фаза 12) `[факт: Prompts\15-Buyer Journey Query Mapper.pdf.txt, стр. 2, 4, 6]`.

## Prompts 15 — `Prompts\15-Buyer Journey Query Mapper (lite).pdf.txt`

- **Отличие lite от полной версии:** сжатая в 2.8× копия (9.7 КБ против 26.8 КБ), сохраняет все 15 фаз кратко (фазы 9–10 объединены) и 14 разделов вывода с тегом `[Предположение]` `[факт: Prompts\15-Buyer Journey Query Mapper (lite).pdf.txt, стр. 1–3]`.

## Prompts 16 — `Prompts\16-Platform Ecosystem Analyzer.pdf.txt`

- **Структура:** 16 фаз, 13 разделов выхода, 12 входных переменных (вкл. `уже используемые платформы`), 6 вертикальных модификаторов (добавлен `app-centric`) `[факт: Prompts\16-Platform Ecosystem Analyzer.pdf.txt, стр. 1–10]`.
- **Уникальная аналитическая механика:**
  - *Охват >20 типов площадок (Фаза 1, 13):* Google Search/Maps, YouTube, Reddit, Quora, форумы, TikTok, Instagram, LinkedIn, X, Pinterest, FB groups, маркетплейсы (вкл. Amazon, Etsy, Ozon, Wildberries), App Store/Google Play, отзовики (G2, Capterra, Trustpilot, Yelp, TripAdvisor), GitHub/Stack Overflow/Product Hunt/Hacker News, AI assistants, Telegram/WhatsApp groups, рассылки и отраслевые каталоги (скоропортящееся — состав площадок проверять на дату работы) `[факт: Prompts\16-Platform Ecosystem Analyzer.pdf.txt, стр. 2, 6]`.
  - *4 роли платформ по сегментам (Фаза 4):* `primary discovery / primary validation / primary conversion / primary retention` + косвенный SEO-эффект (`brand demand, natural mentions, citations, entity signals, E-E-A-T, author visibility`, Фаза 7) `[факт: Prompts\16-Platform Ecosystem Analyzer.pdf.txt, стр. 3–4]`.
  - *Связка platform-to-site (Фазы 9–11):* какой контент живёт на сайте vs вовне, как `community consensus` влияет на AI retrieval и модели запуска `site-first / hybrid / platform-assisted SEO / ecosystem-first` `[факт: Prompts\16-Platform Ecosystem Analyzer.pdf.txt, стр. 5–6, 10]`.

## Prompts 16 — `Prompts\16-Platform Ecosystem Analyzer (lite).pdf.txt`

- **Отличие lite от полной версии:** сжатая в 3.8× копия (7.7 КБ против 29.8 КБ), сводит 16 фаз в 5 аналитических блоков и сохраняет все 13 разделов вывода в таблично-строчном формате `[факт: Prompts\16-Platform Ecosystem Analyzer (lite).pdf.txt, стр. 1–2]`.

## Prompts 17 — `Prompts\17-E-E-A-T & Trust Requirement Scanner.pdf.txt`

- **Структура:** 16 фаз, 15 разделов выхода, 13 входных переменных (вкл. `текущие авторы/эксперты`, `существующие trust assets`), 6 вертикальных модификаторов `[факт: Prompts\17-E-E-A-T & Trust Requirement Scanner.pdf.txt, стр. 1–11]`.
- **Уникальная аналитическая механика:**
  - *Операционализация E-E-A-T (Фазы 3–7):* 32 конкретных trust signals (`обязателен / желателен / вторичен`), 15 авторских/редакционных ролей (вкл. `fact-checker`, `compliance/medical/legal/financial/technical reviewer`, `customer success contributor`), 24 типа страниц, 16 типов доказательств (primary/official/scientific/own data/screenshots/benchmarks) `[факт: Prompts\17-E-E-A-T & Trust Requirement Scanner.pdf.txt, стр. 2–5]`.
  - *Аудит site-level trust architecture (Фаза 12) + 16 trust gaps конкурентов (Фаза 8):* 20 site-level элементов (`editorial guidelines, review policy, methodology, sourcing policy, expert hub, disclosure, legal` и др.) `[факт: Prompts\17-E-E-A-T & Trust Requirement Scanner.pdf.txt, стр. 5–7]`.
  - *Ключевые различения:* разделяет `trust для ранжирования` vs `trust для конверсии` и `author authority` vs `brand authority`; запрет на overkill («не советуй heavy trust stack в low-risk нишах»); 4 модели запуска (`minimum viable trust / expert-led / brand-first / phased trust architecture`) `[факт: Prompts\17-E-E-A-T & Trust Requirement Scanner.pdf.txt, стр. 6, 8, 11]`.

## Prompts 17 — `Prompts\17-E-E-A-T & Trust Requirement Scanner (lite).pdf.txt`

- **Отличие lite от полной версии:** сжатая в 2.6× копия (11.3 КБ против 29.9 КБ) — убирает подробные описания фаз, сохраняет 6 вертикальных модификаторов и полную 15-блочную схему вывода с плейсхолдерами `[Текст]`; упоминает `SGE, ChatGPT, Perplexity` (скоропортящееся — проверить по первоисточнику) `[факт: Prompts\17-E-E-A-T & Trust Requirement Scanner (lite).pdf.txt, стр. 1–4]`.

## Prompts 18 — `Prompts\18-Entity Landscape Builder.pdf.txt`

- **Структура:** 17 фаз, 14 разделов выхода, 12 входных переменных, 6 вертикальных модификаторов `[факт: Prompts\18-Entity Landscape Builder.pdf.txt, стр. 1–11]`.
- **Уникальная аналитическая механика:**
  - *Онтология сущностей (Фазы 1–5):* 34 типа сущностей; 4 класса `core` (`business-core / search-core / semantic-core / AI-retrieval-core`); 8 классов `supporting`; 21 тип связей триплетами `Entity A — Relationship — Entity B` (`belongs to, is a type of, solves, caused by, compared with, integrates with, measured by, regulated by, alternative to, validated by` и др.) `[факт: Prompts\18-Entity Landscape Builder.pdf.txt, стр. 2–4]`.
  - *Разделение «отдельная страница vs упоминание» + риск `semantic dilution` (Фазы 3–4, 10, 12):* для каждой сущности решается, нужен ли отдельный URL/хаб или достаточно context mention; аудит сайта на «keyword-first вместо entity-first» `[факт: Prompts\18-Entity Landscape Builder.pdf.txt, стр. 3, 6, 8]`.
  - *Формат раскрытия для AI-retrieval (Фаза 14):* «что это / как работает / когда использовать / чем отличается» + 3 уровня глубины покрытия (минимальный / хороший / topical authority leadership); 5 моделей запуска (`entity-core-first / glossary-first / cluster-first / AI-knowledge-first / hybrid`) `[факт: Prompts\18-Entity Landscape Builder.pdf.txt, стр. 6–7, 10]`.

## Prompts 18 — `Prompts\18-Entity Landscape Builder (lite).pdf.txt`

- **Отличие lite от полной версии:** сжатая в 3.2× копия (8.5 КБ против 27.1 КБ), сохраняет 17 фаз кратко (фазы 11–12 объединены) и список из 14 пунктов вывода `[факт: Prompts\18-Entity Landscape Builder (lite).pdf.txt, стр. 1–3]`.

## Prompts 19 — `Prompts\19-Regulatory & Risk Scanner.pdf.txt`

- **Дефект исходника (обрыв текста):** файл обрывается на 2-й странице посреди фразы (`какие последствия могут быть при слабом risk`, 83 строки, 5.3 КБ; оригинальный PDF также аномально мал — 271 КБ против ~380 КБ у соседних полных промптов). Содержит только роль, 13 входных переменных (вкл. `существующие trust/legal assets`), цель анализа и Фазу 1 (7 категорий регуляторной/риск-чувствительности ниши); фазы 2+ и формат вывода отсутствуют — для работы использовать `(lite)` версию `[факт: Prompts\19-Regulatory & Risk Scanner.pdf.txt, стр. 1–2]`.

---

## Prompts 19 — Prompts\19-Regulatory & Risk Scanner (lite).pdf.txt

- [факт: Prompts\19-Regulatory & Risk Scanner (lite).pdf.txt, стр. 1–2] В отличие от обрезанной полной версии #19, lite-версия является полным рабочим промптом (2 стр., 85 строк). Роль: Senior SEO Strategist, Regulatory Risk Analyst, Compliance-Aware Content Architect, специалист по trust-sensitive search strategy. Явное ограничение: «Не давай формальных юридических консультаций — работай как SEO-стратег»; пробелы данных помечать `[Предположение]`.
- [факт: Prompts\19-Regulatory & Risk Scanner (lite).pdf.txt, стр. 1] 12 входных полей, включая специфические `Существующие trust / legal assets` (disclaimers, terms, privacy, editorial/review policy, licenses, certifications, reviewer/compliance pages) и `Ограничения` (нет legal team, нет reviewer'ов, слабый бренд, только блог).
- [факт: Prompts\19-Regulatory & Risk Scanner (lite).pdf.txt, стр. 1–2] 4 фазы анализа:
  1. **Regulatory & Risk Sensitivity:** 6 классов (strongly regulated, partially regulated, YMYL-sensitive, claim-sensitive, platform-sensitive, reputation-sensitive), самые/наименее чувствительные сегменты, SEO-последствия слабого риск-менеджмента.
  2. **High-Risk Topics, Pages & Claims:** зонирование тем и заявлений на 3 корзины — `Red Flags` (запрещено или только после строгой юр. проверки), `Серая зона` (трафик возможен при жёстких дисклеймерах и пруфах), `Safe-to-Scale` (минимальный риск, пригодно для масштабирования и делегирования копирайтерам).
  3. **Trust Architecture & E-E-A-T:** обязательные Trust Signals для гео/ниши, юридические страницы в структуре и футере, схема `Editorial & Review Workflow` с адаптацией под дефицит ресурсов (как делать фактчекинг без штатных экспертов).
  4. **AI-Search Readiness & Conversion Risks:** как AI-поисковики (Google AI Overviews, Perplexity — скоропортящееся, проверить по первоисточнику) обрабатывают YMYL-интенты (где откажутся генерировать, где можно стать источником), плюс риски на пути конверсии (допустимая агрессивность CTA, дисклеймеры у кнопок и форм).
- [факт: Prompts\19-Regulatory & Risk Scanner (lite).pdf.txt, стр. 2] 5-блочный формат вывода: Executive Summary; матрица рисков (Зона риска | Влияние на SEO | Рекомендация); распределение тем (Красная / Серая / Зелёная зона); чек-лист E-E-A-T и Trust-архитектуры; адаптация под ресурсные ограничения.
- [вывод] Из-за дефекта полного файла `19-Regulatory & Risk Scanner.pdf.txt` именно `19 (lite)` является единственной пригодной к запуску версией промпта #19; модель трёх зон (`Red Flags / Серая зона / Safe-to-Scale`) и адаптация `Editorial & Review Workflow` под нехватку экспертов хорошо применимы в контент-производстве.

---

## Prompts 20 — Prompts\20-Linkability Potential Assessor.pdf.txt

- [факт: Prompts\20-Linkability Potential Assessor.pdf.txt, стр. 1–12] Компактный 17-фазный промпт (12 стр., 711 строк, 15 разделов вывода). Роль: senior SEO strategist, link earning analyst, digital PR opportunity researcher, specialist по linkable asset design. Главный принцип: отделить **link-worthy content** от обычного **rankable content** и от **social shareability**; построить устойчивый authority layer, связанный с commercial SEO и AI visibility.
- [факт: Prompts\20-Linkability Potential Assessor.pdf.txt, стр. 1] 13 входных полей, включая `Уже имеющиеся данные / исследования / эксперты / инструменты` и ресурсные ограничения (`нет данных / нет разработчиков / нет PR-команды / нет экспертов / только коммерческие страницы`).
- [факт: Prompts\20-Linkability Potential Assessor.pdf.txt, стр. 2–4] Ядро классификации linkability:
  - 16 тематических сегментов (от statistics/research и calculators/tools до commercial money layer) и 16 типов linkability (data, originality, utility, reference, definitional, comparison, methodological, expert-quote, local resource, visual, community, controversy, newsjacking, tool-driven, citation-friendly factual, trust/standards).
  - Трёхслойная стратификация тем: **inherently linkable** (Фаза 4 — статистика, определения, методологии, калькуляторы, матрицы сравнения), **conditionally linkable** (Фаза 5 — получают ссылки только при добавлении данных/шаблона/интерактива/ежегодного обновления), **weak-linkability zones** (Фаза 6 — прямые sales/service/product pages, generic tips, SEO-FAQ: не пытаться качать ссылками в лоб, а поддерживать опосредованно через link-support layer + internal linking).
- [факт: Prompts\20-Linkability Potential Assessor.pdf.txt, стр. 4–8] Операционализация:
  - Фаза 7: 13 аудиторий, которые ставят ссылки (журналисты, блогеры, редакторы, SaaS/B2B-авторы, ассоциации, newsletters, AI-retrieval).
  - Фазы 8–10: анализ competitor linkability gaps, 27 типов linkable assets, 22 типа страниц (разделение direct link potential vs indirect authority support).
  - Фаза 11: явное разделение linkability и revenue value (учёт authority transfer, commercial adjacency, maintenance cost, риска переинвестирования).
  - Фазы 12–14: специфика 9 бизнес-моделей, локальная linkability, AI-search & citation implications (canonical definitions, concise factual assets часто ценнее длинных статей).
  - Фаза 15: 14 рисков (link bait без business relevance, прямые ссылки на слабые money pages, отсутствие refresh strategy у data pages, путаница shareability vs linkability, отсутствие internal linking на money pages).
- [факт: Prompts\20-Linkability Potential Assessor.pdf.txt, стр. 8–12] Фазы 16–17 и финал (раздел 15): 5 групп приоритизации + обязательные топы (10 возможностей, 5 первых asset types, 5 weak-linkability зон, 5 competitor gaps, 5 ошибок) и выбор модели запуска (`passive-link-first / asset-first / digital-PR-first / hybrid / authority-first`); отдельные модификаторы для SaaS, e-commerce, B2B, local, YMYL.
- [вывод] Разделение тем на `inherently / conditionally / weak-linkability` и запрет на прямое накачивание ссылками слабых коммерческих страниц в отрыве от link-support layer и перелинковки — сильная и практичная рамка для линкбилдинга и контент-архитектуры.

---

## Prompts 20 — Prompts\20-Linkability Potential Assessor (lite).pdf.txt

- [факт: Prompts\20-Linkability Potential Assessor (lite).pdf.txt, стр. 1–3] Сжатая в ~2.9× версия промпта #20 (3 стр., 176 строк vs 711 строк в полной). Сохраняет 13 входных полей, 17 фаз в сжатом виде (`[Фазы для внутреннего анализа модели]`), 8 ключевых правил (включая вертикальные акценты YMYL/SaaS/e-commerce/B2B/Local) и полную 15-блочную схему вывода с табличной записью полей (`|`) и финальными топами + выбором модели запуска.
- [вывод] Хороший компактный эквивалент #20 без потери выходного контракта.

---

## Prompts 21 — Prompts\21-Niche Entry Difficulty Scorer.pdf.txt

- [факт: Prompts\21-Niche Entry Difficulty Scorer.pdf.txt, стр. 1–11] Компактный 18-фазный промпт (11 стр., 652 строки, 14 разделов вывода; входит в минимальную цепочку из 5 промптов). Роль: senior SEO strategist, competitive landscape analyst, organic growth evaluator, specialist по niche entry feasibility. Главный принцип: не путать `keyword difficulty` с `entry difficulty`, и строго разделять **global niche difficulty** и **site-specific entry difficulty**.
- [факт: Prompts\21-Niche Entry Difficulty Scorer.pdf.txt, стр. 1] 13 входных полей, включая `Текущая сила домена (слабый/средний/сильный)`, `Доступные ресурсы` (команда/эксперты/разработка/PR) и `Горизонт ожиданий (3/6/12/24 мес.)`.
- [факт: Prompts\21-Niche Entry Difficulty Scorer.pdf.txt, стр. 2–6] Структура декомпозиции барьеров (Фазы 1–13):
  - Фаза 1–3: определение scope входа (что считать успехом), разбиение на 13 entry segments, матрица `demand-to-difficulty` (включая `hidden opportunity` и `poor bet`).
  - Фазы 4–11: 8 слоёв барьеров — SERP barrier (бренды/маркетплейсы/UGC/local pack/AI Overviews/реклама), incumbent moat (13 факторов), content & entity depth (минимальный порог входа), trust & E-E-A-T (разделение ranking barrier vs conversion barrier), link & authority, commercial money-layer (9 типов страниц), geo/locale, platform & ecosystem (где внешние площадки создают барьер, а где снижают сложность входа).
  - Фазы 12–13: business-model fit (8 моделей) и resource-fit (как дефицит ресурсов повышает difficulty и как снизить её через сужение scope).
- [факт: Prompts\21-Niche Entry Difficulty Scorer.pdf.txt, стр. 6–8] Выход на решение (Фазы 14–18):
  - Фаза 14: 15 типов **entry wedges** (long-tail, geo, audience, use-case, industry, format, glossary, comparison, trust, freshness, data, tool, implementation, local underserved, AI-answerability).
  - Фаза 15: `quick wins vs long game` (time-to-first-signal vs time-to-meaningful-traction).
  - Фаза 16: формальная скоринговая модель (12 компонентов по шкале 1–10/1–100, включая `resource mismatch penalty`, `wedge availability offset`, `site-fit adjustment` → 7 итоговых скоров: `overall niche`, `site-specific entry`, `easiest segment`, `hardest segment`, `quick-win feasibility`, `long-term payoff`, `risk-adjusted attractiveness`).
  - Фаза 17–18 и финал (раздел 14): 6 категорий интерпретации скора (от `very easy entry` до `prohibitive for current setup`), реалистичные KPI на 3/6/12/24 мес., выбор модели входа (`broad-first / wedge-first / geo-first / authority-first / commercial-first / hybrid`) и вердикт `go / cautious go / phased go / no-go`.
- [вывод] Один из наиболее прикладных стратегических промптов комплекта: прямое разделение `overall difficulty` vs `site-specific difficulty` + 15 типов `entry wedges` + честный `go / phased go / no-go` с привязкой к 3/6/12/24 мес.

---

## Prompts 21 — Prompts\21-Niche Entry Difficulty Scorer (lite).pdf.txt

- [факт: Prompts\21-Niche Entry Difficulty Scorer (lite).pdf.txt, стр. 1–3] Сжатая в ~3.2× версия промпта #21 (3 стр., 141 строка vs 652). Сохраняет 13 входных полей, 18 фаз в блоке «Внутренний алгоритм анализа (скрытые шаги)», 10 уплотнённых разделов вывода (скоринг 1–100 по 5 ключевым метрикам, 3–5 wedges, phased entry plan с KPI) и прямое правило «если ресурсов не хватает — прямо напиши "No-Go" и обоснуй».
- [вывод] Компактный и качественный вариант для быстрого `go / no-go` скрининга ниши в одном окне.

---

## Prompts 22 — Prompts\22-Niche Monetization Fit Analyzer.pdf.txt

- [факт: Prompts\22-Niche Monetization Fit Analyzer.pdf.txt, стр. 1–13] 19-фазный промпт (13 стр., 758 строк, 17 разделов вывода; входит в минимальную цепочку из 5 промптов). Роль: senior SEO strategist, niche economics analyst, monetization model evaluator, specialist по revenue-fit assessment. Главный принцип: отделить **трафиково интересную нишу** от **экономически жизнеспособной ниши**; не путать `traffic potential`, `conversion potential` и `monetization fit`.
- [факт: Prompts\22-Niche Monetization Fit Analyzer.pdf.txt, стр. 1] 14 входных полей, включая `Рассматриваемая модель монетизации`, `Альтернативные модели`, `Средний чек / LTV / recurring model / commission logic` и `Точки конверсии`.
- [факт: Prompts\22-Niche Monetization Fit Analyzer.pdf.txt, стр. 2–8] Ключевые аналитические слои (Фазы 1–16):
  - Фазы 1–4: определение scope монетизации (direct vs indirect, demand capture vs demand nurturing), 14 monetization segments, сравнение 10 моделей монетизации (lead gen, subscription/SaaS, one-time service, e-com, affiliate, ad media, marketplace fee, consultation, booking, hybrid), матрица `demand-to-revenue alignment` (вкл. `misleading demand` и `hidden monetization opportunity`).
  - Фазы 5–8: `conversion path complexity` (число шагов, sales-assisted, multiple stakeholders, точки drop-off), `value density` (сколько денег стоит единица трафика; риск `margin trap`), `willingness to pay & urgency`, `trust-to-monetization dependency` (где слабый trust ломает именно конверсию).
  - Фазы 9–11: monetization fit по 20 типам страниц (direct vs indirect support), специфика 9 бизнес-моделей, `retention & repeatability layer` (отдельный SEO-слой для онбординга, удержания и LTV).
  - Фазы 12–16: 13 типов `monetization wedges`, 10 типов `low-fit / false-opportunity zones` (`vanity traffic zones`, `affiliate-hostile segments`), конкурентный monetization landscape (`over-monetized UX` vs `under-monetized intent layers`), влияние AI-поиска (AI сильнее бьёт по affiliate и ad-supported, чем по lead-gen/branded conversion — скоропортящееся, проверить по первоисточнику), `resource-fit` и `leaner version` модели.
- [факт: Prompts\22-Niche Monetization Fit Analyzer.pdf.txt, стр. 8–12] Фазы 17–19 и финал (раздел 17): скоринг (14 компонентов, включая `AI resilience score` и `false-opportunity penalty` → 8 итоговых скоров, включая `chosen-model fit` vs `best alternative model` и `traffic-to-revenue efficiency`); 7 категорий интерпретации; реалистичные KPI на 3/6/12/24 мес. и выбор модели запуска (`lead-gen-first / subscription-first / affiliate-first / commerce-first / hybrid / authority-first then monetize`); отдельные модификаторы для SaaS, e-commerce, B2B, affiliate, media, local.
- [вывод] Сильный экономический фильтр для SEO-стратегии: сравнение `chosen-model fit` против `best alternative model` и оценка `AI resilience` по типу монетизации защищают от вложений в «трафиковые пустышки».

---

## Prompts 22 — Prompts\22-Niche Monetization Fit Analyzer (lite).pdf.txt

- [факт: Prompts\22-Niche Monetization Fit Analyzer (lite).pdf.txt, стр. 1–2] Сжатая в ~4.5× версия промпта #22 (2 стр., 104 строки vs 758). Сохраняет 14 входных полей, все 19 фаз (по 1–2 строки на фазу) и все 17 блоков вывода, включая скоринг 1–100 (`demand quality`, `WTP`, `path simplicity`, `trust feasibility`, `value density`, `retention`, `AI resilience` → `Overall Fit Score`) и финальный блок с топ-5 и моделью запуска.
- [вывод] Удобная быстрая версия #22; за счёт краткости описания фаз снижает расход входного контекста, но теряет детальные вертикальные правила (SaaS/e-com/B2B/affiliate/media/local).

---

## Prompts 23 — Prompts\23-Community Voice Miner.pdf.txt

- [факт: Prompts\23-Community Voice Miner.pdf.txt, стр. 1–11] 18-фазный промпт (11 стр., 684 строки, 18 разделов вывода). Роль: senior SEO strategist, voice-of-customer researcher, community insight analyst, specialist по conversational demand mining. Задача: извлечь живой язык аудитории (который не виден в keyword tools) из сообществ, отзывов и форумов и перевести его в SEO-страницы, money pages, FAQ и conversion messaging.
- [факт: Prompts\23-Community Voice Miner.pdf.txt, стр. 1–6] Ключевые слои разбора (Фазы 1–13):
  - Фаза 1: 17 community surfaces (Reddit, Quora, форумы, YouTube comments, app reviews, Trustpilot/G2/Capterra/Yelp, Telegram/Discord/Slack, Facebook, LinkedIn, X, marketplace reviews, support forums и др.) с ролью (pre-purchase / evaluation / support / complaint / advocacy / peer validation).
  - Фаза 2: 20 типов языковых сигналов (problem statements, desired outcomes, frustrations, objections, comparison language, jargon vs beginner language, switching language, post-purchase reflection и др.).
  - Фазы 3–6: детальное извлечение `problem language`, `desired outcome language`, `objections & hesitation` (10 типов возражений + где закрывать) и `decision criteria language`.
  - Фазы 7–9: матрица голоса по 9 этапам buyer journey, 15 сегментам аудитории и по платформам (разделение **pre-purchase voice** vs **post-purchase truth**).
  - Фазы 10–13: повторяющиеся вопросы (10 типов FAQ), мифы/языковые ловушки (`hidden ambiguity in common terms`), `use-case & context language`, `trust & skepticism signals` (что звучит достоверно, а что — как «продажная вода»).
- [факт: Prompts\23-Community Voice Miner.pdf.txt, стр. 6–11] Прикладной выход (Фазы 14–18, разделы 14–18):
  - Фаза 14–15: community-driven content gaps и прямой перевод инсайтов в Titles, H1/subheads, FAQ, CTA-формулировки, objection-handling блоки и AI-answerable сниппеты.
  - Фаза 16: `AI-search & conversational search` (где user wording расходится с expert wording; concise user-language summaries).
  - Важное правило анализа (стр. 8): не смешивать `keyword language` и `human language`; не копировать сленг сообществ без фильтра (оценивать, где он полезен, а где вреден).
  - Финал (раздел 18): топ-10 VoC-инсайтов, 5 pain-point clusters, 5 objection clusters для money pages, 5 FAQ/content opportunities, 5 language mistakes и выбор модели внедрения (`SEO-first / conversion-first / full-funnel / support-and-retention-first / hybrid`).
- [вывод] Ценный промпт для связки SEO + CRO + копирайтинга; но без реальных выгрузок отзывов/тредов (или веб-поиска по Reddit/форумам) модель будет генерировать стереотипные «боли», поэтому на практике его лучше кормить реальными отзывами/тикетами поддержки (что и рекомендуется в книге — гл. 5, правило 2 источников).

---

## Prompts 23 — Prompts\23-Community Voice Miner (lite).pdf.txt

- [факт: Prompts\23-Community Voice Miner (lite).pdf.txt, стр. 1–3] Сжатая в ~3.8× версия промпта #23 (3 стр., 135 строк vs 684). Убирает подробное описание 18 фаз, но полностью сохраняет 12 входных полей, краткую вертикальную оговорку (B2B/e-commerce/SaaS/YMYL) и все 18 структурированных блоков вывода (включая блок 16 `AI-search (SGE/LLM)` — скоропортящееся, проверить по первоисточнику — и блок 18 с топами и моделью внедрения).
- [вывод] Хороший облегчённый шаблон #23, сохраняющий выходную схему целиком.

---

## Prompts 24 — Prompts\24-Content Format Fit Analyzer.pdf.txt

- [факт: Prompts\24-Content Format Fit Analyzer.pdf.txt, стр. 1–12] 19-фазный промпт (12 стр., 726 строк, 17 разделов вывода; входит в рабочую цепочку из 9 промптов). Роль: senior SEO strategist, content design analyst, SERP format researcher, specialist по format-intent fit. Главный принцип: **не путать тему и формат** и **не путать производство статей с контент-стратегией** — один и тот же запрос может требовать калькулятора, таблицы сравнения, глоссария или service page, а не очередной статьи.
- [факт: Prompts\24-Content Format Fit Analyzer.pdf.txt, стр. 1–7] Структура анализа (Фазы 1–16):
  - Фаза 1: ревизия 44 форматов контента (от blog articles и glossary до calculators, quizzes, directories, troubleshooting pages, AI-answerable definition blocks) с ролью (primary/secondary/supporting) и resource intensity.
  - Фазы 2–4: связка форматов с 11 типами интентов, 11 этапами buyer journey (вкл. onboarding/support/retention/expansion) и SERP-format alignment (`format-constrained SERP` vs `mixed SERP`).
  - Фазы 5–6: поиск **market format mismatches** (где конкуренты закрывают commercial/tool/local intent обычными статьями) и **site format gaps** (где нужен редизайн/смена формата страницы вместо написания нового контента).
  - Фазы 7–13: fit по 8 бизнес-моделям, 12 сегментам аудитории, 10 бизнес-целям, `scalability & operational fit` (риск деградации качества при масштабировании, возможность MVP), `trust/E-E-A-T dependence`, `linkability & authority`, `AI-search & answerability fit`.
  - Фазы 14–16: `format wedges` (точки входа за счёт лучшего формата), `low-fit / waste zones` (избежать overproduction) и портфель `recommended content mix` из 8 корзин (core ranking, core conversion, core trust, core authority, core retention, AI-supporting, experimental, low-priority) с перелинковкой между ними.
- [факт: Prompts\24-Content Format Fit Analyzer.pdf.txt, стр. 8–12] Фазы 17–19 и финал (раздел 17): скоринг (12 компонентов, включая `maintenance burden penalty` и `format mismatch risk` → 7 итоговых скоров, включая `most overrated format` и `most underused opportunity format`); фазовый план на 3/6/12/24 мес., выбор модели запуска (`article-first / page-first / hybrid / commercial-first / glossary-and-comparison-first / AI-structured-first`); отдельные модификаторы для SaaS, e-commerce, B2B, local, affiliate.
- [вывод] Хороший противовес «блогоцентричному» SEO: диагностирует `format mismatch` и ситуации, когда `redesign instead of new content` даёт больше эффекта, чем выпуск новых статей.

---

## Prompts 24 — Prompts\24-Content Format Fit Analyzer (lite).pdf.txt

- [факт: Prompts\24-Content Format Fit Analyzer (lite).pdf.txt, стр. 1–2] Сжатая в ~4.4× версия промпта #24 (2 стр., 105 строк vs 726). Сохраняет 11 входных полей, краткий список всех 19 фаз, 5 правил анализа и 17 пунктов формата вывода.
- [факт: Prompts\24-Content Format Fit Analyzer (lite).pdf.txt, стр. 2, строки 79–105] Мелкое несоответствие внутри текста промпта: в строке 79 указано «Структурируй ответ строго по 19 пунктам», но фактически перечислено 17 пунктов (1–17, как в полной версии).
- [вывод] Компактный шаблон, перед использованием стоит поправить «19» → «17» в строке 79, чтобы модель не додумывала два лишних раздела.

---

## Prompts 25 — Prompts\25-AI Search Opportunity Scanner.pdf.txt

- [факт: Prompts\25-AI Search Opportunity Scanner.pdf.txt, стр. 1–12] 19-фазный промпт (12 стр., 749 строк, 16 разделов вывода). Роль: senior SEO strategist, AI-search analyst, answer-engine visibility researcher, specialist по citation-ready content design. Главный принцип: не путать **AI visibility** и **organic clicks**; проектировать **dual strategy** — разделять сегменты, где нужно `earn citations` (присутствие в ответе ИИ), и сегменты, где нужно `click-defense` (сохранить клик ради монетизации/интерактива/лидов). (Конкретные AI-поверхности вроде AI Overviews — скоропортящееся, проверить по первоисточнику.)
- [факт: Prompts\25-AI Search Opportunity Scanner.pdf.txt, стр. 1–8] Ключевые слои анализа (Фазы 1–16):
  - Фазы 1–4: оценка AI-чувствительности ниши (`AI-sensitive / AI-neutral / AI-opportunistic`), 15 AI-sensitive сегментов, 15 query classes (от `what is` до `high-stakes advisory` и `local decision`), матрица `AI risk vs AI opportunity` с 4 решениями (`defend clicks / earn citations / build canonical asset / deprioritize`).
  - Фазы 5–7: 17 требований `answerability` (concise definitions, explicit distinctions, short answer blocks, canonical summaries вверху страницы, consistent entity naming, source/freshness transparency), `entity clarity & retrieval readiness`, `trust & source requirements`.
  - Фазы 8–10: 25 типов страниц по AI visibility / citation / click-defense; 9 стратегических ролей контента (`citation magnets`, `click defenders`, `canonical knowledge assets`, `trust anchors`, `conversion-support`, `entity-definition`, `comparison influence`, `retention-support`, `AI-friendly support layers`); аудит `competitor AI-readiness`.
  - Фазы 11–13: 15 типов `AI opportunity wedges`, `AI-risk zones` (где ответы ИИ закрывают интент слишком рано), и отдельный слой **click-defense requirements** (11 причин защищать клик — от direct monetization и pricing nuance до interactive tools и gated next steps — и как проектировать страницу/сниппет, чтобы заработать клик).
  - Фазы 14–16: влияние на воронку/монетизацию (сдвиг важности с TOFU на MOFU и brand recall), fit по 9 бизнес-моделям, operational/resource fit.
- [факт: Prompts\25-AI Search Opportunity Scanner.pdf.txt, стр. 8–12] Фазы 17–19 и финал (раздел 16): скоринг (14 компонентов → 8 итоговых скоров, включая `best citation asset`, `best click-defense asset`, `AI resilience`), 7 категорий интерпретации, roadmap на 3/6/12/24 мес., выбор модели запуска (`citation-first / click-defense-first / hybrid / glossary-first / trust-first / canonical-asset-first`); отдельные модификаторы для SaaS, e-commerce, B2B, affiliate, media, local.
- [вывод] Самое ценное в #25 — трезвое разделение на `citation magnets` (где видимость без клика работает на бренд/доверие) и `click defenders` (где потеря клика убивает монетизацию, поэтому нельзя просто «отдавать всё в коротком ответе»).

---

## Prompts 25 — Prompts\25-AI Search Opportunity Scanner (lite).pdf.txt

- [факт: Prompts\25-AI Search Opportunity Scanner (lite).pdf.txt, стр. 1–2] Сжатая в ~3.3× версия промпта #25 (2 стр., 123 строки vs 749). Сохраняет 12 входных полей, краткий перечень всех 19 фаз (dual strategy: `click capture + answer presence`, `citation magnets` vs `click defenders`), 3 ключевых правила анализа и все 16 пунктов формата вывода (включая скоринг 1–10/1–100 и roadmap на 3–24 мес.).
- [вывод] Аккуратная компактная версия #25 без структурных потерь и дефектов.
