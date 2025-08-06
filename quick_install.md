# 🚀 Instalación Rápida para tu VPS

## Pasos para instalar en tu VPS:

### 1. Subir archivos al VPS
```bash
# Desde tu PC, subir los archivos
scp -r botDiscord/ root@tu-vps:/root/

# O si usas otro usuario:
scp -r botDiscord/ usuario@tu-vps:/home/usuario/
```

### 2. Conectar al VPS e instalar
```bash
# Conectar
ssh root@tu-vps

# Ir al directorio
cd botDiscord

# Dar permisos a scripts
chmod +x setup.sh start.sh install_service.sh

# Ejecutar instalación automática
./setup.sh
```

### 3. Configurar específicamente para tu servidor
```bash
# Editar configuración
nano .env

# Copiar esta configuración exacta:
```

```env
# Discord Bot Configuration
DISCORD_TOKEN=tu_token_del_bot_aqui
GUILD_ID=id_de_tu_servidor_discord

# Server Configuration - CONFIGURADO PARA TU SERVIDOR
SCREEN_NAME=mc
SERVER_PATH=/root/cosasMiacra
SERVER_START_COMMAND=./run.sh

# Bot Permissions - CONFIGURADO PARA ACCESO POR CANAL
ACCESS_MODE=channels
AUTHORIZED_CHANNELS=id_del_canal_donde_quieres_el_bot

# Opcional: Si quieres cambiar a solo usuarios específicos, cambia a:
# ACCESS_MODE=users  
# AUTHORIZED_USERS=tu_id_de_discord_aqui
```

### 4. Obtener token del bot Discord
1. Ve a https://discord.com/developers/applications
2. Crea nueva aplicación → Bot → Copia el token
3. Invita el bot a tu servidor con permisos de Slash Commands

### 5. Obtener IDs necesarios
```bash
# Para activar "Modo desarrollador" en Discord:
# Discord → Configuración → Avanzado → Modo desarrollador ✅

# ID del servidor Discord:
# 1. Click derecho en tu servidor → "Copiar ID"

# ID del canal (IMPORTANTE para ACCESS_MODE=channels):
# 1. Click derecho en el canal donde quieres el bot → "Copiar ID"
# 2. Ese ID va en AUTHORIZED_CHANNELS

# Si prefieres usar usuarios específicos:
# Tu ID de Discord: Click derecho en tu perfil → "Copiar ID"
```

### 6. Iniciar el bot
```bash
# Opción 1: Ejecutar directamente
./start.sh

# Opción 2: Instalar como servicio (recomendado)
sudo ./install_service.sh
```

## 🎮 Comandos principales:

- `/server_status` - Ver si el servidor está funcionando
- `/start_server` - Iniciar servidor (ejecuta tu run.sh en screen)
- `/stop_server` - Detener servidor
- `/restart_server` - Reiniciar servidor
- `/server_logs 50` - Ver últimos 50 logs
- `/send_command <comando>` - Enviar comando al servidor

## 🔧 Gestión del servicio:

```bash
# Ver estado
sudo systemctl status discord-bot

# Ver logs en tiempo real
sudo journalctl -u discord-bot -f

# Reiniciar servicio
sudo systemctl restart discord-bot
```