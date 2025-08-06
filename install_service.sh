#!/bin/bash

echo "========================================="
echo "   Instalación como Servicio Systemd"
echo "========================================="
echo

# Verificar si se ejecuta como root
if [ "$EUID" -ne 0 ]; then
    echo "❌ Este script debe ejecutarse como root"
    echo "Usa: sudo ./install_service.sh"
    exit 1
fi

# Obtener usuario actual (el que ejecutó sudo)
REAL_USER=${SUDO_USER:-$USER}
CURRENT_DIR=$(pwd)

echo "👤 Usuario: $REAL_USER"
echo "📁 Directorio: $CURRENT_DIR"

# Crear archivo de servicio
cat > /etc/systemd/system/discord-bot.service << EOF
[Unit]
Description=Discord Server Manager Bot
After=network.target

[Service]
Type=simple
User=$REAL_USER
Group=$REAL_USER
WorkingDirectory=$CURRENT_DIR
ExecStart=$CURRENT_DIR/venv/bin/python $CURRENT_DIR/bot.py
Restart=always
RestartSec=10

# Variables de entorno
Environment=PYTHONPATH=$CURRENT_DIR

[Install]
WantedBy=multi-user.target
EOF

echo "✅ Archivo de servicio creado: /etc/systemd/system/discord-bot.service"

# Recargar systemd
systemctl daemon-reload

# Habilitar servicio
systemctl enable discord-bot

echo "✅ Servicio habilitado"

echo
echo "========================================="
echo "   Comandos del Servicio"
echo "========================================="
echo
echo "Iniciar:    sudo systemctl start discord-bot"
echo "Detener:    sudo systemctl stop discord-bot"
echo "Reiniciar:  sudo systemctl restart discord-bot"
echo "Estado:     sudo systemctl status discord-bot"
echo "Logs:       sudo journalctl -u discord-bot -f"
echo "Deshabilitar: sudo systemctl disable discord-bot"
echo
echo "¿Quieres iniciar el servicio ahora? (y/n)"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    systemctl start discord-bot
    echo "✅ Servicio iniciado"
    echo
    echo "Estado del servicio:"
    systemctl status discord-bot --no-pager
fi