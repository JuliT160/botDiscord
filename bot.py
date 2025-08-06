import discord
from discord.ext import commands
import logging
import asyncio
from datetime import datetime
from config import Config
from local_manager import LocalServerManager

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ServerManagerBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        
        super().__init__(
            command_prefix='!',
            intents=intents,
            help_command=None
        )
        
        self.config = Config()
        self.server_manager = LocalServerManager()
        
    async def setup_hook(self):
        """Se ejecuta cuando el bot se inicia"""
        logger.info("Bot iniciándose...")
        
        # Sincronizar comandos slash
        try:
            synced = await self.tree.sync()
            logger.info(f"Sincronizados {len(synced)} comandos slash")
        except Exception as e:
            logger.error(f"Error sincronizando comandos: {e}")
    
    async def on_ready(self):
        """Se ejecuta cuando el bot está listo"""
        logger.info(f'{self.user} se ha conectado exitosamente!')
        logger.info(f'Bot está en {len(self.guilds)} servidores')
        
        # Cambiar estado del bot
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="el servidor 👀"
            )
        )
    
    def is_authorized(self, interaction: discord.Interaction) -> bool:
        """Verifica si el usuario/canal está autorizado para usar comandos críticos"""
        # Modo: todos tienen acceso
        if self.config.ACCESS_MODE == 'all':
            return True
        
        # Modo: acceso por canal específico
        if self.config.ACCESS_MODE == 'channels':
            return interaction.channel_id in self.config.AUTHORIZED_CHANNELS
        
        # Modo: solo usuarios específicos (por defecto)
        return interaction.user.id in self.config.AUTHORIZED_USERS
    
    async def send_embed(self, interaction, title: str, description: str, color: discord.Color):
        """Envía un embed como respuesta"""
        embed = discord.Embed(
            title=title,
            description=description,
            color=color,
            timestamp=datetime.now()
        )
        embed.set_footer(text="Server Manager Bot")
        
        if interaction.response.is_done():
            await interaction.followup.send(embed=embed)
        else:
            await interaction.response.send_message(embed=embed)

# Crear instancia del bot
bot = ServerManagerBot()

@bot.tree.command(name="ping", description="Verifica si el bot está funcionando")
async def ping(interaction: discord.Interaction):
    """Comando simple de ping"""
    latency = round(bot.latency * 1000)
    await bot.send_embed(
        interaction,
        "🏓 Pong!",
        f"Latencia: {latency}ms",
        discord.Color.green()
    )

@bot.tree.command(name="system_info", description="Muestra información del sistema")
async def system_info(interaction: discord.Interaction):
    """Muestra información del sistema"""
    if not bot.is_authorized(interaction):
        await bot.send_embed(
            interaction,
            "❌ Acceso Denegado",
            "No tienes permisos para usar este comando.",
            discord.Color.red()
        )
        return
    
    await interaction.response.defer(thinking=True)
    
    try:
        success, output = await bot.server_manager.get_system_info()
        
        if success:
            await bot.send_embed(
                interaction,
                "📊 Información del Sistema",
                output,
                discord.Color.blue()
            )
        else:
            await bot.send_embed(
                interaction,
                "❌ Error",
                output,
                discord.Color.red()
            )
    except Exception as e:
        await bot.send_embed(
            interaction,
            "❌ Error",
            f"Error obteniendo información: {str(e)}",
            discord.Color.red()
        )

