"""
Gestor de Configuración Persistente
Comparte la configuración con lutris-visual-manager
"""
import os
import json

CONFIG_DIR = os.path.expanduser("~/.config/lutris-visual-manager/")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

DEFAULT_CONFIG = {
    "steamgriddb_api_key": "",
    "last_installation_mode": "FLATPAK",
    "last_rom_paths": {},
    "mame_executable_path": "/usr/games/mame"
}

class ConfigManager:
    """Maneja la configuración persistente de la aplicación"""
    
    def __init__(self):
        self.config = self._load_config()
    
    def _ensure_config_dir(self):
        """Crea el directorio de configuración si no existe"""
        if not os.path.exists(CONFIG_DIR):
            os.makedirs(CONFIG_DIR, exist_ok=True)
    
    def _load_config(self):
        """Carga la configuración desde el archivo JSON"""
        self._ensure_config_dir()
        
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # Merge con valores por defecto
                    config = DEFAULT_CONFIG.copy()
                    config.update(loaded_config)
                    return config
            except Exception as e:
                print(f"⚠️ Error cargando configuración: {e}")
                return DEFAULT_CONFIG.copy()
        else:
            # Crear archivo de configuración por defecto
            self._save_config(DEFAULT_CONFIG)
            return DEFAULT_CONFIG.copy()
    
    def _save_config(self, config=None):
        """Guarda la configuración en el archivo JSON"""
        self._ensure_config_dir()
        
        if config is None:
            config = self.config
        
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"❌ Error guardando configuración: {e}")
            return False
    
    def get_api_key(self):
        """Obtiene la API key de SteamGridDB"""
        return self.config.get("steamgriddb_api_key", "")
    
    def set_api_key(self, api_key):
        """Establece la API key de SteamGridDB"""
        self.config["steamgriddb_api_key"] = api_key
        return self._save_config()
    
    def get_last_installation_mode(self):
        """Obtiene el último modo de instalación usado"""
        return self.config.get("last_installation_mode", "FLATPAK")
    
    def set_last_installation_mode(self, mode):
        """Establece el último modo de instalación"""
        self.config["last_installation_mode"] = mode
        return self._save_config()
    
    def get_last_rom_path(self, platform):
        """Obtiene la última ruta de ROMs usada para una plataforma"""
        paths = self.config.get("last_rom_paths", {})
        return paths.get(platform, "")
    
    def set_last_rom_path(self, platform, path):
        """Establece la última ruta de ROMs para una plataforma"""
        if "last_rom_paths" not in self.config:
            self.config["last_rom_paths"] = {}
        
        self.config["last_rom_paths"][platform] = path
        return self._save_config()
    
    def get_mame_executable_path(self):
        """Obtiene la ruta del ejecutable MAME"""
        return self.config.get("mame_executable_path", "/usr/games/mame")
    
    def set_mame_executable_path(self, path):
        """Establece la ruta del ejecutable MAME"""
        self.config["mame_executable_path"] = path
        return self._save_config()
    
    def get_config(self):
        """Retorna la configuración completa"""
        return self.config.copy()
