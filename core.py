
"""
AB AI - Core Engine
Version: 0.1
Author: Abdelwahab Bouchiba
"""

from datetime import datetime


class ABAI:
    def __init__(self):
        self.name = "AB AI"
        self.version = "0.1"
        self.history = []

    def understand(self, text):
        text = text.strip()

        if not text:
            return "اكتب طلبك أولاً."

        return text

    def think(self, text):
        question = text.lower()

        if any(word in question for word in ["مرحبا", "سلام", "hello"]):
            return "أهلاً! أنا AB AI، كيف نجم نعاونك؟"

        if "اسمك" in question:
            return "أنا AB AI، ذكاء اصطناعي قيد التطوير."

        if "الوقت" in question:
            return datetime.now().strftime("%H:%M:%S")

        return (
            "فهمت طلبك: " + text +
            "\nمازلت نتطوّر باش نولي قادر نحلّل "
            "ونجاوب على أسئلة أكثر تعقيداً."
        )

    def respond(self, text):
        question = self.understand(text)
        answer = self.think(question)

        self.history.append({
            "question": question,
            "answer": answer
        })

        return answer


if __name__ == "__main__":
    ai = ABAI()

    print("AB AI v0.1")
    print("اكتب exit للخروج")

    while True:
        user = input("\nأنت: ")

        if user.lower() == "exit":
            break

        print("\nAB AI:", ai.respond(user))
