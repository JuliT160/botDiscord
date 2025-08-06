#!/bin/bash

echo "🔧 Arreglando instalación de Python..."

# Instalar dependencias que faltan
sudo apt update
sudo apt install -y python3-full python3-venv python3.13-venv

# Limpiar entorno virtual fallido
rm -rf venv

# Crear entorno virtual correctamente
echo "🐍 Creando entorno virtual..."
python3 -m venv venv

# Verificar que funcione
if [ ! -f "venv/bin/activate" ]; then
    echo "❌ Aún no funciona, intentando con --system-site-packages..."
    python3 -m venv --system-site-packages venv
fi

# Activar y actualizar
echo "⚡ Activando entorno virtual..."
source venv/bin/activate

echo "📦 Actualizando pip..."
python -m pip install --upgrade pip

echo "📚 Instalando dependencias..."
pip install -r requirements.txt

echo "✅ ¡Arreglado! Ahora puedes usar:"
echo "./start.sh"