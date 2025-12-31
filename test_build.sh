#!/bin/bash
# Test rápido del empaquetado

echo "Probando construcción de AppImage..."
echo ""

cd /home/carlos/Descargas/Carpeta\ nueva/lutris_rom_manager

echo "Método disponible: build_simple.sh"
echo ""
echo "Para construir el AppImage ejecuta:"
echo "  cd '/home/carlos/Descargas/Carpeta nueva/lutris_rom_manager'"
echo "  ./build_simple.sh"
echo ""
echo "Archivos preparados:"
ls -lh build_*.sh icon.png requirements.txt 2>/dev/null
echo ""
echo "Para más información ver: EMPAQUETADO.md"
