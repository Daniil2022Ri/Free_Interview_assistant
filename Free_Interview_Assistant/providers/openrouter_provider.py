import urllib.request
import json
from typing import Optional

from .base import BaseProvider


class OpenRouterProvider(BaseProvider):
    """Облачная модель через OpenRouter"""
    
    def __init__(self, api_key: str, model: str = "arcee-ai/trinity-mini:free", base_url: str = "https://openrouter.ai/api/v1"):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
    
    @property
    def name(self) -> str:
        return f"OpenRouter ({self.model})"
    
    def is_available(self) -> bool:
        if not self.api_key:
            return False
        try:
            req = urllib.request.Request(
                f"{self.base_url}/models",
                headers={"Authorization": f"Bearer {self.api_key}"},
                method="GET",
                timeout=5
            )
            with urllib.request.urlopen(req) as response:
                return response.status == 200
        except:
            return False
    
    def chat(self, messages: list[dict], temperature: float = 0.7, max_tokens: int = 2000) -> str:
        """Отправка запроса к OpenRouter"""
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost",
                "X-Title": "Free Interview Assistant"
            },
            method="POST"
        )
        
        try:
            with urllib.request.urlopen(req, timeout=40) as response:
                data = json.loads(response.read().decode("utf-8"))
                
                if "choices" in data and data["choices"]:
                    content = data["choices"][0].get("message", {}).get("content")
                    return content.strip() if content else "❌ Пустой ответ"
                
                return f"❌ Ошибка API: {data.get('error', 'Неизвестная ошибка')}"
                
        except Exception as e:
            return f"❌ Ошибка OpenRouter: {e}"