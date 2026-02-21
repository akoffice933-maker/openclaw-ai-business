# AI-бизнес на базе OpenClaw

Автономная команда AI-агентов для ведения бизнеса 24/7.

## 📋 Описание

Проект создает полностью автономную команду AI-агентов на базе фреймворка OpenClaw:

- **Accountant Bot** — учет доходов/расходов, выставление счетов
- **Marketer Bot** — поиск трендов, анализ конкурентов, генерация идей
- **Sales Bot** — обработка лидов, квалификация, закрытие сделок
- **HR Bot** — поиск фрилансеров, проверка резюме, планирование собеседований

## 🚀 Быстрый старт

### Вариант 1: Docker (рекомендуется)

```bash
# Запуск контейнера
docker-compose up -d

# Проверка статуса
docker-compose ps

# Просмотр логов
docker-compose logs -f openclaw
```

### Вариант 2: Локальная установка

```bash
# Установка Node.js 22+
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt-get install -y nodejs

# Установка OpenClaw
npm install -g openclaw@latest

# Проверка версии (должна быть >= v2026.2.17)
openclaw --version

# Запуск шлюза
openclaw gateway --port 18789
```

## 📁 Структура проекта

```
AI-бизнеса на базе OpenClaw/
├── config/
│   └── openclaw.json          # Конфигурация безопасности
├── skills/
│   ├── accountant-bot/        # Агент-бухгалтер
│   ├── marketer-bot/          # Агент-маркетолог
│   ├── sales-bot/             # Агент-продажник
│   └── hr-bot/                # Агент-кадровик
├── data/                       # Данные агентов (создается автоматически)
├── docker-compose.yml
└── README.md
```

## 🔧 Настройка

### 1. Конфигурация API ключей

Создайте файл `.env` в корне проекта:

```bash
# AI модели
ANTHROPIC_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here

# Поиск (Tavily)
TAVILY_API_KEY=your_key_here

# Telegram (для интеграции)
TELEGRAM_BOT_TOKEN=your_token_here

# Криптовалюта (MoltsPay)
MOLTSPAY_API_KEY=your_key_here
```

### 2. Настройка безопасности

Отредактируйте `config/openclaw.json`:
- Замените токен доступа на случайный
- Добавьте необходимые API в `urlAllowlist`
- Настройте `rateLimit` под ваши нужды

### 3. Установка навыков

```bash
# Копирование навыков в директорию OpenClaw
cp -r skills/* ~/.openclaw/skills/

# Или через symlink (для разработки)
ln -s $(pwd)/skills/accountant-bot ~/.openclaw/skills/accountant-bot
```

## 🤖 Использование агентов

### Accountant Bot

```bash
# Выставить счет
openclaw session "Выстави счет для Иванов Иван на сумму 150 USDC"

# Проверить оплату
openclaw session "Проверь оплату по счету INV-20260221-001"

# Получить отчет
openclaw session "Сколько мы заработали за последнюю неделю?"
```

### Marketer Bot

```bash
# Найти тренды
openclaw session "Найди тренды в AI для маркетологов"

# Анализ конкурентов
openclaw session "Проанализируй конкурента openclaw"

# Идеи для контента
openclaw session "Предложи 5 идей для постов про OpenClaw"
```

### Sales Bot

```bash
# Обработать лида
openclaw session "Обработай нового лида: Иван, +7-999-123-45-67, интересуется тарифом Pro"
```

### HR Bot

```bash
# Поиск кандидата
openclaw session "Найди копирайтера для Telegram-канала, бюджет 30$/пост"

# Проверка резюме
openclaw session "Проверь резюме, которое прислали на почту"
```

## 🔒 Безопасность

### Проверка навыков на вредоносность

```bash
# Установка Bitdefender AI Skills Checker
curl -fsSL https://bitdefender.com/ai-skills-checker/install.sh | bash

# Проверка всех навыков
ai-skills-checker scan-all

# Проверка конкретного навыка
ai-skills-checker scan ~/.openclaw/skills/accountant-bot
```

### Аудит безопасности OpenClaw

```bash
# Полный аудит
openclaw security audit --fix

# Проверка открытых портов
openclaw security audit --ports

# Проверка прав доступа
openclaw security audit --permissions
```

## 📊 Мониторинг

```bash
# Статус шлюза
curl http://localhost:18789/health

# Просмотр логов
tail -f ~/.openclaw/logs/openclaw.log

# Активные сессии
openclaw sessions list
```

## ⚠️ Важные предупреждения

1. **Безопасность** — OpenClaw дает агентам доступ к файловой системе. Всегда включайте sandbox.
2. **API ключи** — Никогда не коммитьте `.env` файл в репозиторий.
3. **Rate limits** — Настройте ограничения запросов для контроля расходов.
4. **Резервное копирование** — Регулярно бэкапьте `~/.openclaw/data/` и `~/.openclaw/sessions/`.

## 📈 Ожидаемый доход

- **Первые недели**: $3–30 на простых навыках
- **Через 1-2 месяца**: $100–300/мес при активном продвижении
- **Топ-кейсы**: до $4,300/мес (веб-скрапинг), $12,700 за несколько месяцев

## 🛠 Устранение проблем

Смотрите раздел "Устранение неполадок" в оригинальной инструкции.

## 📚 Ресурсы

- [Официальная документация OpenClaw](https://openclaw.ai)
- [ClawHub — каталог навыков](https://clawhub.ai)
- [Moltbook — сообщество](https://moltbook.com)
- [Исходная инструкция](AI-бизнеса%20на%20базе%20OpenClaw.txt)

## 📄 Лицензия

MIT (свободное распространение с указанием авторства)
