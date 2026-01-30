"""
Scanner de MAME - Obtiene nombres reales de juegos desde MAME AppImage
"""
import subprocess
import os
import re

class MAMEScanner:
    """Scanner para obtener nombres reales de ROMs de MAME usando batch listfull"""
    
    def __init__(self, mame_appimage_path: str):
        self.mame_path = mame_appimage_path
        self._db_cache = {}  # Cache {slug: real_name}
        self._db_loaded = False
    
    def _load_mame_db(self):
        """Carga la base de datos completa de MAME en memoria"""
        if self._db_loaded:
            return

        print("⏳ Cargando base de datos de MAME (esto demora unos segundos la primera vez)...")
        try:
            # Ejecutar -listfull una sola vez para TODO el set
            result = subprocess.run(
                [self.mame_path, '-listfull'],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode != 0:
                print("❌ Error ejecutando MAME -listfull")
                return
            
            # Parsear la salida masiva
            count = 0
            for line in result.stdout.splitlines():
                parts = line.split(maxsplit=1)
                if len(parts) >= 2:
                    slug = parts[0].strip()
                    raw_name = parts[1].strip()
                    
                    # Extraer comillas si existen
                    match = re.search(r'"([^"]+)"', raw_name)
                    if match:
                        full_name = match.group(1)
                    else:
                        full_name = raw_name
                    
                    self._db_cache[slug] = self._clean_mame_name(full_name)
                    count += 1
            
            self._db_loaded = True
            print(f"✅ Base de datos MAME cargada: {count} juegos procesados")
            
        except Exception as e:
            print(f"⚠️ Error cargando DB de MAME: {e}")
    
    def scan_roms(self, rom_folder: str) -> dict:
        """
        Escanea ROMs y obtiene sus nombres reales usando la DB en memoria
        """
        if not os.path.exists(self.mame_path):
            raise FileNotFoundError(f"MAME AppImage no encontrado: {self.mame_path}")
        
        if not os.path.exists(rom_folder):
            raise FileNotFoundError(f"Carpeta de ROMs no encontrada: {rom_folder}")
        
        # Cargar DB (una sola vez)
        self._load_mame_db()
        
        # Listar archivos
        files = [f for f in os.listdir(rom_folder) 
                if f.lower().endswith(('.zip', '.7z'))]
        
        if not files:
            return {}
        
        game_map = {}
        for filename in files:
            slug = os.path.splitext(filename)[0]
            
            # Búsqueda instantánea en memoria
            real_name = self._db_cache.get(slug)
            
            if real_name:
                game_map[slug] = real_name
            else:
                # Si no se encuentra, usar el slug
                pass
        
        return game_map
    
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
                if len(parts[0]) > 2:
                    name = parts[0].strip()
                    break
        
        return name
    
    def get_real_name(self, slug: str) -> str:
        """Obtiene nombre real (requiere cargar DB previamente)"""
        # Si la DB no está cargada, intentamos cargarla, aunque este método
        # raramente se llama de forma aislada en el flujo actual
        if not self._db_loaded:
            self._load_mame_db()
            
        return self._db_cache.get(slug) or slug

