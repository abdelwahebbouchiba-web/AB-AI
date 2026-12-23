
"""
AB-AI — Text Generation Engine
Version: 1.1.0
Author: Abdelwahab Bouchiba

Supported languages:
- Modern Standard Arabic
- Standard French
- Standard English

Rule-based text generation engine.
No external dependencies.
"""

import re
import unicodedata


class GenerationEngine:

    VERSION = "1.1.0"

    LANGUAGES = ("ar", "fr", "en")

    LANGUAGE_NAMES = {
        "ar": "العربية الفصحى",
        "fr": "Français",
        "en": "English",
    }

    TEMPLATES = {
        "ar": {
            "introduction": "يهدف هذا الموضوع إلى تقديم فكرة واضحة حول: {topic}.",
            "conclusion": "في الختام، يمكن التأكيد على أهمية {topic}.",
            "question": "ما الجوانب الأساسية المتعلقة بـ {topic}؟",
            "expansion": "تتضمن هذه الفكرة عدة جوانب تستحق التوضيح والتحليل.",
        },
        "fr": {
            "introduction": "Ce sujet vise à présenter une idée claire sur : {topic}.",
            "conclusion": "En conclusion, il est important de souligner {topic}.",
            "question": "Quels sont les aspects essentiels de {topic} ?",
            "expansion": "Cette idée comporte plusieurs aspects qui méritent une explication.",
        },
        "en": {
            "introduction": "This topic aims to present a clear overview of: {topic}.",
            "conclusion": "In conclusion, the importance of {topic} should be emphasized.",
            "question": "What are the main aspects of {topic}?",
            "expansion": "This idea contains several aspects that deserve further explanation.",
        },
    }

    # --------------------------------------------------
    # TEXT NORMALIZATION
    # --------------------------------------------------

    @staticmethod
    def normalize(text):

        if not isinstance(text, str):
            return ""

        text = unicodedata.normalize("NFC", text)
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    @staticmethod
    def tokenize(text):

        return re.findall(
            r"[\w\u0600-\u06FF]+",
            text,
            re.UNICODE
        )

    @staticmethod
    def split_sentences(text):

        text = GenerationEngine.normalize(text)

        if not text:
            return []

        sentences = re.split(
            r"(?<=[.!?؟])\s+",
            text
        )

        return [
            sentence.strip()
            for sentence in sentences
            if sentence.strip()
        ]

    @staticmethod
    def word_count(text):

        return len(GenerationEngine.tokenize(text))

    # --------------------------------------------------
    # VALIDATION
    # --------------------------------------------------

    @classmethod
    def validate_language(cls, language):

        return (
            isinstance(language, str)
            and language in cls.LANGUAGES
        )

    @staticmethod
    def _error(message):

        return {
            "success": False,
            "error": message,
        }

    # --------------------------------------------------
    # SUMMARIZATION
    # --------------------------------------------------

    def summarize(self, text, max_sentences=3, language="en"):

        if not isinstance(text, str):
            return self._error("invalid_input")

        if not self.validate_language(language):
            return self._error("unsupported_language")

        if (
            not isinstance(max_sentences, int)
            or isinstance(max_sentences, bool)
            or not 1 <= max_sentences <= 100
        ):
            return self._error("invalid_sentence_limit")

        normalized = self.normalize(text)

        if not normalized:
            return self._error("empty_input")

        sentences = self.split_sentences(normalized)

        summary = " ".join(
            sentences[:max_sentences]
        )

        return {
            "success": True,
            "language": language,
            "summary": summary,
            "sentence_count": len(sentences[:max_sentences]),
            "method": "extractive",
        }

    # --------------------------------------------------
    # TEXT EXPANSION
    # --------------------------------------------------

    def expand(self, text, language="en"):

        if not isinstance(text, str):
            return self._error("invalid_input")

        if not self.validate_language(language):
            return self._error("unsupported_language")

        normalized = self.normalize(text)

        if not normalized:
            return self._error("empty_input")

        addition = self.TEMPLATES[language]["expansion"]

        return {
            "success": True,
            "language": language,
            "text": normalized + " " + addition,
            "method": "rule_based_template",
        }

    # --------------------------------------------------
    # TEXT REWRITING
    # --------------------------------------------------

    def rewrite(self, text, language="en"):

        if not isinstance(text, str):
            return self._error("invalid_input")

        if not self.validate_language(language):
            return self._error("unsupported_language")

        normalized = self.normalize(text)

        if not normalized:
            return self._error("empty_input")

        return {
            "success": True,
            "language": language,
            "text": normalized,
            "method": "text_normalization",
        }

    # --------------------------------------------------
    # QUESTION GENERATION
    # --------------------------------------------------

    def generate_questions(self, text, count=3, language="en"):

        if not isinstance(text, str):
            return self._error("invalid_input")

        if not self.validate_language(language):
            return self._error("unsupported_language")

        if (
            not isinstance(count, int)
            or isinstance(count, bool)
            or not 1 <= count <= 20
        ):
            return self._error("invalid_question_count")

        normalized = self.normalize(text)

        if not normalized:
            return self._error("empty_input")

        questions = []

        for index in range(count):

            if language == "ar":
                question = (
                    f"ما الفكرة الأساسية في النص: {normalized}؟"
                    if index == 0
                    else f"ما الجانب رقم {index + 1} الذي يستحق التحليل؟"
                )

            elif language == "fr":
                question = (
                    f"Quelle est l'idée principale du texte : {normalized} ?"
                    if index == 0
                    else f"Quel aspect numéro {index + 1} mérite une analyse ?"
                )

            else:
                question = (
                    f"What is the main idea of the text: {normalized}?"
                    if index == 0
                    else f"What aspect number {index + 1} deserves analysis?"
                )

            questions.append(question)

        return {
            "success": True,
            "language": language,
            "questions": questions,
            "count": len(questions),
            "method": "rule_based",
        }

    # --------------------------------------------------
    # INTRODUCTION
    # --------------------------------------------------

    def generate_introduction(self, topic, language="en"):

        if not isinstance(topic, str):
            return self._error("invalid_input")

        if not self.validate_language(language):
            return self._error("unsupported_language")

        topic = self.normalize(topic)

        if not topic:
            return self._error("empty_input")

        return {
            "success": True,
            "language": language,
            "text": self.TEMPLATES[language]["introduction"].format(
                topic=topic
            ),
            "method": "rule_based_template",
        }

    # --------------------------------------------------
    # CONCLUSION
    # --------------------------------------------------

    def generate_conclusion(self, text, language="en"):

        if not isinstance(text, str):
            return self._error("invalid_input")

        if not self.validate_language(language):
            return self._error("unsupported_language")

        normalized = self.normalize(text)

        if not normalized:
            return self._error("empty_input")

        return {
            "success": True,
            "language": language,
            "text": self.TEMPLATES[language]["conclusion"].format(
                topic=normalized
            ),
            "method": "rule_based_template",
        }

    # --------------------------------------------------
    # TEXT FORMATTING
    # --------------------------------------------------

    def format_text(self, title, content, language="en"):

        if not isinstance(title, str) or not isinstance(content, str):
            return self._error("invalid_input")

        if not self.validate_language(language):
            return self._error("unsupported_language")

        title = self.normalize(title)
        content = self.normalize(content)

        if not title or not content:
            return self._error("empty_input")

        return {
            "success": True,
            "language": language,
            "text": f"{title}\n\n{content}",
        }

    # --------------------------------------------------
    # TEXT ANALYSIS
    # --------------------------------------------------

    def analyze(self, text, language="en"):

        if not isinstance(text, str):
            return self._error("invalid_input")

        if not self.validate_language(language):
            return self._error("unsupported_language")

        normalized = self.normalize(text)

        if not normalized:
            return self._error("empty_input")

        tokens = self.tokenize(normalized)
        sentences = self.split_sentences(normalized)

        return {
            "success": True,
            "language": language,
            "text": normalized,
            "word_count": len(tokens),
            "character_count": len(normalized),
            "sentence_count": len(sentences),
            "sentences": sentences,
            "method": "rule_based_analysis",
        }

    # --------------------------------------------------
    # SYSTEM INFORMATION
    # --------------------------------------------------

    def system_info(self):

        return {
            "engine": "AB-AI Text Generation Engine",
            "version": self.VERSION,
            "supported_languages": list(self.LANGUAGES),
            "methods": [
                "summarize",
                "expand",
                "rewrite",
                "generate_questions",
                "generate_introduction",
                "generate_conclusion",
                "format_text",
                "analyze",
            ],
            "method": "rule_based",
            "external_dependencies": False,
        }


# --------------------------------------------------
# BASIC TEST
# --------------------------------------------------

if __name__ == "__main__":

    engine = GenerationEngine()

    print("=" * 45)
    print("AB-AI GENERATION ENGINE")
    print("Version:", engine.VERSION)
    print("=" * 45)

    sample = "Artificial intelligence is changing technology. It supports many applications."

    print("\nSummary:")
    print(engine.summarize(sample))

    print("\nExpansion:")
    print(engine.expand(sample))

    print("\nQuestions:")
    print(engine.generate_questions(sample))

    print("\nIntroduction:")
    print(engine.generate_introduction("Artificial Intelligence"))

    print("\nConclusion:")
    print(engine.generate_conclusion("Artificial Intelligence"))

    print("\nAnalysis:")
    print(engine.analyze(sample))

    print("\nSystem information:")
    print(engine.system_info())
