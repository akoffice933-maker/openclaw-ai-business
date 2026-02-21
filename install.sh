#!/bin/bash

# Скрипт быстрой установки AI-бизнеса на базе OpenClaw
# Версия: 1.0

set -e

echo "🚀 Установка AI-бизнеса на базе OpenClaw..."

# Проверка Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js не найден. Устанавливаем Node.js 22.x..."
    curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
    sudo apt-get install -y nodejs
else
    NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
    if [ "$NODE_VERSION" -lt 22 ]; then
        echo "⚠️  Версия Node.js ниже 22. Обновляем..."
        curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
        sudo apt-get install -y nodejs
    else
        echo "✅ Node.js версии $(node -v) установлен"
    fi
fi

# Установка OpenClaw
echo "📦 Установка OpenClaw..."
npm install -g openclaw@latest

# Проверка версии
OPENCLAW_VERSION=$(openclaw --version)
echo "✅ OpenClaw версии $OPENCLAW_VERSION установлен"

# Создание директорий
echo "📁 Создание директорий..."
mkdir -p ~/.openclaw/{skills,data,logs,sessions}

# Копирование навыков
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "📋 Копирование навыков..."
cp -r "$SCRIPT_DIR/skills/"* ~/.openclaw/skills/

# Копирование конфигурации
echo "⚙️  Копирование конфигурации..."
cp "$SCRIPT_DIR/config/openclaw.json" ~/.openclaw/openclaw.json

# Генерация токена
echo "🔐 Генерация токена безопасности..."
SECURE_TOKEN=$(openssl rand -hex 32)
sed -i "s/CHANGE_THIS_TOKEN_BEFORE_DEPLOYMENT/$SECURE_TOKEN/g" ~/.openclaw/openclaw.json

# Создание .env файла
if [ ! -f "$SCRIPT_DIR/.env" ]; then
    echo "📝 Создание .env файла..."
    cp "$SCRIPT_DIR/.env.example" "$SCRIPT_DIR/.env"
    echo "⚠️  Не забудьте заполнить .env файл вашими API ключами!"
fi

# Установка зависимостей Python
echo "📦 Установка Python зависимостей..."
pip3 install -r "$SCRIPT_DIR/requirements.txt"

echo ""
echo "✅ Установка завершена!"
echo ""
echo "📋 Следующие шаги:"
echo "1. Заполните .env файл вашими API ключами"
echo "2. Запустите OpenClaw: openclaw gateway --port 18789"
echo "3. Проверьте статус: curl http://localhost:18789/health"
echo ""
echo "📚 Документация: README.md"
