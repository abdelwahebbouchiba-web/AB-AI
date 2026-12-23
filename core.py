
"""
AB-AI — Core Intelligence Engine
Version: 1.0.0
Author: Abdelwahab Bouchiba

Supported languages:
- Modern Standard Arabic
- Standard French
- Standard English

No dialects. No additional languages.
"""

from __future__ import annotations

import json
import re
import unicodedata

from datetime import datetime
from pathlib import Path
from typing import Optional


class ABAI:

    VERSION = "1.0.0"
    NAME = "AB-AI"

    LANGUAGES = ("ar", "fr", "en")

    LANGUAGE_NAMES = {
        "ar": "العربية الفصحى",
        "fr": "Français",
        "en": "English"
    }

    DIALECT_MARKERS = {
        "ar": {
            "شنوة", "شنو", "كيفاش", "برشة",
            "باهي", "نحب", "نجم", "توا",
            "علاش", "وينك", "قداش", "مريقل"
        }
    }

    MESSAGES = {
        "ar": {
            "welcome": "مرحباً، أنا AB-AI. كيف يمكنني مساعدتك؟",
            "empty": "يرجى كتابة طلبك أولاً.",
            "unsupported": "هذه اللغة غير مدعومة. اللغات المتاحة: العربية الفصحى والفرنسية والإنجليزية.",
            "dialect": "يرجى استخدام اللغة العربية الفصحى دون لهجات.",
            "identity": "أنا AB-AI، نظام ذكاء اصطناعي قيد التطوير.",
            "time": "الوقت الحالي: ",
            "help": "يمكنني استقبال النصوص وتحليل الطلبات وإدارة سجل المحادثة.",
            "unknown": "استقبلت طلبك، لكنني لا أملك بعد معلومات كافية لتقديم إجابة موثوقة."
        },
        "fr": {
            "welcome": "Bonjour, je suis AB-AI. Comment puis-je vous aider ?",
            "empty": "Veuillez saisir votre demande.",
            "unsupported": "Cette langue n'est pas prise en charge. Langues disponibles : arabe standard, français et anglais.",
            "dialect": "Veuillez utiliser le français standard, sans dialectes.",
            "identity": "Je suis AB-AI, un système d'intelligence artificielle en développement.",
            "time": "Heure actuelle : ",
            "help": "Je peux recevoir des textes, analyser des demandes et gérer l'historique des conversations.",
            "unknown": "J'ai reçu votre demande, mais je ne dispose pas encore de suffisamment d'informations pour fournir une réponse fiable."
        },
        "en": {
            "welcome": "Hello, I am AB-AI. How can I help you?",
            "empty": "Please enter your request.",
            "unsupported": "This language is not supported. Available languages: Standard Arabic, French and English.",
            "dialect": "Please use standard English without dialects.",
            "identity": "I am AB-AI, an artificial intelligence system under development.",
            "time": "Current time: ",
            "help": "I can receive text, analyze requests and manage conversation history.",
            "unknown": "I received your request, but I do not yet have enough information to provide a reliable answer."
        }
    }

    def __init__(self, memory_file="ab_ai_memory.json"):

        self.name = self.NAME
        self.version = self.VERSION

        self.memory_file = Path(memory_file)
        self.history = []

        self.load_memory()

    # -------------------------
    # TEXT NORMALIZATION
    # -------------------------

    def normalize(self, text: str) -> str:

        if not isinstance(text, str):
            return ""

        text = unicodedata.normalize("NFC", text)
        text = text.strip()

        return re.sub(r"\s+", " ", text)

    # -------------------------
    # LANGUAGE DETECTION
    # -------------------------

    def detect_language(self, text: str) -> Optional[str]:

        text = self.normalize(text)

        if not text:
            return None

        arabic_chars = len(
            re.findall(r"[\u0600-\u06FF]", text)
        )

        latin_words = re.findall(
            r"[a-zA-ZÀ-ÿ]+", text.lower()
        )

        if arabic_chars > 0:
            return "ar"

        if not latin_words:
            return None

        words = set(latin_words)

        french_markers = {
            "bonjour", "merci", "comment", "pourquoi",
            "avec", "vous", "nous", "une", "des",
            "les", "est", "sont", "je", "suis",
            "dans", "pour", "français", "aidez"
        }

        english_markers = {
            "hello", "the", "what", "where", "when",
            "how", "why", "with", "you", "your",
            "this", "that", "is", "are", "please",
            "help", "english", "can"
        }

        fr_score = len(words & french_markers)
        en_score = len(words & english_markers)

        if fr_score > en_score:
            return "fr"

        if en_score > fr_score:
            return "en"

        # Ambiguous Latin text is not classified by guess.
        return None

    # -------------------------
    # INPUT VALIDATION
    # -------------------------

    def validate_input(self, text: str):

        text = self.normalize(text)

        if not text:
            return False, None, "empty"

        language = self.detect_language(text)

        if language is None:
            return False, None, "unsupported"

        if language == "ar":

            words = set(re.findall(
                r"[\u0600-\u06FF]+", text
            ))

            if words & self.DIALECT_MARKERS["ar"]:
                return False, language, "dialect"

        return True, language, None

    # -------------------------
    # BASIC INTENT ANALYSIS
    # -------------------------

    def analyze_intent(self, text: str, language: str):

        text = text.lower()

        patterns = {
            "identity": {
                "ar": ["من أنت", "ما اسمك", "اسمك"],
                "fr": ["qui es-tu", "ton nom", "votre nom"],
                "en": ["who are you", "your name", "what is your name"]
            },

            "time": {
                "ar": ["الوقت", "الساعة", "كم الساعة"],
                "fr": ["heure", "quelle heure"],
                "en": ["time", "what time", "current time"]
            },

            "help": {
                "ar": ["مساعدة", "ماذا تستطيع", "قدراتك"],
                "fr": ["aide", "capacités", "que peux-tu"],
                "en": ["help", "capabilities", "what can you do"]
            }
        }

        for intent, languages in patterns.items():

            for phrase in languages[language]:

                if phrase in text:
                    return intent

        return "general"

    # -------------------------
    # RESPONSE ENGINE
    # -------------------------

    def think(self, text: str, language: str):

        intent = self.analyze_intent(text, language)

        messages = self.MESSAGES[language]

        if intent == "identity":
            return messages["identity"]

        if intent == "time":

            current_time = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            return messages["time"] + current_time

        if intent == "help":
            return messages["help"]

        return messages["unknown"]

    # -------------------------
    # MEMORY MANAGEMENT
    # -------------------------

    def load_memory(self):

        if not self.memory_file.exists():
            self.history = []
            return

        try:
            with self.memory_file.open(
                "r", encoding="utf-8"
            ) as file:

                data = json.load(file)

                if isinstance(data, list):
                    self.history = data
                else:
                    self.history = []

        except (OSError, ValueError):
            self.history = []

    def save_memory(self):

        try:
            with self.memory_file.open(
                "w", encoding="utf-8"
            ) as file:

                json.dump(
                    self.history[-1000:],
                    file,
                    ensure_ascii=False,
                    indent=2
                )

            return True

        except OSError:
            return False

    def clear_memory(self):

        self.history = []
        return self.save_memory()

    # -------------------------
    # MAIN RESPONSE
    # -------------------------

    def respond(self, text: str):

        valid, language, error = self.validate_input(text)

        if not valid:

            if error == "empty":
                return self.MESSAGES["ar"]["empty"]

            if error == "dialect":
                return self.MESSAGES["ar"]["dialect"]

            return self.MESSAGES["ar"]["unsupported"]

        question = self.normalize(text)

        answer = self.think(question, language)

        record = {
            "timestamp": datetime.now().isoformat(),
            "language": language,
            "question": question,
            "answer": answer
        }

        self.history.append(record)

        self.history = self.history[-1000:]

        self.save_memory()

        return answer

    # -------------------------
    # SYSTEM INFORMATION
    # -------------------------

    def system_info(self):

        return {
            "name": self.name,
            "version": self.version,
            "supported_languages": list(self.LANGUAGES),
            "language_names": self.LANGUAGE_NAMES,
            "history_records": len(self.history),
            "memory_enabled": True
        }


# -------------------------
# APPLICATION ENTRY POINT
# -------------------------

if __name__ == "__main__":

    ai = ABAI()

    print("=" * 40)
    print("AB-AI")
    print("Version:", ai.version)
    print("Author: Abdelwahab Bouchiba")
    print("=" * 40)

    print(ai.MESSAGES["en"]["welcome"])
    print("Type exit to close.")

    while True:

        try:
            user_input = input("\nYou: ")

            if user_input.strip().lower() in {
                "exit", "quit"
            }:
                print("AB-AI: Goodbye.")
                break

            response = ai.respond(user_input)

            print("\nAB-AI:", response)

        except KeyboardInterrupt:
            print("\nAB-AI: Goodbye.")
            break
