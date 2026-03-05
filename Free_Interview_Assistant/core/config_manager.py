import json
import os
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class AppConfig:
    """Конфигурация приложения"""
    provider_type: str = "local"
    
    # OpenRouter
    openrouter_key: str = ""
    openrouter_model: str = "arcee-ai/trinity-mini:free"
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    
    # Local
    local_base_url: str = "http://localhost:11434"
    local_model: str = "qwen2.5-coder:14b"
    
    # Пути
    prompt_file_path: str = ""
    vosk_model_path: str = "models/vosk-model-small-ru-en-0.22"
    screenshot_dir: str = "screenshots"
    
    # Аудио
    audio_device_index: Optional[int] = None
    energy_threshold: int = 400
    
    # Горячие клавиши
    key_listen: str = "f1"
    key_answer: str = "f2"
    key_screenshot: str = "f3"
    
    def to_dict(self) -> dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> "AppConfig":
        valid_fields = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        return cls(**valid_fields)


class ConfigManager:
    def __init__(self, config_path: str = "config.json"):
        self.config_path = config_path
        self.config = AppConfig()
        self.load()
    
    def load(self):
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.config = AppConfig.from_dict(data)
                print(f"✅ Конфиг загружен")
            except Exception as e:
                print(f"⚠️ Ошибка загрузки: {e}")
                self.save()
        else:
            self.save()
    
    def save(self):
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config.to_dict(), f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")
    
    def get_prompt_content(self) -> str:
        """Загрузка системного промпта из файла"""
        if not self.config.prompt_file_path:
            return self._get_default_prompt()
        
        try:
            with open(self.config.prompt_file_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
                return content if content else self._get_default_prompt()
        except Exception as e:
            print(f"⚠️ Не удалось загрузить промпт: {e}")
            return self._get_default_prompt()
    
    def _get_default_prompt(self) -> str:
        return (
            "Ты — опытный разработчик на собеседовании. "
            "Отвечай кратко, по делу, с примерами кода. "
            "Язык: русский. Формат: чётко, структурированно."
        )
    
    def validate(self) -> list[str]:
        errors = []
        
        if self.config.provider_type == "openrouter":
            if not self.config.openrouter_key:
                errors.append("OpenRouter: не указан API-ключ")
        
        elif self.config.provider_type == "local":
            if not self.config.local_model:
                errors.append("Local: не указана модель")
        
        if self.config.prompt_file_path and not os.path.exists(self.config.prompt_file_path):
            errors.append(f"Файл промпта не найден: {self.config.prompt_file_path}")
        
        return errors