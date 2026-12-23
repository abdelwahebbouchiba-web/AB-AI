
"""
AB-AI — Text Generation Engine
Version: 1.0.0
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

    VERSION = "1.0.0"

    LANGUAGES = ("ar", "fr", "en")

    LANGUAGE_NAMES = {
        "ar": "العربية الفصحى",
        "fr": "Français standard",
        "en": "Standard English"
    }

    def __init__(self):

        self.templates = {
            "ar": {
                "empty": "لا يوجد نص لإنشائه.",
                "summary": "الملخص",
                "introduction": "المقدمة",
                "conclusion": "الخلاصة",
                "steps": "الخطوات",
                "answer": "الإجابة"
            },
            "fr": {
                "empty": "Aucun texte à générer.",
                "summary": "Résumé",
                "introduction": "Introduction",
                "conclusion": "Conclusion",
                "steps": "Étapes",
                "answer": "Réponse"
            },
            "en": {
                "empty": "There is no text to generate.",
                "summary": "Summary",
                "introduction": "Introduction",
                "conclusion": "Conclusion",
                "steps": "Steps",
                "answer": "Answer"
            }
        }

    # --------------------------------
    # NORMALIZATION
    # --------------------------------

    @staticmethod
    def normalize(text):

        if not isinstance(text, str):
            return ""

        text = unicodedata.normalize("NFC", text)

        return re.sub(
            r"\s+",
            " ",
            text
        ).strip()

    # --------------------------------
    # LANGUAGE VALIDATION
    # --------------------------------

    def validate_language(self, language):

        return language in self.LANGUAGES

    # --------------------------------
    # TOKENIZATION
    # --------------------------------

    def tokenize(self, text):

        text = self.normalize(text)

        return re.findall(
            r"[\w\u0600-\u06FF]+",
            text,
            re.UNICODE
        )

    # --------------------------------
    # SENTENCE SPLITTING
    # --------------------------------

    def split_sentences(self, text):

        text = self.normalize(text)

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

    # --------------------------------
    # WORD COUNT
    # --------------------------------

    def word_count(self, text):

        return len(self.tokenize(text))

    # --------------------------------
    # EXTRACTIVE SUMMARY
    # --------------------------------

    def summarize(
        self,
        text,
        max_sentences=3,
        language="en"
    ):

        if not self.validate_language(language):
            return {
                "success": False,
                "error": "unsupported_language"
            }

        if not isinstance(max_sentences, int):
            return {
                "success": False,
                "error": "invalid_sentence_limit"
            }

        if max_sentences < 1:
            return {
                "success": False,
                "error": "invalid_sentence_limit"
            }

        text = self.normalize(text)

        if not text:
            return {
                "success": False,
                "error": "empty_input"
            }

        sentences = self.split_sentences(text)

        summary = " ".join(
            sentences[:max_sentences]
        )

        return {
            "success": True,
            "language": language,
            "summary": summary,
            "sentence_count": min(
                len(sentences),
                max_sentences
            ),
            "method": "extractive"
        }

    # --------------------------------
    # TEXT EXPANSION
    # --------------------------------

    def expand(self, text, language="en"):

        if not self.validate_language(language):
            return {
                "success": False,
                "error": "unsupported_language"
            }

        text = self.normalize(text)

        if not text:
            return {
                "success": False,
                "error": "empty_input"
            }

        templates = {

            "ar": (
                "الموضوع الأساسي:\n{text}\n\n"
                "يمكن تحليل هذا الموضوع من خلال تحديد "
                "أفكاره الرئيسية ودراسة العلاقات بينها. "
                "بعد ذلك يمكن تقييم المعلومات واستخلاص النتائج."
            ),

            "fr": (
                "Sujet principal :\n{text}\n\n"
                "Ce sujet peut être analysé en identifiant "
                "ses idées principales et leurs relations. "
                "Les informations peuvent ensuite être évaluées "
                "afin de dégager des conclusions."
            ),

            "en": (
                "Main subject:\n{text}\n\n"
                "This subject can be analyzed by identifying "
                "its main ideas and examining their relationships. "
                "The information can then be evaluated "
                "to develop conclusions."
            )
        }

        return {
            "success": True,
            "language": language,
            "text": templates[language].format(
                text=text
            ),
            "method": "structured_template"
        }

    # --------------------------------
    # TEXT REWRITING
    # --------------------------------

    def rewrite(self, text, language="en"):

        if not self.validate_language(language):
            return {
                "success": False,
                "error": "unsupported_language"
            }

        text = self.normalize(text)

        if not text:
            return {
                "success": False,
                "error": "empty_input"
            }

        return {
            "success": True,
            "language": language,
            "text": text,
            "method": "normalization"
        }

    # --------------------------------
    # QUESTION GENERATION
    # --------------------------------

    def generate_questions(
        self,
        text,
        count=3,
        language="en"
    ):

        if not self.validate_language(language):
            return {
                "success": False,
                "error": "unsupported_language"
            }

        if not isinstance(count, int) or isinstance(count, bool):
            return {
                "success": False,
                "error": "invalid_question_count"
            }

        if count < 1 or count > 20:
            return {
                "success": False,
                "error": "invalid_question_count"
            }

        text = self.normalize(text)

        if not text:
            return {
                "success": False,
                "error": "empty_input"
            }

        question_templates = {

            "ar": [
                "ما الفكرة الرئيسية في هذا الموضوع؟",
                "ما أهم العناصر المذكورة؟",
                "ما النتائج التي يمكن استخلاصها؟",
                "كيف ترتبط الأفكار ببعضها؟",
                "ما المعلومات التي تحتاج إلى توضيح؟"
            ],

            "fr": [
                "Quelle est l'idée principale du sujet ?",
                "Quels sont les éléments essentiels ?",
                "Quelles conclusions peut-on tirer ?",
                "Comment les idées sont-elles liées ?",
                "Quelles informations nécessitent des précisions ?"
            ],

            "en": [
                "What is the main idea of this subject?",
                "What are the most important elements?",
                "What conclusions can be drawn?",
                "How are the ideas connected?",
                "What information needs clarification?"
            ]
        }

        questions = question_templates[language]

        selected = [
            questions[index % len(questions)]
            for index in range(count)
        ]

        return {
            "success": True,
            "language": language,
            "questions": selected,
            "source_word_count": self.word_count(text),
            "method": "template_based"
        }

    # --------------------------------
    # INTRODUCTION GENERATION
    # --------------------------------

    def generate_introduction(
        self,
        topic,
        language="en"
    ):

        if not self.validate_language(language):
            return {
                "success": False,
                "error": "unsupported_language"
            }

        topic = self.normalize(topic)

        if not topic:
            return {
                "success": False,
                "error": "empty_topic"
            }

        templates = {

            "ar": (
                "يُعد موضوع {topic} من الموضوعات "
                "التي تستحق الدراسة والتحليل. "
                "وسنتناول في هذا السياق أهم عناصره "
                "وأبرز جوانبه."
            ),

            "fr": (
                "Le sujet de {topic} mérite une étude "
                "et une analyse approfondies. "
                "Nous examinerons ses principaux éléments "
                "et ses aspects essentiels."
            ),

            "en": (
                "The topic of {topic} deserves careful "
                "study and analysis. "
                "This introduction presents its main elements "
                "and important aspects."
            )
        }

        return {
            "success": True,
            "language": language,
            "text": templates[language].format(
                topic=topic
            ),
            "method": "template_based"
        }

    # --------------------------------
    # CONCLUSION GENERATION
    # --------------------------------

    def generate_conclusion(
        self,
        text,
        language="en"
    ):

        if not self.validate_language(language):
            return {
                "success": False,
                "error": "unsupported_language"
            }

        text = self.normalize(text)

        if not text:
            return {
                "success": False,
                "error": "empty_input"
            }

        templates = {

            "ar": (
                "خلاصة القول، يوضح هذا الموضوع أهمية "
                "دراسة عناصره وفهم العلاقات بينها. "
                "وينبغي اعتماد المعلومات المتاحة "
                "قبل الوصول إلى استنتاج نهائي."
            ),

            "fr": (
                "En conclusion, ce sujet montre l'importance "
                "d'étudier ses éléments et leurs relations. "
                "Les informations disponibles doivent être "
                "prises en compte avant toute conclusion finale."
            ),

            "en": (
                "In conclusion, this subject highlights "
                "the importance of examining its elements "
                "and their relationships. Available information "
                "should be considered before reaching a final conclusion."
            )
        }

        return {
            "success": True,
            "language": language,
            "text": templates[language],
            "source_word_count": self.word_count(text),
            "method": "template_based"
        }

    # --------------------------------
    # FORMATTING
    # --------------------------------

    def format_text(
        self,
        title,
        content,
        language="en"
    ):

        if not self.validate_language(language):
            return {
                "success": False,
                "error": "unsupported_language"
            }

        title = self.normalize(title)
        content = self.normalize(content)

        if not title or not content:
            return {
                "success": False,
                "error": "missing_content"
            }

        return {
            "success": True,
            "language": language,
            "text": f"{title}\n\n{content}",
            "word_count": self.word_count(content)
        }

    # --------------------------------
    # COMPLETE GENERATION ANALYSIS
    # --------------------------------

    def analyze(self, text, language="en"):

        if not self.validate_language(language):
            return {
                "success": False,
                "error": "unsupported_language"
            }

        text = self.normalize(text)

        if not text:
            return {
                "success": False,
                "error": "empty_input"
            }

        sentences = self.split_sentences(text)

        return {
            "success": True,
            "language": language,
            "language_name": self.LANGUAGE_NAMES[language],
            "word_count": self.word_count(text),
            "character_count": len(text),
            "sentence_count": len(sentences),
            "sentences": sentences,
            "empty": False
        }

    # --------------------------------
    # SYSTEM INFORMATION
    # --------------------------------

    def system_info(self):

        return {
            "engine": "AB-AI Text Generation Engine",
            "version": self.VERSION,
            "supported_languages": list(self.LANGUAGES),
            "summarization": True,
            "text_expansion": True,
            "text_rewriting": True,
            "question_generation": True,
            "introduction_generation": True,
            "conclusion_generation": True,
            "external_dependencies": False,
            "method": "rule_based_templates"
        }


# --------------------------------
# TESTING
# --------------------------------

if __name__ == "__main__":

    engine = GenerationEngine()

    print("=" * 45)
    print("AB-AI GENERATION ENGINE")
    print("Version:", engine.VERSION)
    print("=" * 45)

    sample = (
        "Artificial intelligence is an important field. "
        "It is used in science and technology. "
        "It helps analyze information."
    )

    print("\nText analysis:")
    print(engine.analyze(sample, "en"))

    print("\nSummary:")
    print(engine.summarize(sample, 2, "en"))

    print("\nQuestions:")
    print(engine.generate_questions(sample, 3, "en"))

    print("\nIntroduction:")
    print(engine.generate_introduction(
        "Artificial Intelligence",
        "en"
    ))

    print("\nConclusion:")
    print(engine.generate_conclusion(sample, "en"))

    print("\nSystem information:")
    print(engine.system_info())
