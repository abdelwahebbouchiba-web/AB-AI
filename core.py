
"""
AB-AI — Central Core Engine
Version: 1.0.0
Author: Abdelwahab Bouchiba

Central engine connecting:
- LanguageEngine
- ReasoningEngine
- GenerationEngine
- MemoryEngine
- IntegrationEngine

Supported languages:
- Modern Standard Arabic
- Standard French
- Standard English

Rule-based modular AI system.
No external dependencies.
"""

import logging
import uuid
from datetime import datetime, timezone


logger = logging.getLogger("AB-AI.Core")


def _import_integration():
    """Import integration in package or standalone mode."""
    try:
        if __package__:
            from . import integration as module
        else:
            import integration as module
        return module
    except ImportError:
        logger.exception("Could not import integration module")
        raise


class ABAI:

    VERSION = "1.0.0"
    LANGUAGES = ("ar", "fr", "en")

    def __init__(self):

        self.integration_module = _import_integration()
        self.integration = self.integration_module.integration

        self.language = None
        self.reasoning = None
        self.generation = None
        self.memory = None

        self.history = []
        self.conversation_id = None
        self.initialized = False
        self.errors = {}

        self.initialize()

    # --------------------------------------------------
    # INITIALIZATION
    # --------------------------------------------------

    def initialize(self):

        self.errors.clear()

        try:
            self.integration.initialize()
        except Exception as error:
            self.errors["integration"] = str(error)
            logger.exception("Integration initialization failed")

        modules = {
            "language": "LanguageEngine",
            "reasoning": "ReasoningEngine",
            "generation": "GenerationEngine",
            "memory": "MemoryEngine",
        }

        engines = {}

        for module_name, class_name in modules.items():

            module = self.integration.get_module(module_name)

            if module is None:
                self.errors[module_name] = "module_not_available"
                continue

            engine_class = getattr(module, class_name, None)

            if not callable(engine_class):
                self.errors[module_name] = "engine_class_not_found"
                continue

            try:
                engines[module_name] = engine_class()

                self.integration.register_instance(
                    module_name,
                    engines[module_name]
                )

            except Exception as error:
                self.errors[module_name] = str(error)
                logger.exception(
                    "Could not initialize %s engine",
                    module_name
                )

        self.language = engines.get("language")
        self.reasoning = engines.get("reasoning")
        self.generation = engines.get("generation")
        self.memory = engines.get("memory")

        self.initialized = all((
            self.language is not None,
            self.reasoning is not None,
            self.generation is not None,
            self.memory is not None,
        ))

        return self.initialized

    # --------------------------------------------------
    # INPUT VALIDATION
    # --------------------------------------------------

    @staticmethod
    def _validate_text(text):

        return isinstance(text, str) and bool(text.strip())

    # --------------------------------------------------
    # LANGUAGE UNDERSTANDING
    # --------------------------------------------------

    def understand(self, text):

        if not self._validate_text(text):
            return {
                "success": False,
                "error": "invalid_input",
            }

        if self.language is None:
            return {
                "success": False,
                "error": "language_engine_unavailable",
            }

        try:
            result = self.language.analyze_text(text)

            return {
                "success": True,
                "input": text,
                "language_analysis": result,
            }

        except Exception as error:
            logger.exception("Language analysis failed")

            return {
                "success": False,
                "error": str(error),
            }

    # --------------------------------------------------
    # REASONING
    # --------------------------------------------------

    def think(self, text):

        if not self._validate_text(text):
            return {
                "success": False,
                "error": "invalid_input",
            }

        if self.reasoning is None:
            return {
                "success": False,
                "error": "reasoning_engine_unavailable",
            }

        try:
            return self.reasoning.reason(text)

        except Exception as error:
            logger.exception("Reasoning failed")

            return {
                "success": False,
                "error": str(error),
            }

    # --------------------------------------------------
    # TEXT GENERATION
    # --------------------------------------------------

    def generate(self, text, language="en", operation="rewrite"):

        if not self._validate_text(text):
            return {
                "success": False,
                "error": "invalid_input",
            }

        if language not in self.LANGUAGES:
            return {
                "success": False,
                "error": "unsupported_language",
            }

        if self.generation is None:
            return {
                "success": False,
                "error": "generation_engine_unavailable",
            }

        methods = {
            "rewrite": self.generation.rewrite,
            "expand": self.generation.expand,
            "summarize": self.generation.summarize,
            "questions": self.generation.generate_questions,
            "conclusion": self.generation.generate_conclusion,
        }

        method = methods.get(operation)

        if method is None:
            return {
                "success": False,
                "error": "unsupported_operation",
            }

        try:
            return method(text, language=language)

        except Exception as error:
            logger.exception("Text generation failed")

            return {
                "success": False,
                "error": str(error),
            }

    # --------------------------------------------------
    # MEMORY
    # --------------------------------------------------

    def _ensure_conversation(self):

        if self.memory is None:
            return None

        if self.conversation_id is not None:
            return self.conversation_id

        try:
            result = self.memory.create_conversation(
                title="AB-AI Conversation"
            )

            if isinstance(result, str):
                self.conversation_id = result

            elif isinstance(result, dict):
                self.conversation_id = (
                    result.get("id")
                    or result.get("conversation_id")
                )

            return self.conversation_id

        except Exception:
            logger.exception("Could not create conversation")
            return None

    def remember(self, role, content):

        if self.memory is None:
            return False

        if not isinstance(role, str) or not isinstance(content, str):
            return False

        conversation_id = self._ensure_conversation()

        if conversation_id is None:
            return False

        try:
            return bool(
                self.memory.add_message(
                    conversation_id,
                    role,
                    content
                )
            )

        except Exception:
            logger.exception("Could not save message")
            return False

    def get_memory(self):

        if self.memory is None:
            return []

        conversation_id = self._ensure_conversation()

        if conversation_id is None:
            return []

        try:
            return self.memory.get_history(conversation_id)

        except Exception:
            logger.exception("Could not read conversation history")
            return []

    # --------------------------------------------------
    # COMPLETE RESPONSE PIPELINE
    # --------------------------------------------------

    def respond(self, text, language="en"):

        if not self._validate_text(text):
            return {
                "success": False,
                "error": "invalid_input",
            }

        if language not in self.LANGUAGES:
            return {
                "success": False,
                "error": "unsupported_language",
            }

        timestamp = datetime.now(timezone.utc).isoformat()

        understanding = self.understand(text)
        reasoning = self.think(text)

        result = {
            "success": True,
            "engine": "AB-AI",
            "version": self.VERSION,
            "timestamp": timestamp,
            "input": text,
            "language": language,
            "understanding": understanding,
            "reasoning": reasoning,
            "status": (
                "complete"
                if understanding.get("success")
                and reasoning.get("status") == "analyzed"
                else "partial"
            ),
            "method": "rule_based",
        }

        self.history.append({
            "timestamp": timestamp,
            "input": text,
            "language": language,
            "result": result,
        })

        self.remember("user", text)
        self.remember("assistant", str(result))

        return result

    # --------------------------------------------------
    # GENERAL PROCESSING
    # --------------------------------------------------

    def process(self, text, language="en"):

        return self.respond(text, language)

    # --------------------------------------------------
    # SYSTEM STATUS
    # --------------------------------------------------

    def get_status(self):

        integration_status = self.integration.get_status()

        return {
            "engine": "AB-AI Central Core",
            "version": self.VERSION,
            "initialized": self.initialized,
            "supported_languages": list(self.LANGUAGES),
            "engines": {
                "language": self.language is not None,
                "reasoning": self.reasoning is not None,
                "generation": self.generation is not None,
                "memory": self.memory is not None,
            },
            "integration": integration_status,
            "history_count": len(self.history),
            "errors": dict(self.errors),
        }

    # --------------------------------------------------
    # SYSTEM INFORMATION
    # --------------------------------------------------

    def system_info(self):

        return {
            "name": "AB-AI",
            "version": self.VERSION,
            "architecture": "modular",
            "supported_languages": list(self.LANGUAGES),
            "components": [
                "core",
                "integration",
                "language",
                "reasoning",
                "generation",
                "memory",
            ],
            "method": "rule_based",
            "external_dependencies": False,
        }

    # --------------------------------------------------
    # SHUTDOWN
    # --------------------------------------------------

    def shutdown(self):

        try:
            if self.integration is not None:
                self.integration.shutdown()

            self.initialized = False
            return True

        except Exception:
            logger.exception("Shutdown failed")
            return False


