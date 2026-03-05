import json
import io
import wave
from typing import Optional

try:
    from vosk import Model, KaldiRecognizer
    VOSK_AVAILABLE = True
except ImportError:
    VOSK_AVAILABLE = False

try:
    import speech_recognition as sr
    SPEECH_AVAILABLE = True
except ImportError:
    SPEECH_AVAILABLE = False


class VoskRecognizer:
    """Распознавание речи через Vosk (оффлайн) с fallback на Google"""
    
    def __init__(self, model_path: str = "models/vosk-model-small-ru-en-0.22"):
        self.model_path = model_path
        self.model: Optional[Model] = None
        self.recognizer: Optional[KaldiRecognizer] = None
        
        if VOSK_AVAILABLE:
            self._load_model()
    
    def _load_model(self):
        """Загрузка Vosk модели"""
        import os
        if not os.path.exists(self.model_path):
            print(f"⚠️ Vosk модель не найдена: {self.model_path}")
            return
        
        try:
            self.model = Model(self.model_path)
            self.recognizer = KaldiRecognizer(self.model, 16000)
            self.recognizer.SetWords(True)
            print(f"✅ Vosk загружен")
        except Exception as e:
            print(f"⚠️ Ошибка Vosk: {e}")
    
    def recognize(self, audio_data: "sr.AudioData") -> Optional[str]:
        """Распознавание: Vosk → Google fallback"""
        # Пробуем Vosk
        if VOSK_AVAILABLE and self.recognizer:
            try:
                self.recognizer.Reset()
                wav_bytes = self._audio_to_wav(audio_data)
                
                if self.recognizer.AcceptWaveform(wav_bytes):
                    result = json.loads(self.recognizer.Result())
                    text = result.get("text", "").strip()
                    if text:
                        return self._post_process(text)
            except Exception as e:
                print(f"⚠️ Vosk ошибка: {e}")
        
        # Fallback на Google
        return self._google_recognize(audio_data)
    
    def _audio_to_wav(self, audio_data: "sr.AudioData") -> bytes:
        """Конвертация AudioData в WAV bytes"""
        wav_buffer = io.BytesIO()
        with wave.open(wav_buffer, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(16000)
            wav_file.writeframes(audio_data.get_raw_data())
        return wav_buffer.getvalue()
    
    def _google_recognize(self, audio_data: "sr.AudioData") -> Optional[str]:
        """Google Speech Recognition fallback"""
        if not SPEECH_AVAILABLE:
            return None
        
        r = sr.Recognizer()
        try:
            # Сначала русский
            return r.recognize_google(audio_data, language="ru-RU")
        except:
            try:
                # Потом английский
                return r.recognize_google(audio_data, language="en-US")
            except:
                return None
    
    def _post_process(self, text: str) -> str:
        """Пост-обработка распознанного текста"""
        # Исправление терминов
        corrections = {
            "солид": "SOLID",
            "ооп": "ООП",
            "джава": "Java",
            "спринг": "Spring",
            "хибернейт": "Hibernate",
        }
        
        text_lower = text.lower()
        for wrong, correct in corrections.items():
            if wrong in text_lower:
                import re
                text = re.sub(re.escape(wrong), correct, text, flags=re.IGNORECASE)
                text_lower = text.lower()
        
        return text.strip()