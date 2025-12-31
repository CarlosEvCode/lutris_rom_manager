"""
Descargador de metadatos para PlayStation 2
"""
from core.base_metadata import BaseMetadataDownloader

class PlayStation2Metadata(BaseMetadataDownloader):
    """Descargador específico para PlayStation 2"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Correcciones manuales específicas de PS2
        self.manual_fixes = {
            'God_of_War': 'God of War',
            'God_of_War_II': 'God of War II',
            'Shadow_of_the_Colossus': 'Shadow of the Colossus',
            'Final_Fantasy_X': 'Final Fantasy X',
            'Kingdom_Hearts': 'Kingdom Hearts'
        }
