#!/bin/bash

echo "========================================="
echo "   Discord Server Manager Bot"
echo "========================================="
echo

# Verificar si existe el entorno virtual
if [ ! -d "venv" ]; then
    echo "❌ No se encontró el entorno virtual."
    echo "Por favor ejecuta: ./setup.sh"
    exit 1
fi

# Verificar si existe el archivo .env
if [ ! -f ".env" ]; then
    echo "❌ No se encontró el archivo .env"
    echo "Por favor copia env_example a .env y configúralo"
    exit 1
fi

echo "⚡ Activando entorno virtual..."
source venv/bin/activate

echo "🤖 Iniciando bot..."
echo
python3 bot.py

echo
echo "🛑 Bot detenido."