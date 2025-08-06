import subprocess
import asyncio
import logging
import psutil
import os
from typing import Tuple, Optional
from config import Config

logger = logging.getLogger(__name__)

class LocalServerManager:
    def __init__(self):
        self.config = Config()
    
    async def execute_command(self, command: str, shell: bool = True) -> Tuple[bool, str]:
        """
        Ejecuta un comando localmente en el VPS
        
        Args:
            command: Comando a ejecutar
            shell: Si usar shell para ejecutar el comando
            
        Returns:
            Tuple[bool, str]: (éxito, output/error)
        """
        try:
            # Ejecutar comando de forma asíncrona
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                shell=shell
            )
            
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=60)
            
            # Decodificar output
            output = stdout.decode('utf-8').strip()
            error = stderr.decode('utf-8').strip()
            
            if process.returncode == 0:
                return True, output
            else:
                return False, error if error else output
                
        except asyncio.TimeoutError:
            logger.error("Timeout ejecutando comando")
            return False, "❌ Timeout: El comando tardó más de 60 segundos"
        except Exception as e:
            logger.error(f"Error ejecutando comando: {e}")
            return False, f"❌ Error: {str(e)}"
    
    async def check_screen_sessions(self) -> Tuple[bool, str]:
        """Lista las sesiones de screen activas"""
        return await self.execute_command("screen -ls")
    
    async def check_server_in_screen(self, screen_name: str) -> Tuple[bool, str]:
        """Verifica si existe una sesión de screen específica"""
        success, output = await self.execute_command("screen -ls")
        if success:
            if screen_name in output:
                if "Attached" in output or "Detached" in output:
                    return True, f"✅ Screen '{screen_name}' está activo"
                else:
                    return False, f"❌ Screen '{screen_name}' no está funcionando correctamente"
            else:
                return False, f"❌ Screen '{screen_name}' no encontrado"
        return False, "❌ Error verificando sesiones de screen"
    
    async def start_server_in_screen(self, screen_name: str, server_command: str, server_path: str = None) -> Tuple[bool, str]:
        """Inicia el servidor en una sesión de screen"""
        try:
            # Verificar si ya existe la sesión
            exists, status_msg = await self.check_server_in_screen(screen_name)
            if exists:
                return True, f"✅ El servidor '{screen_name}' ya está ejecutándose\n{status_msg}"
            
            # Verificar si existe una sesión sin procesos (screen vacío)
            success, screen_list = await self.execute_command("screen -ls")
            if success and screen_name in screen_list:
                if "Dead" in screen_list or "dead" in screen_list:
                    # Limpiar sesiones muertas
                    await self.execute_command(f"screen -wipe {screen_name}")
            
            # Construir comando
            if server_path:
                command = f"cd {server_path} && screen -dmS {screen_name} {server_command}"
            else:
                command = f"screen -dmS {screen_name} {server_command}"
            
            success, output = await self.execute_command(command)
            
            if success:
                # Verificar que se creó correctamente
                await asyncio.sleep(3)  # Esperar un poco más
                check_success, check_output = await self.check_server_in_screen(screen_name)
                if check_success:
                    return True, f"✅ Servidor '{screen_name}' iniciado correctamente"
                else:
                    # Intentar verificar si existe pero no responde
                    list_success, list_output = await self.execute_command("screen -ls")
                    if list_success and screen_name in list_output:
                        return True, f"✅ Servidor '{screen_name}' iniciado (puede estar arrancando...)"
                    else:
                        return False, f"❌ Error: El servidor no se inició correctamente"
            else:
                return False, f"❌ Error iniciando servidor: {output}"
                
        except Exception as e:
            return False, f"❌ Error: {str(e)}"
    
    async def stop_server_in_screen(self, screen_name: str) -> Tuple[bool, str]:
        """Detiene un servidor en screen enviando 'stop' y luego matando la sesión"""
        try:
            # Verificar si existe
            exists, _ = await self.check_server_in_screen(screen_name)
            if not exists:
                return False, f"❌ El servidor '{screen_name}' no está ejecutándose"
            
            # Enviar comando 'stop' al screen
            stop_cmd = f"screen -S {screen_name} -p 0 -X stuff 'stop^M'"
            await self.execute_command(stop_cmd)
            
            # Esperar un poco para que se detenga correctamente
            await asyncio.sleep(5)
            
            # Verificar si se detuvo
            exists, _ = await self.check_server_in_screen(screen_name)
            if not exists:
                return True, f"✅ Servidor '{screen_name}' detenido correctamente"
            
            # Si no se detuvo, matar la sesión
            kill_cmd = f"screen -S {screen_name} -X quit"
            success, output = await self.execute_command(kill_cmd)
            
            if success:
                return True, f"✅ Servidor '{screen_name}' forzado a detenerse"
            else:
                return False, f"❌ Error deteniendo servidor: {output}"
                
        except Exception as e:
            return False, f"❌ Error: {str(e)}"
    
    async def restart_server_in_screen(self, screen_name: str, server_command: str, server_path: str = None) -> Tuple[bool, str]:
        """Reinicia un servidor (detiene y vuelve a iniciar)"""
        # Detener servidor
        stop_success, stop_msg = await self.stop_server_in_screen(screen_name)
        
        # Esperar un poco
        await asyncio.sleep(3)
        
        # Iniciar servidor
        start_success, start_msg = await self.start_server_in_screen(screen_name, server_command, server_path)
        
        if stop_success and start_success:
            return True, f"🔄 Servidor reiniciado:\n{stop_msg}\n{start_msg}"
        else:
            return False, f"❌ Error en reinicio:\nStop: {stop_msg}\nStart: {start_msg}"
    
    async def get_system_info(self) -> Tuple[bool, str]:
        """Obtiene información del sistema"""
        try:
            # CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memoria
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            memory_used = memory.used / (1024**3)  # GB
            memory_total = memory.total / (1024**3)  # GB
            
            # Disco
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            disk_used = disk.used / (1024**3)  # GB
            disk_total = disk.total / (1024**3)  # GB
            
            # Uptime
            uptime_seconds = psutil.boot_time()
            import time
            uptime = time.time() - uptime_seconds
            uptime_hours = uptime / 3600
            
            info = f"""🖥️ **Información del Sistema**
📊 **CPU:** {cpu_percent}%
🧠 **RAM:** {memory_used:.1f}GB / {memory_total:.1f}GB ({memory_percent}%)
💾 **Disco:** {disk_used:.1f}GB / {disk_total:.1f}GB ({disk_percent}%)
⏰ **Uptime:** {uptime_hours:.1f} horas"""
            
            return True, info
            
        except Exception as e:
            return False, f"❌ Error obteniendo info del sistema: {str(e)}"
    
    async def get_server_logs(self, screen_name: str, lines: int = 20) -> Tuple[bool, str]:
        """Obtiene los últimos logs del servidor desde screen"""
        try:
            # Usar screen -S nombre -X hardcopy para obtener el contenido
            temp_file = f"/tmp/{screen_name}_logs.txt"
            hardcopy_cmd = f"screen -S {screen_name} -X hardcopy {temp_file}"
            
            success, _ = await self.execute_command(hardcopy_cmd)
            if success:
                # Leer el archivo temporal
                read_cmd = f"tail -n {lines} {temp_file} 2>/dev/null || echo 'No hay logs disponibles'"
                success, output = await self.execute_command(read_cmd)
                
                # Limpiar archivo temporal
                await self.execute_command(f"rm -f {temp_file}")
                
                if success and output.strip():
                    return True, f"📄 **Últimos {lines} logs de '{screen_name}':**\n```\n{output}\n```"
                else:
                    return False, "❌ No hay logs disponibles o el servidor no está ejecutándose"
            else:
                return False, "❌ Error accediendo a los logs del servidor"
                
        except Exception as e:
            return False, f"❌ Error obteniendo logs: {str(e)}"
    
    async def send_command_to_server(self, screen_name: str, command: str) -> Tuple[bool, str]:
        """Envía un comando al servidor en screen"""
        try:
            # Verificar si existe la sesión (incluso si no detectamos el servidor activo)
            list_success, list_output = await self.execute_command("screen -ls")
            if not (list_success and screen_name in list_output):
                return False, f"❌ La sesión de screen '{screen_name}' no existe"
            
            # Enviar comando
            screen_cmd = f"screen -S {screen_name} -p 0 -X stuff '{command}^M'"
            success, output = await self.execute_command(screen_cmd)
            
            if success:
                return True, f"✅ Comando '{command}' enviado a '{screen_name}'"
            else:
                return False, f"❌ Error enviando comando: {output}"
                
        except Exception as e:
            return False, f"❌ Error: {str(e)}"
    
    async def attach_to_existing_screen(self, screen_name: str) -> Tuple[bool, str]:
        """Verifica y se conecta a una sesión de screen existente"""
        try:
            # Listar sesiones de screen
            list_success, list_output = await self.execute_command("screen -ls")
            
            if not list_success:
                return False, "❌ Error listando sesiones de screen"
            
            if screen_name in list_output:
                # La sesión existe, verificar su estado
                if "Attached" in list_output:
                    return True, f"✅ Sesión '{screen_name}' existe y está activa (Attached)"
                elif "Detached" in list_output:
                    return True, f"✅ Sesión '{screen_name}' existe y está disponible (Detached)"
                else:
                    return True, f"✅ Sesión '{screen_name}' existe"
            else:
                return False, f"❌ No existe ninguna sesión llamada '{screen_name}'"
                
        except Exception as e:
            return False, f"❌ Error: {str(e)}"