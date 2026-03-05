from abc import ABC, abstractmethod


class BaseProvider(ABC):
    """Абстрактный базовый класс для LLM провайдеров"""
    
    @abstractmethod
    def chat(self, messages: list[dict], temperature: float = 0.7, max_tokens: int = 2000) -> str:
        """Отправка сообщений и получение ответа"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Проверка доступности провайдера"""
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Название провайдера"""
        pass