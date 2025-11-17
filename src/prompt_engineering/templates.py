from pathlib import Path
import yaml

TEMPLATE_PATH = Path(__file__).parents[1].parent / 'config' / 'prompt_templates.yaml'

class PromptTemplates:
    def __init__(self):
        with open(TEMPLATE_PATH, 'r', encoding='utf-8') as f:
            self._data = yaml.safe_load(f)

    def get(self, name: str):
        return self._data.get(name)
