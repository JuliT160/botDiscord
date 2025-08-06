#!/bin/bash

echo "🔍 Verificando configuración del servidor..."
echo

# Verificar si existe el directorio del servidor
if [ -d "/root/cosasMiacra" ]; then
    echo "✅ Directorio del servidor encontrado: /root/cosasMiacra"
else
    echo "❌ No se encontró el directorio /root/cosasMiacra"
    exit 1
fi

# Verificar si existe run.sh
if [ -f "/root/cosasMiacra/run.sh" ]; then
    echo "✅ Script run.sh encontrado"
    
    # Verificar permisos de ejecución
    if [ -x "/root/cosasMiacra/run.sh" ]; then
        echo "✅ run.sh tiene permisos de ejecución"
    else
        echo "⚠️ run.sh no tiene permisos de ejecución"
        echo "💡 Ejecuta: chmod +x /root/cosasMiacra/run.sh"
    fi
else
    echo "❌ No se encontró run.sh en /root/cosasMiacra"
    exit 1
fi

echo
echo "📱 Verificando sesiones de screen..."
screen -ls

echo
echo "🖥️ Información del sistema:"
echo "💾 Espacio en disco:"
df -h /

echo
echo "🧠 Memoria:"
free -h

echo
echo "📊 CPU:"
top -bn1 | grep "Cpu(s)"

echo
echo "✅ Verificación completada!"
echo
echo "Para iniciar tu servidor en screen manualmente:"
echo "cd /root/cosasMiacra && screen -dmS mc ./run.sh"
echo
echo "Para ver el screen:"
echo "screen -r mc"