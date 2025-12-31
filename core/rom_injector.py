"""
Inyector de ROMs en la base de datos de Lutris
"""
import os
import sqlite3
import time
from .platforms import get_platform_info

class ROMInjector:
    """Clase para inyectar ROMs en Lutris"""
    
    def __init__(self, lutris_paths, platform_key, rom_folder, progress_callback=None, custom_extensions=None):
        """
        Args:
            lutris_paths: Dict con rutas de Lutris (desde LutrisDetector)
            platform_key: Key de la plataforma (ej: '3ds', 'ps1')
            rom_folder: Ruta de la carpeta con ROMs
            progress_callback: Función callback(message, progress) para reportar progreso
            custom_extensions: Lista de extensiones personalizadas (opcional)
        """
        self.lutris_paths = lutris_paths
        self.platform_key = platform_key
        self.rom_folder = rom_folder
        self.progress_callback = progress_callback
        
        # Obtener info de la plataforma
        self.platform_info = get_platform_info(platform_key)
        if not self.platform_info:
            raise ValueError(f"Plataforma no soportada: {platform_key}")
        
        self.db_path = lutris_paths['db_path']
        self.config_dir = lutris_paths['config_dir_main']
        self.runner = self.platform_info['runner']
        self.extensions = custom_extensions if custom_extensions else self.platform_info['extensions']
        self.platform_name = self.platform_info['platform_name']
        self.disable_runtime = self.platform_info['disable_runtime']
    
    def _log(self, message, progress=None):
        """Envía un mensaje al callback de progreso"""
        if self.progress_callback:
            self.progress_callback(message, progress)
        else:
            print(message)
    
    def _create_lutris_yaml(self, game_slug, rom_path, timestamp, special_config=None):
        """
        Crea el archivo YAML de configuración para el juego
        
        Args:
            game_slug: Slug del juego
            rom_path: Ruta completa de la ROM
            timestamp: Timestamp único
            special_config: Configuración especial (para MAME, etc)
        
        Returns:
            str: Nombre base del archivo de configuración (sin extensión)
        """
        base_name = f"{game_slug}-{timestamp}"
        filename_real = f"{base_name}.yml"
        full_yaml_path = os.path.join(self.config_dir, filename_real)
        
        # Configuración específica para MAME
        if self.runner == "mame" and special_config and special_config.get("working_dir"):
            rom_dir = os.path.dirname(rom_path)
            yaml_content = f"""game:
  main_file: "{rom_path}"
  working_dir: "{rom_dir}"
system:
  disable_runtime: {str(self.disable_runtime).lower()}
  prefer_system_libs: true"""
        else:
            # Configuración estándar
            disable_runtime_str = "true" if self.disable_runtime else "false"
            yaml_content = f"""game:
  main_file: {rom_path}
system:
  disable_runtime: {disable_runtime_str}
  prefer_system_libs: true"""
        
        # Asegurar que existe el directorio
        if not os.path.exists(self.config_dir):
            os.makedirs(self.config_dir, exist_ok=True)
        
        with open(full_yaml_path, "w", encoding='utf-8') as f:
            f.write(yaml_content.strip())
        
        return base_name
    
    def _clean_old_games(self):
        """Limpia juegos antiguos del runner actual"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        self._log(f"🧹 Limpiando juegos antiguos de {self.runner}...")
        
        # 1. Obtener archivos de configuración antiguos
        cursor.execute("SELECT configpath FROM games WHERE runner = ?", (self.runner,))
        old_configs = cursor.fetchall()
        
        # 2. Borrar físicamente los archivos YAML
        for row in old_configs:
            config_id = row[0]
            if config_id:
                yaml_path = os.path.join(self.config_dir, f"{config_id}.yml")
                if os.path.exists(yaml_path):
                    try:
                        os.remove(yaml_path)
                    except Exception as e:
                        self._log(f"⚠️ No se pudo borrar {yaml_path}: {e}")
        
        # 3. Limpiar la base de datos
        cursor.execute("DELETE FROM games WHERE runner = ?", (self.runner,))
        conn.commit()
        conn.close()
    
    def inject_roms(self, clean_old=True, special_config=None):
        """
        Inyecta ROMs en la base de datos de Lutris
        
        Args:
            clean_old: Si es True, limpia juegos antiguos del mismo runner
            special_config: Configuración especial (dict)
        
        Returns:
            tuple: (num_games_added, error_message)
        """
        if not os.path.exists(self.rom_folder):
            return (0, f"❌ No existe la carpeta: {self.rom_folder}")
        
        # Limpiar juegos antiguos si se solicita
        if clean_old:
            self._clean_old_games()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        current_time = int(time.time())
        count = 0
        errors = []
        
        # Listar todos los archivos en la carpeta
        try:
            files = os.listdir(self.rom_folder)
        except Exception as e:
            return (0, f"❌ Error leyendo carpeta: {e}")
        
        # Filtrar archivos por extensión
        rom_files = [f for f in files if any(f.lower().endswith(ext) for ext in self.extensions)]
        total_files = len(rom_files)
        
        if total_files == 0:
            return (0, f"⚠️ No se encontraron archivos con extensiones {', '.join(self.extensions)}")
        
        self._log(f"🚀 Inyectando {total_files} juegos desde: {self.rom_folder}")
        
        for idx, filename in enumerate(rom_files):
            game_slug = os.path.splitext(filename)[0]
            game_name = game_slug
            full_rom_path = os.path.join(self.rom_folder, filename)
            
            unique_time = current_time + count
            
            # Crear YAML
            config_id = self._create_lutris_yaml(game_slug, full_rom_path, unique_time, special_config)
            
            try:
                # Insertar en la base de datos
                cursor.execute("""
                    INSERT INTO games (
                        name, slug, runner, executable, directory, configpath, 
                        installed, installed_at, platform, lastplayed,
                        has_custom_banner, has_custom_icon, has_custom_coverart_big, playtime
                    )
                    VALUES (?, ?, ?, NULL, NULL, ?, 1, ?, ?, 0, 0, 0, 0, 0)
                """, (game_name, game_slug, self.runner, config_id, unique_time, self.platform_name))
                
                count += 1
                progress = int((idx + 1) / total_files * 100)
                self._log(f"✅ Agregado: {game_name}", progress)
                
            except sqlite3.Error as e:
                error_msg = f"⚠️ Error con {game_name}: {e}"
                errors.append(error_msg)
                self._log(error_msg)
        
        conn.commit()
        conn.close()
        
        self._log(f"🎉 ¡Inyección completa! {count}/{total_files} juegos agregados.", 100)
        
        if errors:
            error_summary = "\n".join(errors[:5])  # Mostrar solo los primeros 5 errores
            if len(errors) > 5:
                error_summary += f"\n... y {len(errors) - 5} errores más"
            return (count, error_summary)
        
        return (count, None)
