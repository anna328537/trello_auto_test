import configparser
import json
from pathlib import Path

class ConfigReader:
    def __init__(self, config_path):
        path = Path(config_path)
        if not path.is_absolute():
            path = Path(__file__).resolve().parents[1] / path
        self.config = configparser.ConfigParser()
        loaded = self.config.read(path, encoding='utf-8')
        if not loaded:
            raise FileNotFoundError(f'找不到設定檔：{path}')

    def get(self, section, key):
        return self.config.get(section, key)

    def get_json(self, section, key):
        return json.loads(self.config.get(section, key))



