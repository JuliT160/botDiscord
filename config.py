import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

class Config:
    # Discord Bot
    DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
    GUILD_ID = int(os.getenv('GUILD_ID', 0))
    
    # Server Configuration
    SCREEN_NAME = os.getenv('SCREEN_NAME', 'minecraft-server')
    SERVER_PATH = os.getenv('SERVER_PATH', '/home/user/minecraft')
    SERVER_START_COMMAND = os.getenv('SERVER_START_COMMAND', 'java -Xmx2G -Xms1G -jar server.jar nogui')
    
    # Authorization Settings
    AUTHORIZED_USERS = [
        int(user_id.strip()) 
        for user_id in os.getenv('AUTHORIZED_USERS', '').split(',') 
        if user_id.strip()
    ]
    AUTHORIZED_CHANNELS = [
        int(channel_id.strip()) 
        for channel_id in os.getenv('AUTHORIZED_CHANNELS', '').split(',') 
        if channel_id.strip()
    ]
    
    # Control de acceso: 'users' solo usuarios específicos, 'channels' todos en canales específicos, 'all' todos
    ACCESS_MODE = os.getenv('ACCESS_MODE', 'users')
    
    @classmethod
    def validate(cls):
        """Valida que todas las configuraciones necesarias estén presentes"""
        missing = []
        
        if not cls.DISCORD_TOKEN:
            missing.append('DISCORD_TOKEN')
        if not cls.SCREEN_NAME:
            missing.append('SCREEN_NAME')
        if not cls.SERVER_START_COMMAND:
            missing.append('SERVER_START_COMMAND')
            
        if missing:
            raise ValueError(f"Faltan las siguientes configuraciones: {', '.join(missing)}")
        
        return True