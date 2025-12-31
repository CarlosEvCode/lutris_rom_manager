"""
Scanner de MAME - Obtiene nombres reales de juegos desde MAME AppImage
"""
import subprocess
import os
import re

class MAMEScanner:
    """Scanner para obtener nombres reales de ROMs de MAME"""
    
    def __init__(self, mame_appimage_path: str):
        self.mame_path = mame_appimage_path
    
    def scan_roms(self, rom_folder: str) -> dict:
        """
        Escanea ROMs y obtiene sus nombres reales usando MAME
        Retorna diccionario: {slug: real_name}
        """
        if not os.path.exists(self.mame_path):
            raise FileNotFoundError(f"MAME AppImage no encontrado: {self.mame_path}")
        
        if not os.path.exists(rom_folder):
            raise FileNotFoundError(f"Carpeta de ROMs no encontrada: {rom_folder}")
        
        # Listar archivos .zip y .7z
        files = [f for f in os.listdir(rom_folder) 
                if f.lower().endswith(('.zip', '.7z'))]
        
        if not files:
            return {}
        
        # Mapear cada ROM a su nombre real
        game_map = {}
        for filename in files:
            slug = os.path.splitext(filename)[0]
            real_name = self._get_mame_name(slug)
            if real_name:
                game_map[slug] = real_name
        
        return game_map
    
    def _get_mame_name(self, slug: str) -> str:
        """Obtiene el nombre real de un ROM usando MAME -listfull <slug>"""
        try:
            result = subprocess.run(
                [self.mame_path, '-listfull', slug],
                capture_output=True,
                text=True,
                timeout=30  # MAME puede tardar en arrancar
            )
            
            if result.returncode != 0:
                return None
            
            # Parsear la salida
            # Formato: slug    "Full Name (Region) [Other Info]"
            for line in result.stdout.splitlines():
                if line.startswith(slug):
                    # Extraer texto entre comillas
                    match = re.search(r'"([^"]+)"', line)
                    if match:
                        full_text = match.group(1)
                        # Limpiar el nombre
                        return self._clean_mame_name(full_text)
        except:
            pass
        
        return None
    
    def _clean_mame_name(self, name: str) -> str:
        """Limpia el nombre extraído de MAME"""
        # Tomar solo la primera parte si hay "/"
        if "/" in name:
            name = name.split("/")[0].strip()
        
        # Eliminar paréntesis con información regional
        name = re.sub(r'\s*\(.*?\)', '', name).strip()
        
        # Si hay " - " o ": ", tomar solo la primera parte más importante
        for sep in [" - ", ": "]:
            if sep in name:
                parts = name.split(sep)
                # Tomar la parte más larga o la primera si es significativa
                if len(parts[0]) > 2:
                    name = parts[0].strip()
                    break
        
        return name
    
    def get_real_name(self, slug: str) -> str:
        """Obtiene nombre real de un ROM específico"""
        return self._get_mame_name(slug) or slug

