
"""
AB-AI — Reasoning Engine
Version: 1.1.0
Author: Abdelwahab Bouchiba

Core capabilities:
- Problem analysis
- Step-by-step problem decomposition
- Safe mathematical calculations
- Logical comparisons
- Condition evaluation
- Basic contradiction detection
- Structured reasoning reports

No external dependencies.
"""

import ast
import operator
import re
import unicodedata
import math


class ReasoningEngine:

    VERSION = "1.1.0"

    MAX_EXPRESSION_LENGTH = 200
    MAX_RESULT = 10**100
    MAX_EXPONENT = 10

    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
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
        },
    }

    NEGATIONS = {
        "ar": ["ليس", "لا", "لم", "لن", "غير"],
        "fr": ["ne", "pas", "jamais", "aucun"],
        "en": ["not", "no", "never", "cannot"],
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
    def clean(text):

        text = unicodedata.normalize("NFKC", text)

        return text.lower().strip()

    # --------------------------------------------------
    # LANGUAGE KEYWORD DETECTION
    # --------------------------------------------------

    def detect_language_group(self, text):

        normalized = self.clean(text)

        scores = {}

        for language, categories in self.KEYWORDS.items():

            score = 0

            for words in categories.values():

                for word in words:

                    if word in normalized:
                        score += 1

            scores[language] = score

        highest = max(scores.values())

        if highest == 0:
            return None

        winners = [
            language
            for language, score in scores.items()
            if score == highest
        ]

        return winners[0] if len(winners) == 1 else None

    # --------------------------------------------------
    # TOKENIZATION
    # --------------------------------------------------

    @staticmethod
    def tokenize(text):

        return re.findall(
            r"[\w\u0600-\u06FF]+",
            text.lower(),
            re.UNICODE
        )

    # --------------------------------------------------
    # TASK CLASSIFICATION
    # --------------------------------------------------

    def classify_task(self, text):

        normalized = self.clean(text)

        language = self.detect_language_group(normalized)

        if language is None:
            return "general"

        categories = self.KEYWORDS[language]

        scores = {
            category: sum(
                1
                for word in words
                if word in normalized
            )
            for category, words in categories.items()
        }

        highest = max(scores.values())

        if highest == 0:
            return "general"

        winners = [
            category
            for category, score in scores.items()
            if score == highest
        ]

        return winners[0] if len(winners) == 1 else "general"

    # --------------------------------------------------
    # SAFE MATHEMATICAL EVALUATION
    # --------------------------------------------------

    def _evaluate_node(self, node):

        if isinstance(node, ast.Expression):
            return self._evaluate_node(node.body)

        if isinstance(node, ast.Constant):

            if isinstance(node.value, bool):
                raise ValueError("Boolean values are not allowed")

            if isinstance(node.value, (int, float)):

                if isinstance(node.value, float) and not math.isfinite(node.value):
                    raise ValueError("Non-finite numbers are not allowed")

                return node.value

            raise ValueError("Invalid constant")

        if isinstance(node, ast.BinOp):

            operation = self.OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported operator")

            left = self._evaluate_node(node.left)
            right = self._evaluate_node(node.right)

            if isinstance(node.op, ast.Pow):

                if abs(right) > self.MAX_EXPONENT:
                    raise ValueError("Exponent too large")

            if isinstance(node.op, (ast.Mult, ast.Pow)):

                if abs(left) > self.MAX_RESULT or abs(right) > self.MAX_RESULT:
                    raise ValueError("Operand too large")

            result = operation(left, right)

            if isinstance(result, bool):
                raise ValueError("Invalid result")

            if isinstance(result, float) and not math.isfinite(result):
                raise ValueError("Non-finite result")

            if abs(result) > self.MAX_RESULT:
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
                "error": "invalid_input",
            }

        expression = expression.strip()

        if not expression:
            return {
                "success": False,
                "result": None,
                "error": "empty_expression",
            }

        if len(expression) > self.MAX_EXPRESSION_LENGTH:

            return {
                "success": False,
                "result": None,
                "error": "expression_too_long",
            }

        try:

            tree = ast.parse(expression, mode="eval")

            result = self._evaluate_node(tree)

            return {
                "success": True,
                "result": result,
                "error": None,
            }

        except ZeroDivisionError:

            return {
                "success": False,
                "result": None,
                "error": "division_by_zero",
            }

        except (ValueError, TypeError, OverflowError, SyntaxError) as error:

            return {
                "success": False,
                "result": None,
                "error": str(error),
            }

    # --------------------------------------------------
    # BASIC LOGICAL COMPARISON
    # --------------------------------------------------

    def compare_values(self, first, second, relation):

        relations = {
            "equal": operator.eq,
            "not_equal": operator.ne,
            "greater": operator.gt,
            "less": operator.lt,
            "greater_equal": operator.ge,
            "less_equal": operator.le,
        }

        function = relations.get(relation)

        if function is None:

            return {
                "success": False,
                "result": None,
                "error": "unknown_relation",
            }

        try:

            result = function(first, second)

            if not isinstance(result, bool):
                result = bool(result)

            return {
                "success": True,
                "result": result,
                "error": None,
            }

        except (TypeError, ValueError):

            return {
                "success": False,
                "result": None,
                "error": "incompatible_values",
            }

    # --------------------------------------------------
    # CONDITIONAL REASONING
    # --------------------------------------------------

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
            "error": None,
        }

    # --------------------------------------------------
    # NEGATION DETECTION
    # --------------------------------------------------

    def has_negation(self, text):

        words = set(self.tokenize(text))

        for markers in self.NEGATIONS.values():

            if any(marker in words for marker in markers):
                return True

        return False

    # --------------------------------------------------
    # BASIC CONTRADICTION DETECTION
    # --------------------------------------------------

    def detect_contradiction(self, first, second):

        first = self.normalize(first)
        second = self.normalize(second)

        first_tokens = set(self.tokenize(first))
        second_tokens = set(self.tokenize(second))

        if not first_tokens or not second_tokens:

            return {
                "contradiction": False,
                "confidence": 0.0,
                "reason": "empty_statement",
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
            ),
            "method": "rule_based_similarity",
        }

    # --------------------------------------------------
    # PROBLEM DECOMPOSITION
    # --------------------------------------------------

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
                    "description": sentence,
                })

        return steps

    # --------------------------------------------------
    # REASONING ANALYSIS
    # --------------------------------------------------

    def analyze(self, text):

        text = self.normalize(text)

        if not text:

            return {
                "success": False,
                "error": "empty_input",
            }

        task = self.classify_task(text)
        steps = self.decompose_problem(text)
        tokens = self.tokenize(text)

        return {
            "success": True,
            "input": text,
            "task": task,
            "language_group": self.detect_language_group(text),
            "tokens": tokens,
            "word_count": len(tokens),
            "steps": steps,
            "step_count": len(steps),
        }

    # --------------------------------------------------
    # STRUCTURED REASONING REPORT
    # --------------------------------------------------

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
                "This engine uses explicit rules and basic "
                "analysis. It is not a trained large language model."
            ),
        }

    # --------------------------------------------------
    # SYSTEM INFORMATION
    # --------------------------------------------------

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
            "method": "rule_based",
        }


# --------------------------------------------------
# BASIC TEST
# --------------------------------------------------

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
