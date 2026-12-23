
"""
AB-AI Integration Engine
Connects the language, reasoning, generation and memory modules.
"""

import importlib
import logging
from typing import Any, Dict, Optional


logger = logging.getLogger("AB-AI")


class IntegrationEngine:

    def __init__(self):
        self.modules = {}
        self.instances = {}
        self.available = {}
        self.initialized = False

    def load_module(self, name: str) -> bool:
        try:
            module = importlib.import_module(name)
            self.modules[name] = module
            self.available[name] = True
            logger.info("Loaded module: %s", name)
            return True

        except ImportError as error:
            self.available[name] = False
            logger.warning("Module unavailable: %s - %s", name, error)
            return False

    def initialize(self) -> Dict[str, bool]:
        module_names = [
            "language",
            "reasoning",
            "generation",
            "memory",
        ]

        for name in module_names:
            self.load_module(name)

        self.initialized = True
        return self.available.copy()

    def get_module(self, name: str) -> Optional[Any]:
        return self.modules.get(name)

    def call(self, module_name: str, method_name: str,
             *args, **kwargs) -> Any:

        module = self.get_module(module_name)

        if module is None:
            raise RuntimeError(
                f"Module not loaded: {module_name}"
            )

        method = getattr(module, method_name, None)

        if not callable(method):
            raise AttributeError(
                f"Method not found: {module_name}.{method_name}"
            )

        return method(*args, **kwargs)

    def get_status(self) -> Dict[str, Any]:
        return {
            "engine": "AB-AI Integration Engine",
            "initialized": self.initialized,
            "modules": self.available.copy(),
            "loaded_count": len(self.modules),
        }

    def shutdown(self):
        self.instances.clear()
        self.modules.clear()
        self.available.clear()
        self.initialized = False


integration = IntegrationEngine()


def initialize() -> Dict[str, bool]:
    return integration.initialize()


def get_status() -> Dict[str, Any]:
    return integration.get_status()
