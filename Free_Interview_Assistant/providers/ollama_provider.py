import urllib.request
import json
from typing import Optional

from .base import BaseProvider


class OllamaProvider(BaseProvider):
    """Локальная модель через Ollama"""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "qwen2.5-coder:14b"):
        self.base_url = base_url.rstrip("/")
        self.model = model
    
    @property
    def name(self) -> str:
        return f"Ollama ({self.model})"
    
    def is_available(self) -> bool:
        try:
            req = urllib.request.Request(f"{self.base_url}/api/tags", method="GET", timeout=5)
            with urllib.request.urlopen(req) as response:
                return response.status == 200
        except:
            return False
    
    def chat(self, messages: list[dict], temperature: float = 0.7, max_tokens: int = 2000) -> str:
        """Отправка запроса к Ollama"""
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }
        
        req = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                data = json.loads(response.read().decode("utf-8"))
                return data.get("message", {}).get("content", "❌ Пустой ответ")
        except Exception as e:
            return f"❌ Ошибка Ollama: {e}"