@bot.tree.command(name="server_status", description="Verifica el estado del servidor")
async def server_status(interaction: discord.Interaction):
    """Verifica el estado del servidor"""
    if not bot.is_authorized(interaction):
        await bot.send_embed(
            interaction,
            "❌ Acceso Denegado",
            "No tienes permisos para usar este comando.",
            discord.Color.red()
        )
        return
    
    await interaction.response.defer(thinking=True)
    
    try:
        success, output = await bot.server_manager.check_server_in_screen(bot.config.SCREEN_NAME)
        
        if success:
            status_emoji = "🟢"
            status_text = "FUNCIONANDO"
            color = discord.Color.green()
        else:
            status_emoji = "🔴"
            status_text = "DETENIDO"
            color = discord.Color.red()
        
        # Obtener información adicional de sesiones de screen
        screen_success, screen_output = await bot.server_manager.check_screen_sessions()
        screen_info = f"\n\n📱 **Sesiones de Screen:**\n```{screen_output[:500]}```" if screen_success else ""
        
        await bot.send_embed(
            interaction,
            f"{status_emoji} Estado del Servidor: {status_text}",
            f"{output}{screen_info}",
            color
        )
    except Exception as e:
        await bot.send_embed(
            interaction,
            "❌ Error",
            f"Error verificando estado: {str(e)}",
            discord.Color.red()
        )

@bot.tree.command(name="start_server", description="Inicia el servidor")
async def start_server(interaction: discord.Interaction):
    """Inicia el servidor"""
    if not bot.is_authorized(interaction):
        await bot.send_embed(
            interaction,
            "❌ Acceso Denegado",
            "No tienes permisos para usar este comando.",
            discord.Color.red()
        )
        return
    
    await interaction.response.defer(thinking=True)
    
    try:
        success, output = await bot.server_manager.start_server_in_screen(
            bot.config.SCREEN_NAME, 
            bot.config.SERVER_START_COMMAND, 
            bot.config.SERVER_PATH
        )
        
        if success:
            await bot.send_embed(
                interaction,
                "✅ Servidor Iniciado",
                f"El servidor se ha iniciado correctamente.\n```{output}```",
                discord.Color.green()
            )
            logger.info(f"Servidor iniciado por {interaction.user} ({interaction.user.id})")
        else:
            await bot.send_embed(
                interaction,
                "❌ Error al Iniciar Servidor",
                f"```{output}```",
                discord.Color.red()
            )
    except Exception as e:
        await bot.send_embed(
            interaction,
            "❌ Error",
            f"Error iniciando servidor: {str(e)}",
            discord.Color.red()
        )

@bot.tree.command(name="stop_server", description="Detiene el servidor")
async def stop_server(interaction: discord.Interaction):
    """Detiene el servidor"""
    if not bot.is_authorized(interaction):
        await bot.send_embed(
            interaction,
            "❌ Acceso Denegado",
            "No tienes permisos para usar este comando.",
            discord.Color.red()
        )
        return
    
    await interaction.response.defer(thinking=True)
    
    try:
        success, output = await bot.server_manager.stop_server_in_screen(bot.config.SCREEN_NAME)
        
        if success:
            await bot.send_embed(
                interaction,
                "⏹️ Servidor Detenido",
                f"El servidor se ha detenido correctamente.\n```{output}```",
                discord.Color.orange()
            )
            logger.info(f"Servidor detenido por {interaction.user} ({interaction.user.id})")
        else:
            await bot.send_embed(
                interaction,
                "❌ Error al Detener Servidor",
                f"```{output}```",
                discord.Color.red()
            )
    except Exception as e:
        await bot.send_embed(
            interaction,
            "❌ Error",
            f"Error deteniendo servidor: {str(e)}",
            discord.Color.red()
        )

@bot.tree.command(name="restart_server", description="Reinicia el servidor")
async def restart_server(interaction: discord.Interaction):
    """Reinicia el servidor"""
    if not bot.is_authorized(interaction):
        await bot.send_embed(
            interaction,
            "❌ Acceso Denegado",
            "No tienes permisos para usar este comando.",
            discord.Color.red()
        )
        return
    
    await interaction.response.defer(thinking=True)
    
    try:
        success, output = await bot.server_manager.restart_server_in_screen(
            bot.config.SCREEN_NAME, 
            bot.config.SERVER_START_COMMAND, 
            bot.config.SERVER_PATH
        )
        
        if success:
            await bot.send_embed(
                interaction,
                "🔄 Servidor Reiniciado",
                f"El servidor se ha reiniciado correctamente.\n```{output}```",
                discord.Color.blue()
            )
            logger.info(f"Servidor reiniciado por {interaction.user} ({interaction.user.id})")
        else:
            await bot.send_embed(
                interaction,
                "❌ Error al Reiniciar Servidor",
                f"```{output}```",
                discord.Color.red()
            )
    except Exception as e:
        await bot.send_embed(
            interaction,
            "❌ Error",
            f"Error reiniciando servidor: {str(e)}",
            discord.Color.red()
        )

