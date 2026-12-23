
"""
AB-AI — Reasoning Engine
Version: 1.0.0
Author: Abdelwahab Bouchiba

Core capabilities:
- Problem analysis
- Step-by-step reasoning
- Basic mathematical calculations
- Logical condition evaluation
- Contradiction detection
- Structured reasoning reports

No external dependencies.
"""

import ast
import operator
import re
import unicodedata


class ReasoningEngine:

    VERSION = "1.0.0"

    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
    }

    COMPARISONS = {
        ast.Eq: operator.eq,
        ast.NotEq: operator.ne,
        ast.Lt: operator.lt,
        ast.LtE: operator.le,
        ast.Gt: operator.gt,
        ast.GtE: operator.ge,
    }

    KEYWORDS = {
        "ar": {
            "question": ["لماذا", "كيف", "ماذا", "ما هو", "هل"],
            "comparison": ["قارن", "الفرق", "أفضل", "مقارنة"],
            "calculation": ["احسب", "يساوي", "مجموع", "ناقص"],
            "explanation": ["اشرح", "فسر", "وضح", "معنى"],
        },
        "fr": {
            "question": ["pourquoi", "comment", "quoi", "est-ce"],
            "comparison": ["comparer", "différence", "meilleur"],
            "calculation": ["calculer", "somme", "moins", "égal"],
            "explanation": ["expliquer", "décrire", "signifier"],
        },
        "en": {
            "question": ["why", "how", "what", "is it"],
            "comparison": ["compare", "difference", "better"],
            "calculation": ["calculate", "sum", "minus", "equals"],
            "explanation": ["explain", "describe", "meaning"],
        }
    }

    NEGATIONS = {
        "ar": ["ليس", "لا", "لم", "لن", "غير"],
        "fr": ["ne", "pas", "jamais", "aucun"],
        "en": ["not", "no", "never", "cannot"],
    }

    # --------------------------------
    # TEXT NORMALIZATION
    # --------------------------------

    @staticmethod
    def normalize(text):

        if not isinstance(text, str):
            return ""

        text = unicodedata.normalize("NFC", text)
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    @staticmethod
    def clean(text):

        text = unicodedata.normalize("NFKC", text)

        return text.lower().strip()

    # --------------------------------
    # LANGUAGE KEYWORD DETECTION
    # --------------------------------

    def detect_language_group(self, text):

        text = self.clean(text)

        scores = {}

        for language, categories in self.KEYWORDS.items():

            score = 0

            for words in categories.values():

                for word in words:

                    if word in text:
                        score += 1

            scores[language] = score

        best = max(scores, key=scores.get)

        if scores[best] == 0:
            return None

        if list(scores.values()).count(scores[best]) > 1:
            return None

        return best

    # --------------------------------
    # TOKENIZATION
    # --------------------------------

    @staticmethod
    def tokenize(text):

        return re.findall(
            r"[\w\u0600-\u06FF]+",
            text.lower(),
            re.UNICODE
        )

    # --------------------------------
    # TASK CLASSIFICATION
    # --------------------------------

    def classify_task(self, text):

        normalized = self.clean(text)

        language = self.detect_language_group(normalized)

        if language is None:
            return "general"

        categories = self.KEYWORDS[language]

        scores = {}

        for category, words in categories.items():

            scores[category] = sum(
                1 for word in words
                if word in normalized
            )

        best = max(scores, key=scores.get)

        if scores[best] == 0:
            return "general"

        return best

    # --------------------------------
    # SAFE MATHEMATICAL EVALUATION
    # --------------------------------

    def _evaluate_node(self, node):

        if isinstance(node, ast.Expression):
            return self._evaluate_node(node.body)

        if isinstance(node, ast.Constant):

            if isinstance(node.value, bool):
                raise ValueError("Boolean values are not allowed")

            if isinstance(node.value, (int, float)):
                return node.value

            raise ValueError("Invalid constant")

        if isinstance(node, ast.BinOp):

            operation = self.OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported operator")

            left = self._evaluate_node(node.left)
            right = self._evaluate_node(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Exponent too large")

            result = operation(left, right)

            if abs(result) > 10**100:
                raise ValueError("Result too large")

            return result

        if isinstance(node, ast.UnaryOp):

            value = self._evaluate_node(node.operand)

            if isinstance(node.op, ast.UAdd):
                return value

            if isinstance(node.op, ast.USub):
                return -value

            raise ValueError("Unsupported unary operator")

        raise ValueError("Invalid mathematical expression")

    def calculate(self, expression):

        if not isinstance(expression, str):
            return {
                "success": False,
                "result": None,
                "error": "invalid_input"
            }

        expression = expression.strip()

        if len(expression) > 200:
            return {
                "success": False,
                "result": None,
                "error": "expression_too_long"
            }

        try:

            tree = ast.parse(
                expression,
                mode="eval"
            )

            result = self._evaluate_node(tree)

            return {
                "success": True,
                "result": result,
                "error": None
            }

        except ZeroDivisionError:

            return {
                "success": False,
                "result": None,
                "error": "division_by_zero"
            }

        except Exception as error:

            return {
                "success": False,
                "result": None,
                "error": str(error)
            }

    # --------------------------------
    # BASIC LOGICAL COMPARISON
    # --------------------------------

    def compare_values(self, first, second, relation):

        relations = {
            "equal": lambda a, b: a == b,
            "not_equal": lambda a, b: a != b,
            "greater": lambda a, b: a > b,
            "less": lambda a, b: a < b,
            "greater_equal": lambda a, b: a >= b,
            "less_equal": lambda a, b: a <= b,
        }

        function = relations.get(relation)

        if function is None:
            return {
                "success": False,
                "result": None,
                "error": "unknown_relation"
            }

        try:

            return {
                "success": True,
                "result": function(first, second),
                "error": None
            }

        except TypeError:

            return {
                "success": False,
                "result": None,
                "error": "incompatible_values"
            }

    # --------------------------------
    # CONDITIONAL REASONING
    # --------------------------------

    def evaluate_condition(self, value, expected, relation):

        result = self.compare_values(
            value,
            expected,
            relation
        )

        if not result["success"]:
            return result

        return {
            "success": True,
            "condition": result["result"],
            "conclusion": (
                "condition_satisfied"
                if result["result"]
                else "condition_not_satisfied"
            ),
            "error": None
        }

    # --------------------------------
    # SIMPLE CONTRADICTION DETECTION
    # --------------------------------

    def has_negation(self, text):

        words = self.tokenize(text)

        for language, markers in self.NEGATIONS.items():

            if any(marker in words for marker in markers):
                return True

        return False

    def detect_contradiction(self, first, second):

        first = self.normalize(first)
        second = self.normalize(second)

        first_tokens = set(self.tokenize(first))
        second_tokens = set(self.tokenize(second))

        if not first_tokens or not second_tokens:
            return {
                "contradiction": False,
                "confidence": 0.0,
                "reason": "empty_statement"
            }

        overlap = first_tokens & second_tokens

        union = first_tokens | second_tokens

        similarity = len(overlap) / len(union)

        opposite_negation = (
            self.has_negation(first)
            != self.has_negation(second)
        )

        detected = (
            similarity >= 0.6
            and opposite_negation
        )

        return {
            "contradiction": detected,
            "confidence": round(similarity, 3),
            "reason": (
                "similar_statements_with_opposite_negation"
                if detected
                else "no_clear_contradiction_detected"
            )
        }

    # --------------------------------
    # PROBLEM DECOMPOSITION
    # --------------------------------

    def decompose_problem(self, problem):

        problem = self.normalize(problem)

        if not problem:
            return []

        sentences = re.split(
            r"(?<=[.!?؟])\s+",
            problem
        )

        steps = []

        for sentence in sentences:

            sentence = sentence.strip()

            if sentence:
                steps.append({
                    "step": len(steps) + 1,
                    "description": sentence
                })

        return steps

    # --------------------------------
    # REASONING ANALYSIS
    # --------------------------------

    def analyze(self, text):

        text = self.normalize(text)

        if not text:
            return {
                "success": False,
                "error": "empty_input"
            }

        task = self.classify_task(text)

        steps = self.decompose_problem(text)

        return {
            "success": True,
            "input": text,
            "task": task,
            "language_group": self.detect_language_group(text),
            "tokens": self.tokenize(text),
            "word_count": len(self.tokenize(text)),
            "steps": steps,
            "step_count": len(steps)
        }

    # --------------------------------
    # REASONING REPORT
    # --------------------------------

    def reason(self, text):

        analysis = self.analyze(text)

        if not analysis["success"]:
            return analysis

        return {
            "engine": "AB-AI Reasoning Engine",
            "version": self.VERSION,
            "input": analysis["input"],
            "task": analysis["task"],
            "language_group": analysis["language_group"],
            "analysis_steps": analysis["steps"],
            "status": "analyzed",
            "reasoning_method": "rule_based",
            "limitations": (
                "This engine uses explicit rules and "
                "basic analysis. It is not a trained "
                "large language model."
            )
        }

    # --------------------------------
    # SYSTEM INFORMATION
    # --------------------------------

    def system_info(self):

        return {
            "engine": "AB-AI Reasoning Engine",
            "version": self.VERSION,
            "mathematics": True,
            "logical_comparison": True,
            "condition_evaluation": True,
            "contradiction_detection": True,
            "problem_decomposition": True,
            "external_dependencies": False,
            "method": "rule_based"
        }


# --------------------------------
# TESTING
# --------------------------------

if __name__ == "__main__":

    engine = ReasoningEngine()

    print("=" * 45)
    print("AB-AI REASONING ENGINE")
    print("Version:", engine.VERSION)
    print("=" * 45)

    print("\nMathematical test:")
    print(engine.calculate("25 * (4 + 2)"))

    print("\nComparison test:")
    print(engine.compare_values(20, 10, "greater"))

    print("\nCondition test:")
    print(engine.evaluate_condition(15, 10, "greater"))

    print("\nAnalysis test:")
    print(engine.reason(
        "Explain how mathematical reasoning works."
    ))

    print("\nSystem information:")
    print(engine.system_info())