# --------------------------------------------------
# PUBLIC INSTANCE
# --------------------------------------------------

ai = ABAI()


# --------------------------------------------------
# PUBLIC FUNCTIONS
# --------------------------------------------------

def initialize():
    return ai.initialize()


def understand(text):
    return ai.understand(text)


def think(text):
    return ai.think(text)


def generate(text, language="en", operation="rewrite"):
    return ai.generate(text, language, operation)


def respond(text, language="en"):
    return ai.respond(text, language)


def process(text, language="en"):
    return ai.process(text, language)


def get_status():
    return ai.get_status()


def system_info():
    return ai.system_info()


def shutdown():
    return ai.shutdown()


# --------------------------------------------------
# BASIC TEST
# --------------------------------------------------

if __name__ == "__main__":

    print("=" * 45)
    print("AB-AI CENTRAL CORE")
    print("Version:", ABAI.VERSION)
    print("=" * 45)

    print("\nSystem status:")
    print(ai.get_status())

    print("\nUnderstanding test:")
    print(ai.understand(
        "Artificial intelligence is changing technology."
    ))

    print("\nReasoning test:")
    print(ai.think(
        "Explain how mathematical reasoning works."
    ))

    print("\nGeneration test:")
    print(ai.generate(
        "Artificial intelligence is changing technology.",
        language="en",
        operation="summarize",
    ))

    print("\nComplete response:")
    print(ai.respond(
        "Explain how artificial intelligence works.",
        language="en",
    ))

    print("\nSystem information:")
    print(ai.system_info())
