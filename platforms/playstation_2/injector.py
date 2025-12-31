"""
Inyector de ROMs de PlayStation 2
"""
from core.base_injector import BaseInjector

class PlayStation2Injector(BaseInjector):
    """Inyector específico para PlayStation 2"""
    
    def _create_yaml_for_game(self, game_slug: str, rom_path: str, timestamp: int, **kwargs) -> str:
        """Crea YAML específico para PCSX2"""
        yaml_content = f"""game:
  main_file: '{rom_path}'
system: {{}}
"""
        return self._create_lutris_yaml(game_slug, rom_path, timestamp, yaml_content)
