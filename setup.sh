#!/bin/bash

echo "========================================="
echo "   Discord Server Manager Bot Setup"
echo "========================================="
echo

# Verificar e instalar dependencias de Python
echo "🔧 Verificando dependencias de Python..."
sudo apt update
sudo apt install -y python3 python3-pip python3-venv python3-full

# Verificar si screen está instalado
if ! command -v screen &> /dev/null; then
    echo "📱 Screen no está instalado. Instalando..."
    sudo apt install -y screen
fi

echo "✅ Dependencias del sistema verificadas"

# Crear entorno virtual
echo "🐍 Creando entorno virtual..."
if ! python3 -m venv venv; then
    echo "❌ Error creando entorno virtual. Intentando instalar python3-venv..."
    sudo apt install -y python3.13-venv python3-venv
    python3 -m venv venv
fi

# Verificar que el entorno virtual se creó
if [ ! -f "venv/bin/activate" ]; then
    echo "❌ No se pudo crear el entorno virtual"
    echo "💡 Intentando con --system-site-packages..."
    python3 -m venv --system-site-packages venv
fi

# Activar entorno virtual
echo "⚡ Activando entorno virtual..."
source venv/bin/activate

# Actualizar pip
echo "📦 Actualizando pip..."
python -m pip install --upgrade pip

# Instalar dependencias
echo "📚 Instalando dependencias de Python..."
pip install -r requirements.txt

# Configurar archivo .env
if [ ! -f ".env" ]; then
    echo "⚙️ Creando archivo de configuración..."
    
    # Detectar si estamos en /root/cosasMiacra y configurar automáticamente
    if [ -f "/root/cosasMiacra/run.sh" ] && [ "$PWD" = "/root/botDiscord" ]; then
        echo "🎯 Detectado servidor en /root/cosasMiacra - Configurando automáticamente..."
        cp env_configured .env
    else
        cp env_example .env
    fi
    
    echo
    echo "========================================="
    echo "   CONFIGURACIÓN REQUERIDA"
    echo "========================================="
    echo
    echo "Se ha creado el archivo .env"
    echo "Edítalo con tus configuraciones:"
    echo
    echo "nano .env"
    echo
    echo "Configuraciones necesarias:"
    echo "1. DISCORD_TOKEN - Token de tu bot de Discord"
    echo "2. GUILD_ID - ID de tu servidor de Discord"
    echo "3. AUTHORIZED_USERS - Tu ID de Discord"
    echo
    if [ -f "/root/cosasMiacra/run.sh" ]; then
        echo "✅ Servidor detectado automáticamente en /root/cosasMiacra"
        echo "✅ Configurado para usar ./run.sh en screen 'mc'"
    else
        echo "4. SCREEN_NAME - Nombre de la sesión de screen"
        echo "5. SERVER_PATH - Ruta donde está tu servidor"
        echo "6. SERVER_START_COMMAND - Comando para iniciar tu servidor"
    fi
    echo
else
    echo "⚠️ El archivo .env ya existe"
fi

echo "========================================="
echo "   SETUP COMPLETADO"
echo "========================================="
echo
echo "Próximos pasos:"
echo "1. Edita .env: nano .env"
echo "2. Inicia el bot: ./start.sh"
echo
echo "Para crear un servicio systemd: sudo ./install_service.sh"