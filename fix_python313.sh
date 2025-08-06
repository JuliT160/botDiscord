#!/bin/bash

echo "🔧 Arreglando problemas de Python 3.13..."

# Activar entorno virtual
source venv/bin/activate

echo "📦 Actualizando discord.py para Python 3.13..."
pip uninstall -y discord.py

# Instalar versión compatible con Python 3.13
pip install discord.py>=2.4.0

echo "🔍 Verificando instalación..."
python -c "import discord; print(f'Discord.py versión: {discord.__version__}')"

echo "✅ ¡Arreglado! Ahora prueba:"
echo "./start.sh"