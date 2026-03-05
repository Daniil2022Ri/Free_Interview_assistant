import json
import os
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class AppConfig:
    """Конфигурация приложения"""
    # LLM Provider
    provider_type: str = "local"  # "local" или "openrouter"
    
    # OpenRouter (облако)
    openrouter_key: str = ""
    openrouter_model: str = "arcee-ai/trinity-mini:free"
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    
    # Local (Ollama/LM Studio)
    local_base_url: str = "http://localhost:11434"  # Ollama по умолчанию
    local_model: str = "qwen2.5-coder:14b"
    
    # Пути
    prompt_file_path: str = ""  # Путь к текстовому файлу с системным промптом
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
        # Фильтруем только существующие поля
        valid_fields = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        return cls(**valid_fields)


class ConfigManager:
    """Управление конфигурацией"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config_path = config_path
        self.config = AppConfig()
        self.load()
    
    def load(self):
        """Загрузка конфигурации из файла"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.config = AppConfig.from_dict(data)
                print(f"✅ Конфиг загружен: {self.config_path}")
            except Exception as e:
                print(f"⚠️ Ошибка загрузки конфига: {e}")
                self.save()  # Создаём дефолтный
        else:
            self.save()  # Первый запуск — создаём файл
    
    def save(self):
        """Сохранение конфигурации"""
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config.to_dict(), f, indent=2, ensure_ascii=False)
            print(f"💾 Конфиг сохранён: {self.config_path}")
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
        """Промпт по умолчанию"""
        return (
            "Ты — опытный разработчик на собеседовании. "
            "Отвечай кратко, по делу, с примерами кода. "
            "Язык: русский. Формат: чётко, структурированно."
        )
    
    def validate(self) -> list[str]:
        """Проверка конфигурации, возвращает список ошибок"""
        errors = []
        
        if self.config.provider_type == "openrouter":
            if not self.config.openrouter_key:
                errors.append("OpenRouter: не указан API-ключ")
            if not self.config.openrouter_model:
                errors.append("OpenRouter: не указана модель")
        
        elif self.config.provider_type == "local":
            if not self.config.local_model:
                errors.append("Local: не указана модель")
        
        if not os.path.exists(self.config.prompt_file_path) and self.config.prompt_file_path:
            errors.append(f"Файл промпта не найден: {self.config.prompt_file_path}")
        
        return errors