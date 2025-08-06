# 🤖 Bot de Discord para Gestión de Servidores

Bot de Discord que permite gestionar servidores locales ejecutándose en sesiones de screen. Ideal para reiniciar servidores caídos, verificar estados y ejecutar comandos de mantenimiento desde Discord.

## ✨ Características

- 📱 **Gestión de sesiones screen** locales
- 🎮 **Comandos slash** modernos de Discord
- 🔒 **Sistema de permisos** para comandos críticos
- 📊 **Verificación de estado** del servidor en tiempo real
- ⚡ **Inicio/Parada/Reinicio** de servidores en screen
- 📄 **Visualización de logs** del servidor
- 🛠️ **Comandos personalizados** con protecciones de seguridad
- 📝 **Logging completo** de todas las acciones
- 🖥️ **Información del sistema** (CPU, RAM, disco)

## 📋 Requisitos Previos

### 1. Bot de Discord
1. Ve a [Discord Developer Portal](https://discord.com/developers/applications)
2. Crea una nueva aplicación
3. Ve a la sección "Bot" y crea un bot
4. Copia el token del bot
5. Habilita "Message Content Intent" en Bot settings
6. Invita el bot a tu servidor con permisos de aplicaciones de slash commands

### 2. VPS Ubuntu
- Ubuntu 18.04 o superior
- Screen instalado (`sudo apt install screen`)
- Python 3.8 o superior
- Usuario con permisos para ejecutar el servidor

## 🚀 Instalación

### 1. Transferir archivos al VPS

```bash
# Subir archivos al VPS (desde tu PC)
scp -r botDiscord/ usuario@tu-vps:/home/usuario/

# Conectar al VPS
ssh usuario@tu-vps
cd botDiscord

# Ejecutar setup automático
./setup.sh
```

### 2. Configurar variables de entorno

```bash
# El setup ya creó el archivo .env
# Editarlo con tus configuraciones
nano .env
```

### 3. Configurar el archivo .env

```env
# Discord Bot Configuration
DISCORD_TOKEN=tu_token_del_bot_aqui
GUILD_ID=id_de_tu_servidor_discord

# Server Configuration
SCREEN_NAME=minecraft-server
SERVER_PATH=/home/usuario/minecraft
SERVER_START_COMMAND=java -Xmx2G -Xms1G -jar server.jar nogui

# Bot Permissions - IDs de usuarios autorizados
AUTHORIZED_USERS=123456789012345678,987654321098765432
```

### 4. Obtener IDs necesarios

#### ID del servidor Discord:
1. Habilita "Modo desarrollador" en Discord (Configuración > Avanzado > Modo desarrollador)
2. Click derecho en tu servidor → "Copiar ID"

#### ID de usuario Discord:
1. Click derecho en tu usuario → "Copiar ID"

### 5. Configurar comandos del servidor

Ejemplos de configuración para diferentes tipos de servidores:

#### Minecraft Server:
```env
SERVER_START_COMMAND=systemctl start minecraft-server
SERVER_STOP_COMMAND=systemctl stop minecraft-server
SERVER_STATUS_COMMAND=systemctl status minecraft-server
SERVER_RESTART_COMMAND=systemctl restart minecraft-server
```

#### Web Server (Apache/Nginx):
```env
SERVER_START_COMMAND=systemctl start apache2
SERVER_STOP_COMMAND=systemctl stop apache2
SERVER_STATUS_COMMAND=systemctl status apache2
SERVER_RESTART_COMMAND=systemctl restart apache2
```

#### Base de datos (MySQL):
```env
SERVER_START_COMMAND=systemctl start mysql
SERVER_STOP_COMMAND=systemctl stop mysql
SERVER_STATUS_COMMAND=systemctl status mysql
SERVER_RESTART_COMMAND=systemctl restart mysql
```

#### Docker Container:
```env
SERVER_START_COMMAND=docker start mi_contenedor
SERVER_STOP_COMMAND=docker stop mi_contenedor
SERVER_STATUS_COMMAND=docker ps -f name=mi_contenedor
SERVER_RESTART_COMMAND=docker restart mi_contenedor
```

## 🎮 Uso

### Iniciar el bot

```bash
# Activar entorno virtual
venv\\Scripts\\activate

# Ejecutar el bot
python bot.py
```

### Comandos disponibles

| Comando | Descripción | Autorización |
|---------|-------------|--------------|
| `/ping` | Verifica si el bot funciona | Todos |
| `/help` | Muestra ayuda del bot | Todos |
| `/system_info` | Información del sistema | Solo autorizados |
| `/server_status` | Verifica estado del servidor | Solo autorizados |
| `/screen_list` | Lista sesiones de screen | Solo autorizados |
| `/start_server` | Inicia el servidor | Solo autorizados |
| `/stop_server` | Detiene el servidor | Solo autorizados |
| `/restart_server` | Reinicia el servidor | Solo autorizados |
| `/server_logs [líneas]` | Muestra logs del servidor | Solo autorizados |
| `/send_command <comando>` | Envía comando al servidor | Solo autorizados |
| `/custom_command <comando>` | Ejecuta comando del sistema | Solo autorizados |

### Ejemplos de uso

```
/server_status
→ Muestra si el servidor está funcionando

/restart_server
→ Reinicia el servidor si está caído

/custom_command df -h
→ Verifica espacio en disco

/custom_command ps aux | grep minecraft
→ Verifica procesos de minecraft
```

## 🔒 Seguridad

### Comandos bloqueados
Por seguridad, ciertos comandos están bloqueados:
- `rm` (eliminar archivos)
- `dd` (manipulación de discos)
- `mkfs`, `fdisk`, `parted` (formateo)
- Redirecciones peligrosas (`>`, `>>`)

### Mejores prácticas

1. **Usa clave SSH** en lugar de password
2. **Limita usuarios autorizados** solo a administradores
3. **Revisa logs regularmente** (archivo `bot.log`)
4. **Configura firewall** en el VPS
5. **Usa usuario con permisos limitados** para SSH

### Configurar clave SSH

```bash
# Generar clave SSH (en tu PC)
ssh-keygen -t rsa -b 4096 -f ~/.ssh/discord_bot_key

# Copiar clave pública al VPS
ssh-copy-id -i ~/.ssh/discord_bot_key.pub usuario@tu_vps

# Configurar en .env
VPS_SSH_KEY_PATH=C:/Users/tu_usuario/.ssh/discord_bot_key
```

## 🐛 Solución de Problemas

### Error de autenticación SSH
```
❌ Error de autenticación SSH
```
**Solución:**
- Verifica credenciales en `.env`
- Prueba SSH manualmente: `ssh usuario@tu_vps`
- Verifica que la clave SSH tenga permisos correctos

### Bot no responde
```
Bot no aparece online
```
**Solución:**
- Verifica el token de Discord
- Asegúrate de que el bot esté invitado al servidor
- Revisa permisos del bot (necesita enviar mensajes y usar slash commands)

### Comando no autorizado
```
❌ Acceso Denegado
```
**Solución:**
- Añade tu ID de usuario a `AUTHORIZED_USERS` en `.env`
- Reinicia el bot después de cambiar configuración

### Error de conexión al VPS
```
❌ Error SSH: [Errno 10060] Se agotó el tiempo
```
**Solución:**
- Verifica que el VPS esté accesible
- Confirma puerto SSH (por defecto 22)
- Revisa firewall del VPS

## 📝 Logs

El bot guarda logs en `bot.log` incluyendo:
- Inicio/parada del bot
- Comandos ejecutados y por quién
- Errores de conexión
- Accesos denegados

## 🔄 Ejecutar como servicio (Opcional)

### En Windows (con Task Scheduler):
1. Abre "Programador de tareas"
2. Crear tarea básica
3. Configurar para ejecutar al inicio
4. Comando: `C:\\ruta\\al\\proyecto\\venv\\Scripts\\python.exe C:\\ruta\\al\\proyecto\\bot.py`

### En Linux (systemd):
```bash
# Crear archivo de servicio
sudo nano /etc/systemd/system/discord-bot.service

# Contenido del archivo:
[Unit]
Description=Discord Server Manager Bot
After=network.target

[Service]
Type=simple
User=tu_usuario
WorkingDirectory=/ruta/al/proyecto
ExecStart=/ruta/al/proyecto/venv/bin/python bot.py
Restart=always

[Install]
WantedBy=multi-user.target

# Habilitar servicio
sudo systemctl enable discord-bot
sudo systemctl start discord-bot
```

## 📞 Soporte

Si tienes problemas:

1. Revisa los logs en `bot.log`
2. Verifica configuración en `.env`
3. Prueba conexión SSH manualmente
4. Asegúrate de que el bot tenga permisos en Discord

## 🤝 Contribuir

¡Las contribuciones son bienvenidas! Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature
3. Haz commit de tus cambios
4. Push a la rama
5. Abre un Pull Request

## 📜 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.