# Поиск ниш для YouTube-каналов без ведущего в кадре

Открытый skill для поиска и проверки актуальных ниш на YouTube. Он работает с форматами Long и Shorts, проверяет правила YouTube, спрос, конкурентов, поисковые запросы и риски монетизации. Итог сохраняется в понятный HTML-отчёт на русском языке.

Автор: [YouTube-канал «АВТОНОМИКА»](https://www.youtube.com/@avtonomica).

## Самая простая установка

Подходит для Codex, Claude Code и других программ, которые поддерживает `skills.sh`:

```bash
npx skills add notageek88/faceless-youtube-niche-research
```

Команда покажет найденные программы и предложит выбрать, куда установить skill. Отдельная регистрация на skills.sh не нужна. При стандартных настройках команда отправляет обезличенную статистику установки; её можно отключить переменной `DISABLE_TELEMETRY=1`.

[Открыть страницу skill в каталоге skills.sh](https://www.skills.sh/notageek88/faceless-youtube-niche-research/faceless-youtube-niche-research).

## Codex

### Windows PowerShell

```powershell
New-Item -ItemType Directory -Force "$HOME\.agents\skills" | Out-Null
git clone https://github.com/notageek88/faceless-youtube-niche-research.git "$HOME\.agents\skills\faceless-youtube-niche-research"
```

### macOS или Linux

```bash
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/notageek88/faceless-youtube-niche-research.git "$HOME/.agents/skills/faceless-youtube-niche-research"
```

После установки откройте новую задачу Codex. Skill можно вызвать явно:

```text
$faceless-youtube-niche-research найди актуальные русскоязычные ниши для Shorts, регион — Германия.
```

## Claude.ai

Этот способ подходит для обычного сайта и приложения Claude:

1. Скачайте [последний ZIP-файл skill](https://github.com/notageek88/faceless-youtube-niche-research/releases/latest/download/faceless-youtube-niche-research.zip).
2. В Claude откройте `Настройки → Возможности` и включите создание файлов и выполнение кода.
3. Откройте `Настроить → Skills`.
4. Нажмите `+`, затем `Создать skill` и `Загрузить skill`.
5. Выберите скачанный ZIP и включите добавленный skill.

Claude будет подключать его автоматически, когда запрос подходит по смыслу.

## Claude Code

### Windows PowerShell

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
git clone https://github.com/notageek88/faceless-youtube-niche-research.git "$HOME\.claude\skills\faceless-youtube-niche-research"
```

### macOS или Linux

```bash
mkdir -p "$HOME/.claude/skills"
git clone https://github.com/notageek88/faceless-youtube-niche-research.git "$HOME/.claude/skills/faceless-youtube-niche-research"
```

В Claude Code skill вызывается командой:

```text
/faceless-youtube-niche-research
```

## ChatGPT

На 31 августа 2026 года в официальной документации OpenAI нет подтверждённой инструкции, позволяющей установить произвольный GitHub `SKILL.md` прямо в обычный ChatGPT. Поэтому мы не предлагаем несуществующую кнопку или ненадёжный обходной путь.

Есть два официально подтверждённых варианта:

- использовать skill в Codex по инструкции выше;
- загрузить ZIP в OpenAI Skills API — интерфейс OpenAI для разработчиков.

Пример для OpenAI Skills API:

```python
from openai import OpenAI

client = OpenAI()

with open("faceless-youtube-niche-research.zip", "rb") as archive:
    skill = client.skills.create(files=archive)

print(skill.id)
```

Для этого варианта нужны установленная библиотека `openai`, API-ключ OpenAI и доступ проекта к Skills API. Загрузка в API не означает автоматическую установку в личный ChatGPT.

## Обновление

Если skill установлен через Git:

```bash
git -C ~/.agents/skills/faceless-youtube-niche-research pull
```

Для Claude Code замените `.agents` на `.claude`. Если использовалась команда skills.sh:

```bash
npx skills update
```

## Что входит

- проверка текущих правил YouTube до поиска ниш;
- сигналы YouTube, Google, TikTok и Instagram;
- поисковые запросы и честная отметка `неизвестно`, если объём поиска недоступен;
- конкуренты, молодые каналы и ролики, которые заметно обогнали обычные результаты канала;
- отдельная оценка для Long и Shorts;
- группы «Лучшие возможности», «Для эксперимента» и «Избегать»;
- понятный HTML-отчёт на русском языке;
- копирайт и ссылка на канал «АВТОНОМИКА».

## Проверка пакета

```bash
python scripts/validate_skill.py .
```

## Официальные источники по установке

- [OpenAI Skills API](https://developers.openai.com/api/reference/python/resources/skills/methods/create)
- [Skills в Claude.ai](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
- [Skills в Claude Code](https://code.claude.com/docs/en/skills)
- [Установка через skills.sh](https://www.skills.sh/docs/cli)

## Важно

Skill не обещает просмотры, быстрый рост, подключение монетизации или доход. Автор канала сам отвечает за качество роликов, права на материалы, соблюдение правил и свои решения.

## Лицензия

MIT. См. [LICENSE](LICENSE).
