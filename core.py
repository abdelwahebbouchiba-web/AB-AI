
"""
AB-AI - Central Core Engine
Author: Abdelwahab Bouchiba
Version: 0.2
"""

from datetime import datetime
import logging
from typing import Any, Dict, List

try:
    from integration import integration
except ImportError:
    integration = None


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AB-AI")


class ABAI:

    def __init__(self):
        self.name = "AB-AI"
        self.version = "0.2"
        self.history: List[Dict[str, Any]] = []
        self.modules = {}
        self.initialized = False

        self.initialize()

    def initialize(self):
        """Initialize and connect all available modules."""

        if integration is not None:
            try:
                integration.initialize()
                self.modules = integration.modules
                self.initialized = True
                logger.info("AB-AI modules initialized")
            except Exception as error:
                logger.error("Initialization error: %s", error)

        return self.initialized

    def _call_module(self, module_name, methods, text):
        """Call the first available compatible module method."""

        module = self.modules.get(module_name)

        if module is None:
            return None

        for method_name in methods:
            method = getattr(module, method_name, None)

            if callable(method):
                try:
                    return method(text)
                except Exception as error:
                    logger.warning(
                        "%s.%s failed: %s",
                        module_name,
                        method_name,
                        error
                    )

        return None

    def understand(self, text):
        if not isinstance(text, str):
            return ""

        text = text.strip()

        if not text:
            return ""

        result = self._call_module(
            "language",
            ["understand", "process", "analyze", "detect_language"],
            text
        )

        return result if result is not None else text

    def think(self, text):
        result = self._call_module(
            "reasoning",
            ["think", "reason", "analyze", "solve"],
            text
        )

        if result is not None:
            return result

        question = str(text).lower()

        if any(word in question for word in
               ["مرحبا", "سلام", "hello", "bonjour"]):
            return "Hello! I am AB-AI. How can I help you?"

        if "اسمك" in question or "your name" in question:
            return "I am AB-AI, an independent AI system."

        if "الوقت" in question or "time" in question:
            return datetime.now().strftime("%H:%M:%S")

        return text

    def generate(self, text):
        result = self._call_module(
            "generation",
            ["generate", "generate_text", "create", "respond"],
            text
        )

        return result if result is not None else text

    def respond(self, text):
        if not isinstance(text, str) or not text.strip():
            return "Please enter a valid message."

        understood = self.understand(text)
        reasoning = self.think(understood)
        answer = self.generate(str(reasoning))

        self.history.append({
            "question": text,
            "understanding": understood,
            "reasoning": reasoning,
            "answer": answer,
            "timestamp": datetime.now().isoformat()
        })

        return answer

    def get_history(self):
        return self.history.copy()

    def get_status(self):
        return {
            "name": self.name,
            "version": self.version,
            "initialized": self.initialized,
            "modules": list(self.modules.keys()),
            "history_count": len(self.history)
        }


if __name__ == "__main__":

    ai = ABAI()

    print("AB-AI Central Engine v0.2")
    print("Type 'exit' to stop.")

    while True:
        try:
            user_input = input("\nYou: ")

            if user_input.lower().strip() == "exit":
                break

            print("\nAB-AI:", ai.respond(user_input))

        except KeyboardInterrupt:
            break

        except Exception as error:
            logger.error("Runtime error: %s", error)
            print("An error occurred. Please try again.")