@bot.tree.command(name="custom_command", description="Ejecuta un comando personalizado en el VPS")
async def custom_command(interaction: discord.Interaction, command: str):
    """Ejecuta un comando personalizado"""
    if not bot.is_authorized(interaction):
        await bot.send_embed(
            interaction,
            "❌ Acceso Denegado",
            "No tienes permisos para usar este comando.",
            discord.Color.red()
        )
        return
    
    # Comandos peligrosos bloqueados
    dangerous_commands = ['rm', 'sudo rm', 'dd', 'mkfs', 'fdisk', 'parted', '>', '>>', 'mv /', 'chmod 000']
    if any(danger in command.lower() for danger in dangerous_commands):
        await bot.send_embed(
            interaction,
            "❌ Comando Bloqueado",
            "Este comando está bloqueado por seguridad.",
            discord.Color.red()
        )
        return
    
    await interaction.response.defer(thinking=True)
    
    try:
        success, output = await bot.server_manager.execute_command(command)
        
        # Limitar output a 1500 caracteres
        if len(output) > 1500:
            output = output[:1500] + "\n... (salida truncada)"
        
        if success:
            await bot.send_embed(
                interaction,
                "✅ Comando Ejecutado",
                f"Comando: `{command}`\n```{output}```",
                discord.Color.green()
            )
        else:
            await bot.send_embed(
                interaction,
                "❌ Error en Comando",
                f"Comando: `{command}`\n```{output}```",
                discord.Color.red()
            )
        
        logger.info(f"Comando ejecutado por {interaction.user} ({interaction.user.id}): {command}")
    except Exception as e:
        await bot.send_embed(
            interaction,
            "❌ Error",
            f"Error ejecutando comando: {str(e)}",
            discord.Color.red()
        )

@bot.tree.command(name="server_logs", description="Muestra los últimos logs del servidor")
async def server_logs(interaction: discord.Interaction, lines: int = 20):
    """Muestra los logs del servidor"""
    if not bot.is_authorized(interaction):
        await bot.send_embed(
            interaction,
            "❌ Acceso Denegado",
            "No tienes permisos para usar este comando.",
            discord.Color.red()
        )
        return
    
    await interaction.response.defer(thinking=True)
    
    try:
        success, output = await bot.server_manager.get_server_logs(bot.config.SCREEN_NAME, lines)
        
        if success:
            await bot.send_embed(
                interaction,
                "📄 Logs del Servidor",
                output,
                discord.Color.blue()
            )
        else:
            await bot.send_embed(
                interaction,
                "❌ Error",
                output,
                discord.Color.red()
            )
    except Exception as e:
        await bot.send_embed(
            interaction,
            "❌ Error",
            f"Error obteniendo logs: {str(e)}",
            discord.Color.red()
        )

