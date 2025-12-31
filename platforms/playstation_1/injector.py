"""
Inyector de ROMs de PlayStation 1
"""
from core.base_injector import BaseInjector

class PlayStation1Injector(BaseInjector):
    """Inyector específico para PlayStation 1"""
    
    def _create_yaml_for_game(self, game_slug: str, rom_path: str, timestamp: int, **kwargs) -> str:
        """Crea YAML específico para DuckStation"""
        yaml_content = f"""game:
  main_file: '{rom_path}'
system: {{}}
"""
        return self._create_lutris_yaml(game_slug, rom_path, timestamp, yaml_content)
