import re
from typing import Callable, Optional


class AudioProcessor:
    """Обработка распознанной речи"""
    
    # Фразы-шум
    NOISE_WORDS = {
        "о'кей", "ага", "угу", "ну", "так", "давай", "смотри", 
        "ладно", "хорошо", "окей", "понял", "ясно", "эм", "ээ"
    }
    
    # Признаки вопроса
    QUESTION_SIGNS = [
        "?", "что", "как", "почему", "какие", "расскажи", "объясни",
        "принцип", "пример", "java", "spring", "класс", "метод"
    ]
    
    def __init__(self, on_question: Callable[[str], None]):
        self.on_question = on_question
        self.last_text = ""
        self.buffer = []
    
    def process(self, text: Optional[str]):
        """Обработка распознанного текста"""
        if not text:
            return
        
        text = text.strip()
        if len(text) < 5:
            return
        
        # Фильтр шума
        if text.lower() in self.NOISE_WORDS:
            return
        
        # Проверка на вопрос
        if self._is_meaningful(text):
            self.buffer.append(text)
            self.last_text = text
            self.on_question(text)
    
    def _is_meaningful(self, text: str) -> bool:
        """Проверка, является ли текст осмысленным вопросом"""
        text_lower = text.lower()
        
        # Должен содержать признаки вопроса
        has_question_sign = any(sign in text_lower for sign in self.QUESTION_SIGNS)
        
        # Или это технический термин
        has_tech_term = any(term in text_lower for term in [
            "код", "функция", "переменная", "база данных", "api", "rest"
        ])
        
        return has_question_sign or has_tech_term
    
    def get_full_question(self) -> str:
        """Получить накопленный вопрос"""
        return " ".join(self.buffer) if self.buffer else self.last_text
    
    def clear_buffer(self):
        """Очистить буфер"""
        self.buffer = []