@bot.tree.command(name="send_command", description="Envía un comando al servidor")
async def send_command(interaction: discord.Interaction, command: str):
    """Envía un comando al servidor en screen"""
    if not bot.is_authorized(interaction):
        await bot.send_embed(
            interaction,
            "❌ Acceso Denegado",
            "No tienes permisos para usar este comando.",
            discord.Color.red()
        )
        return
    
    await interaction.response.defer(thinking=True)
    
    try:
        success, output = await bot.server_manager.send_command_to_server(bot.config.SCREEN_NAME, command)
        
        if success:
            await bot.send_embed(
                interaction,
                "✅ Comando Enviado",
                output,
                discord.Color.green()
            )
        else:
            await bot.send_embed(
                interaction,
                "❌ Error",
                output,
                discord.Color.red()
            )
        
        logger.info(f"Comando enviado al servidor por {interaction.user} ({interaction.user.id}): {command}")
    except Exception as e:
        await bot.send_embed(
            interaction,
            "❌ Error",
            f"Error enviando comando: {str(e)}",
            discord.Color.red()
        )

@bot.tree.command(name="screen_list", description="Lista todas las sesiones de screen")
async def screen_list(interaction: discord.Interaction):
    """Lista las sesiones de screen activas"""
    if not bot.is_authorized(interaction):
        await bot.send_embed(
            interaction,
            "❌ Acceso Denegado",
            "No tienes permisos para usar este comando.",
            discord.Color.red()
        )
        return
    
    await interaction.response.defer(thinking=True)
    
    try:
        success, output = await bot.server_manager.check_screen_sessions()
        
        if success:
            await bot.send_embed(
                interaction,
                "📱 Sesiones de Screen",
                f"```{output}```",
                discord.Color.blue()
            )
        else:
            await bot.send_embed(
                interaction,
                "❌ Error",
                f"Error listando sesiones: {output}",
                discord.Color.red()
            )
    except Exception as e:
        await bot.send_embed(
            interaction,
            "❌ Error",
            f"Error: {str(e)}",
            discord.Color.red()
        )

@bot.tree.command(name="help", description="Muestra la ayuda del bot")
async def help_command(interaction: discord.Interaction):
    """Comando de ayuda"""
    embed = discord.Embed(
        title="🤖 Server Manager Bot - Comandos",
        description="Bot para gestionar servidores locales con screen",
        color=discord.Color.blue(),
        timestamp=datetime.now()
    )
    
    embed.add_field(
        name="📊 Comandos de Estado",
        value="`/ping` - Verifica si el bot funciona\n`/system_info` - Información del sistema\n`/server_status` - Estado del servidor\n`/screen_list` - Lista sesiones de screen",
        inline=False
    )
    
    embed.add_field(
        name="🎮 Comandos de Control",
        value="`/start_server` - Inicia el servidor\n`/stop_server` - Detiene el servidor\n`/restart_server` - Reinicia el servidor",
        inline=False
    )
    
    embed.add_field(
        name="📄 Comandos de Logs",
        value="`/server_logs [líneas]` - Muestra logs del servidor\n`/send_command <comando>` - Envía comando al servidor",
        inline=False
    )
    
    embed.add_field(
        name="⚡ Comandos Avanzados",
        value="`/custom_command <comando>` - Ejecuta comando del sistema",
        inline=False
    )
    
    # Mensaje de seguridad dinámico según el modo de acceso
    if bot.config.ACCESS_MODE == 'all':
        security_msg = "Todos los usuarios pueden usar comandos de control."
    elif bot.config.ACCESS_MODE == 'channels':
        security_msg = "Solo usuarios en canales autorizados pueden usar comandos de control."
    else:
        security_msg = "Solo usuarios autorizados específicos pueden usar comandos de control."
    
    embed.add_field(
        name="🔒 Seguridad",
        value=security_msg,
        inline=False
    )
    
    embed.set_footer(text="Server Manager Bot")
    
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    try:
        # Validar configuración
        Config.validate()
        
        # Ejecutar bot
        bot.run(Config.DISCORD_TOKEN)
    except ValueError as e:
        logger.error(f"Error de configuración: {e}")
        print(f"\n❌ Error de configuración: {e}")
        print("Por favor, revisa tu archivo .env")
    except Exception as e:
        logger.error(f"Error iniciando bot: {e}")
        print(f"\n❌ Error iniciando bot: {e}")