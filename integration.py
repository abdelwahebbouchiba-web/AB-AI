
"""
AB-AI — Integration Engine
Version: 1.1.0
Author: Abdelwahab Bouchiba

Responsibilities:
- Load internal modules
- Manage module availability
- Register engine instances
- Provide module access
- Track initialization errors
- Support clean shutdown

No external dependencies.
"""

import importlib
import logging


logger = logging.getLogger("AB-AI.Integration")


class IntegrationEngine:

    VERSION = "1.1.0"

    MODULE_NAMES = (
        "language",
        "reasoning",
        "generation",
        "memory",
    )

    def __init__(self):

        self.modules = {}
        self.instances = {}
        self.available = {}
        self.errors = {}
        self.initialized = False

    # --------------------------------------------------
    # MODULE IMPORT
    # --------------------------------------------------

    def _import_module(self, name):

        if __package__:

            try:
                return importlib.import_module(
                    "." + name,
                    package=__package__
                )

            except ModuleNotFoundError as error:

                expected_name = (
                    __package__ + "." + name
                )

                if error.name != expected_name:
                    raise

        return importlib.import_module(name)

    # --------------------------------------------------
    # MODULE LOADING
    # --------------------------------------------------

    def load_module(self, name):

        if not isinstance(name, str):
            return None

        if name not in self.MODULE_NAMES:
            self.errors[name] = "unsupported_module"
            self.available[name] = False
            return None

        try:

            module = self._import_module(name)

            self.modules[name] = module
            self.available[name] = True
            self.errors.pop(name, None)

            return module

        except Exception as error:

            self.modules.pop(name, None)
            self.available[name] = False
            self.errors[name] = str(error)

            logger.exception(
                "Failed to load module: %s",
                name
            )

            return None

    # --------------------------------------------------
    # INITIALIZATION
    # --------------------------------------------------

    def initialize(self):

        self.modules.clear()
        self.instances.clear()
        self.available.clear()
        self.errors.clear()

        self.initialized = False

        for name in self.MODULE_NAMES:

            self.load_module(name)

        self.initialized = all(
            self.available.get(name, False)
            for name in self.MODULE_NAMES
        )

        return self.initialized

    # --------------------------------------------------
    # MODULE ACCESS
    # --------------------------------------------------

    def get_module(self, name):

        if not isinstance(name, str):
            return None

        return self.modules.get(name)

    # --------------------------------------------------
    # METHOD CALLING
    # --------------------------------------------------

    def call(self, module_name, method_name, *args, **kwargs):

        module = self.get_module(module_name)

        if module is None:
            return None

        method = getattr(module, method_name, None)

        if not callable(method):
            return None

        try:
            return method(*args, **kwargs)

        except Exception:

            logger.exception(
                "Module method failed: %s.%s",
                module_name,
                method_name
            )

            return None

    # --------------------------------------------------
    # INSTANCE REGISTRATION
    # --------------------------------------------------

    def register_instance(self, name, instance):

        if not isinstance(name, str) or not name.strip():
            return False

        if instance is None:
            return False

        self.instances[name] = instance

        return True

    def get_instance(self, name):

        if not isinstance(name, str):
            return None

        return self.instances.get(name)

    # --------------------------------------------------
    # STATUS
    # --------------------------------------------------

    def get_status(self):

        return {
            "engine": "AB-AI Integration Engine",
            "version": self.VERSION,
            "initialized": self.initialized,
            "loaded_modules": list(self.modules.keys()),
            "available_modules": dict(self.available),
            "registered_instances": list(self.instances.keys()),
            "loaded_count": len(self.modules),
            "total_modules": len(self.MODULE_NAMES),
            "errors": dict(self.errors),
        }

    # --------------------------------------------------
    # SHUTDOWN
    # --------------------------------------------------

    def shutdown(self):

        self.modules.clear()
        self.instances.clear()
        self.available.clear()
        self.errors.clear()

        self.initialized = False

        return True


# --------------------------------------------------
# GLOBAL INSTANCE
# --------------------------------------------------

integration = IntegrationEngine()


# --------------------------------------------------
# PUBLIC FUNCTIONS
# --------------------------------------------------

def initialize():
    return integration.initialize()


def get_status():
    return integration.get_status()


def shutdown():
    return integration.shutdown()


# --------------------------------------------------
# BASIC TEST
# --------------------------------------------------

if __name__ == "__main__":

    print("=" * 45)
    print("AB-AI INTEGRATION ENGINE")
    print("Version:", IntegrationEngine.VERSION)
    print("=" * 45)

    result = initialize()

    print("\nInitialization:", result)
    print("\nSystem status:")
    print(get_status())

    shutdown()

    print("\nShutdown: SUCCESS")
