"""
Inyector de ROMs de Nintendo Wii
"""
from core.base_injector import BaseInjector

class NintendoWiiInjector(BaseInjector):
    """Inyector específico para Nintendo Wii con Dolphin"""
    
    def _create_yaml_for_game(self, game_slug: str, rom_path: str, timestamp: int, **kwargs) -> str:
        """Crea YAML específico para Dolphin (Wii)"""
        yaml_content = f"""game:
  main_file: '{rom_path}'
  platform: '1'
system: {{}}
"""
        return self._create_lutris_yaml(game_slug, rom_path, timestamp, yaml_content)
