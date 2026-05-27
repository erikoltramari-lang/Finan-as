import json
import os


class ConfigManager:
    """Gerencia leitura/escrita do arquivo config.json."""

    def __init__(self, path="config.json"):
        self.path = path

    def default(self):
        return {
            "shortcuts": [
                {"command": "/1", "message": "Olá! Em que posso ajudar?", "active": True},
                {"command": "/2", "message": "Obrigado pelo contato. Retorno em breve.", "active": True},
            ],
            "min_char_delay": 0.03,
            "max_char_delay": 0.09,
            "enter_delay": 0.4,
            "auto_enter": True,
        }

    def load(self):
        if not os.path.exists(self.path):
            data = self.default()
            self.save(data)
            return data

        try:
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            data = self.default()
            self.save(data)
            return data

    def save(self, data):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
