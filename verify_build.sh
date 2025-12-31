#!/bin/bash
# Script para verificar que todo esté listo antes de construir AppImage

echo "========================================"
echo "  Verificación Pre-Build AppImage"
echo "========================================"
echo ""

ERRORS=0

# Verificar Python
echo -n "Python 3: "
if command -v python3 &> /dev/null; then
    VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
    echo "✓ $VERSION"
else
    echo "✗ NO ENCONTRADO"
    ERRORS=$((ERRORS+1))
fi

# Verificar Tkinter
echo -n "Tkinter: "
if python3 -c "import tkinter" 2>/dev/null; then
    echo "✓ Instalado"
else
    echo "✗ NO INSTALADO (ejecuta: sudo apt install python3-tk)"
    ERRORS=$((ERRORS+1))
fi

# Verificar PIL
echo -n "Pillow: "
if python3 -c "import PIL" 2>/dev/null; then
    echo "✓ Instalado"
else
    echo "! No instalado (se instalará con requirements.txt)"
fi

# Verificar CustomTkinter
echo -n "CustomTkinter: "
if python3 -c "import customtkinter" 2>/dev/null; then
    echo "✓ Instalado"
else
    echo "! No instalado (se instalará con requirements.txt)"
fi

# Verificar archivos requeridos
echo ""
echo "Archivos requeridos:"

FILES=(
    "main.py"
    "requirements.txt"
    "icon.png"
    "build_simple.sh"
    "core/__init__.py"
    "gui/__init__.py"
    "platforms/__init__.py"
)

for file in "${FILES[@]}"; do
    echo -n "  $file: "
    if [ -f "$file" ] || [ -d "${file%/*}" ]; then
        echo "✓"
    else
        echo "✗ FALTA"
        ERRORS=$((ERRORS+1))
    fi
done

# Verificar estructura de plataformas
echo ""
echo "Plataformas:"
PLATFORMS=("nintendo_3ds" "playstation_1" "playstation_2" "mame" "wii_u" "nintendo_wii" "nintendo_gamecube")

for platform in "${PLATFORMS[@]}"; do
    echo -n "  $platform: "
    if [ -d "platforms/$platform" ]; then
        echo "✓"
    else
        echo "✗ FALTA"
        ERRORS=$((ERRORS+1))
    fi
done

# Resumen
echo ""
echo "========================================"
if [ $ERRORS -eq 0 ]; then
    echo "✓ Todo listo para construir AppImage"
    echo ""
    echo "Ejecuta:"
    echo "  ./build_simple.sh"
    echo ""
    echo "O para método completo:"
    echo "  ./build_appimage.sh"
else
    echo "✗ Se encontraron $ERRORS problemas"
    echo "Soluciona los errores antes de continuar"
    exit 1
fi
echo "========================================"
