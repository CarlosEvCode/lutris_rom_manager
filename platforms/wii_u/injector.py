"""
Inyector de ROMs de Wii U
"""
from core.base_injector import BaseInjector

class WiiUInjector(BaseInjector):
    """Inyector específico para Wii U"""
    
    def _create_yaml_for_game(self, game_slug: str, rom_path: str, timestamp: int, **kwargs) -> str:
        """Crea YAML específico para Cemu"""
        yaml_content = f"""game:
  main_file: '{rom_path}'
system: {{}}
"""
        return self._create_lutris_yaml(game_slug, rom_path, timestamp, yaml_content)
