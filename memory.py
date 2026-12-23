
"""
AB-AI — Memory Engine
Version: 1.1.0
Author: Abdelwahab Bouchiba

Persistent conversation memory.
No external dependencies.
"""

import copy
import json
import os
import threading
import uuid

from datetime import datetime, timezone


class MemoryEngine:

    VERSION = "1.1.0"
    DEFAULT_DIRECTORY = "data"
    DEFAULT_FILENAME = "memory.json"

    MAX_MESSAGE_LENGTH = 100000
    MAX_CONVERSATIONS = 10000
    MAX_TITLE_LENGTH = 200

    ALLOWED_ROLES = {
        "system", "user", "assistant", "tool"
    }

    def __init__(self, directory=None, filename=None):

        self.directory = directory or self.DEFAULT_DIRECTORY
        self.filename = filename or self.DEFAULT_FILENAME

        self.filepath = os.path.join(
            self.directory,
            self.filename
        )

        self.lock = threading.RLock()

        self.data = {
            "version": self.VERSION,
            "created_at": self._timestamp(),
            "updated_at": self._timestamp(),
            "conversations": []
        }

        self._initialize()

    @staticmethod
    def _timestamp():
        return datetime.now(timezone.utc).isoformat()

    def _initialize(self):

        with self.lock:

            os.makedirs(self.directory, exist_ok=True)

            if os.path.exists(self.filepath):

                if not self.load():
                    raise ValueError(
                        "Memory file is invalid or corrupted"
                    )

            elif not self._save():
                raise OSError("Unable to initialize memory storage")

    def _validate_data(self, data):

        if not isinstance(data, dict):
            return False

        conversations = data.get("conversations")

        if not isinstance(conversations, list):
            return False

        if len(conversations) > self.MAX_CONVERSATIONS:
            return False

        for conversation in conversations:

            if not isinstance(conversation, dict):
                return False

            if not isinstance(conversation.get("id"), str):
                return False

            if not isinstance(conversation.get("title"), str):
                return False

            if not isinstance(conversation.get("messages"), list):
                return False

            for message in conversation["messages"]:

                if not isinstance(message, dict):
                    return False

                if not isinstance(message.get("content"), str):
                    return False

                if len(message["content"]) > self.MAX_MESSAGE_LENGTH:
                    return False

                role = message.get("role")

                if not isinstance(role, str):
                    return False

                if role not in self.ALLOWED_ROLES:
                    return False

                if not isinstance(message.get("metadata", {}), dict):
                    return False

        return True

    def _save(self):

        with self.lock:

            self.data["updated_at"] = self._timestamp()

            temporary_path = self.filepath + ".tmp"

            try:

                with open(
                    temporary_path,
                    "w",
                    encoding="utf-8"
                ) as file:

                    json.dump(
                        self.data,
                        file,
                        ensure_ascii=False,
                        indent=2
                    )

                    file.flush()
                    os.fsync(file.fileno())

                os.replace(
                    temporary_path,
                    self.filepath
                )

                return True

            except (OSError, TypeError, ValueError):

                try:
                    if os.path.exists(temporary_path):
                        os.remove(temporary_path)
                except OSError:
                    pass

                return False

    def load(self):

        with self.lock:

            if not os.path.exists(self.filepath):
                return False

            try:

                with open(
                    self.filepath,
                    "r",
                    encoding="utf-8"
                ) as file:

                    loaded = json.load(file)

                if not self._validate_data(loaded):
                    return False

                self.data = loaded
                return True

            except (
                OSError,
                json.JSONDecodeError,
                UnicodeDecodeError
            ):
                return False

    def _find_conversation(self, conversation_id):

        for conversation in self.data["conversations"]:

            if conversation["id"] == conversation_id:
                return conversation

        return None

    def create_conversation(self, title="New conversation"):

        if not isinstance(title, str):
            return None

        title = title.strip() or "New conversation"
        title = title[:self.MAX_TITLE_LENGTH]

        with self.lock:

            if len(self.data["conversations"]) >= self.MAX_CONVERSATIONS:
                return None

            now = self._timestamp()

            conversation = {
                "id": str(uuid.uuid4()),
                "title": title,
                "created_at": now,
                "updated_at": now,
                "messages": []
            }

            self.data["conversations"].append(conversation)

            if not self._save():
                self.data["conversations"].remove(conversation)
                return None

            return conversation["id"]

    def add_message(
        self,
        conversation_id,
        role,
        content,
        metadata=None
    ):

        if not isinstance(role, str):
            return False

        if role not in self.ALLOWED_ROLES:
            return False

        if not isinstance(content, str):
            return False

        if len(content) > self.MAX_MESSAGE_LENGTH:
            return False

        if metadata is not None and not isinstance(metadata, dict):
            return False

        with self.lock:

            conversation = self._find_conversation(conversation_id)

            if conversation is None:
                return False

            previous_updated_at = conversation["updated_at"]

            message = {
                "id": str(uuid.uuid4()),
                "role": role,
                "content": content,
                "timestamp": self._timestamp(),
                "metadata": copy.deepcopy(metadata or {})
            }

            conversation["messages"].append(message)
            conversation["updated_at"] = self._timestamp()

            if not self._save():
                conversation["messages"].pop()
                conversation["updated_at"] = previous_updated_at
                return False

            return True

    def get_conversation(self, conversation_id):

        with self.lock:

            conversation = self._find_conversation(conversation_id)

            if conversation is None:
                return None

            return copy.deepcopy(conversation)

    def get_history(self, conversation_id, limit=None):

        conversation = self.get_conversation(conversation_id)

        if conversation is None:
            return []

        messages = conversation["messages"]

        if limit is not None:

            if not isinstance(limit, int) or isinstance(limit, bool):
                return []

            if limit < 0:
                return []

            messages = messages[-limit:] if limit else []

        return messages

    def list_conversations(self):

        with self.lock:

            return [
                {
                    "id": item["id"],
                    "title": item["title"],
                    "created_at": item.get("created_at"),
                    "updated_at": item.get("updated_at"),
                    "message_count": len(item["messages"])
                }
                for item in self.data["conversations"]
            ]

    def search(self, query):

        if not isinstance(query, str) or not query.strip():
            return []

        query = query.casefold()
        results = []

        with self.lock:

            for conversation in self.data["conversations"]:

                for message in conversation["messages"]:

                    if query in message["content"].casefold():

                        results.append({
                            "conversation_id": conversation["id"],
                            "conversation_title": conversation["title"],
                            "message": copy.deepcopy(message)
                        })

        return results

    def rename_conversation(self, conversation_id, new_title):

        if not isinstance(new_title, str):
            return False

        new_title = new_title.strip()

        if not new_title:
            return False

        new_title = new_title[:self.MAX_TITLE_LENGTH]

        with self.lock:

            conversation = self._find_conversation(conversation_id)

            if conversation is None:
                return False

            old_title = conversation["title"]
            old_updated_at = conversation["updated_at"]

            conversation["title"] = new_title
            conversation["updated_at"] = self._timestamp()

            if not self._save():
                conversation["title"] = old_title
                conversation["updated_at"] = old_updated_at
                return False

            return True

    def delete_conversation(self, conversation_id):

        with self.lock:

            conversation = self._find_conversation(conversation_id)

            if conversation is None:
                return False

            index = self.data["conversations"].index(conversation)
            self.data["conversations"].pop(index)

            if not self._save():
                self.data["conversations"].insert(index, conversation)
                return False

            return True

    def clear(self):

        with self.lock:

            previous = self.data["conversations"]
            self.data["conversations"] = []

            if not self._save():
                self.data["conversations"] = previous
                return False

            return True

    def statistics(self):

        with self.lock:

            conversations = self.data["conversations"]

            message_count = sum(
                len(item["messages"])
                for item in conversations
            )

            return {
                "conversation_count": len(conversations),
                "message_count": message_count,
                "storage_file": self.filepath,
                "version": self.VERSION
            }

    def system_info(self):

        return {
            "engine": "AB-AI Memory Engine",
            "version": self.VERSION,
            "persistent_storage": True,
            "conversation_history": True,
            "memory_search": True,
            "conversation_deletion": True,
            "storage_format": "JSON",
            "external_dependencies": False
        }


if __name__ == "__main__":

    memory = MemoryEngine()

    conversation_id = memory.create_conversation(
        "AB-AI test conversation"
    )

    if conversation_id:

        memory.add_message(
            conversation_id,
            "user",
            "Hello AB-AI"
        )

        memory.add_message(
            conversation_id,
            "assistant",
            "Welcome to AB-AI"
        )

        print("Conversation:")
        print(memory.get_conversation(conversation_id))

        print("\nStatistics:")
        print(memory.statistics())

        print("\nSystem information:")
        print(memory.system_info())
