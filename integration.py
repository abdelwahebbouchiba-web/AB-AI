
"""
AB-AI Integration Engine
Author: Abdelwahab Bouchiba
Version: 1.0.0

Central module loader and integration manager.
Supports package and standalone imports.
"""

import importlib
import logging
from typing import Any, Dict, Optional


logger = logging.getLogger("AB-AI.Integration")


class IntegrationEngine:

    VERSION = "1.0.0"

    MODULE_NAMES = (
        "language",
        "reasoning",
        "generation",
        "memory",
    )

    def __init__(self):
        self.modules: Dict[str, Any] = {}
        self.instances: Dict[str, Any] = {}
        self.available: Dict[str, bool] = {}
        self.errors: Dict[str, str] = {}
        self.initialized = False

    def _import_module(self, name: str):
        if __package__:
            try:
                return importlib.import_module(
                    f".{name}",
                    package=__package__
                )
            except ModuleNotFoundError as error:
                # Fall back only when the requested module itself
                # or its package path cannot be found.
                if error.name not in (
                    f"{__package__}.{name}",
                    __package__,
                ):
                    raise

        return importlib.import_module(name)

    def load_module(self, name: str) -> bool:
        if name not in self.MODULE_NAMES:
            self.errors[name] = "Unknown module"
            return False

        try:
            module = self._import_module(name)

            self.modules[name] = module
            self.available[name] = True
            self.errors.pop(name, None)

            logger.info("Loaded module: %s", name)
            return True

        except Exception as error:
            self.modules.pop(name, None)
            self.available[name] = False
            self.errors[name] = str(error)

            logger.exception("Failed to load module: %s", name)
            return False

    def initialize(self) -> Dict[str, bool]:
        self.modules.clear()
        self.available.clear()
        self.errors.clear()

        for name in self.MODULE_NAMES:
            self.load_module(name)

        self.initialized = all(
            self.available.get(name, False)
            for name in self.MODULE_NAMES
        )

        logger.info(
            "Integration initialized: %s",
            self.initialized
        )

        return self.available.copy()

    def get_module(self, name: str) -> Optional[Any]:
        return self.modules.get(name)

    def call(
        self,
        module_name: str,
        method_name: str,
        *args,
        **kwargs
    ) -> Any:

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

    def register_instance(self, name: str, instance: Any) -> bool:
        if not isinstance(name, str) or not name.strip():
            return False

        if instance is None:
            return False

        self.instances[name] = instance
        return True

    def get_instance(self, name: str) -> Optional[Any]:
        return self.instances.get(name)

    def get_status(self) -> Dict[str, Any]:
        return {
            "engine": "AB-AI Integration Engine",
            "version": self.VERSION,
            "initialized": self.initialized,
            "modules": self.available.copy(),
            "loaded_count": len(self.modules),
            "total_modules": len(self.MODULE_NAMES),
            "registered_instances": len(self.instances),
            "errors": self.errors.copy(),
        }

    def shutdown(self):
        self.instances.clear()
        self.modules.clear()
        self.available.clear()
        self.errors.clear()
        self.initialized = False

        logger.info("Integration engine shut down")


integration = IntegrationEngine()


def initialize() -> Dict[str, bool]:
    return integration.initialize()


def get_status() -> Dict[str, Any]:
    return integration.get_status()


def shutdown():
    integration.shutdown()
