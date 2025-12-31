#!/bin/bash
# Launcher para Lutris ROM Manager

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🎮 Iniciando Lutris ROM Manager..."
echo ""

# Verificar Python3
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 no está instalado"
    exit 1
fi

# Verificar si están instaladas las dependencias
if ! python3 -c "import customtkinter" 2>/dev/null; then
    echo "⚠️  Las dependencias no están instaladas."
    echo "📦 Instalando dependencias..."
    echo ""
    pip install -r "$SCRIPT_DIR/requirements.txt"
    if [ $? -ne 0 ]; then
        echo "❌ Error al instalar dependencias"
        exit 1
    fi
    echo ""
fi

# Ejecutar la aplicación
cd "$SCRIPT_DIR"
python3 main.py

exit $?
