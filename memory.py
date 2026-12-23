
"""
AB-AI — Memory Management Engine
Version: 1.2.0
Author: Abdelwahab Bouchiba

Features:
- Conversation management
- Message storage
- JSON persistence
- Conversation history
- Search and rename
- Safe file writing
- Data validation
- Thread-safe operations

No external dependencies.
"""

import copy
import json
import os
import threading
import uuid

from datetime import datetime, timezone


class MemoryEngine:

    VERSION = "1.2.0"

    DEFAULT_DIRECTORY = "data"
    DEFAULT_FILENAME = "memory.json"

    MAX_MESSAGE_LENGTH = 100000
    MAX_CONVERSATIONS = 10000
    MAX_TITLE_LENGTH = 200
    MAX_METADATA_LENGTH = 10000

    ROLES = (
        "system",
        "user",
        "assistant",
        "tool",
    )

    # --------------------------------------------------
    # INITIALIZATION
    # --------------------------------------------------

    def __init__(
        self,
        directory=None,
        filename=None
    ):

        self.directory = (
            directory
            if directory is not None
            else self.DEFAULT_DIRECTORY
        )

        self.filename = (
            filename
            if filename is not None
            else self.DEFAULT_FILENAME
        )

        self.filepath = os.path.join(
            self.directory,
            self.filename
        )

        self.lock = threading.RLock()

        self.data = {
            "version": self.VERSION,
            "created_at": self._timestamp(),
            "updated_at": self._timestamp(),
            "conversations": [],
        }

        self._initialize()

    # --------------------------------------------------
    # TIME
    # --------------------------------------------------

    @staticmethod
    def _timestamp():

        return datetime.now(
            timezone.utc
        ).isoformat()

    # --------------------------------------------------
    # VALIDATION
    # --------------------------------------------------

    @staticmethod
    def _valid_string(value, maximum):

        return (
            isinstance(value, str)
            and bool(value.strip())
            and len(value) <= maximum
        )

    def _validate_data(self, data):

        if not isinstance(data, dict):
            return False

        conversations = data.get("conversations")

        if not isinstance(conversations, list):
            return False

        if len(conversations) > self.MAX_CONVERSATIONS:
            return False

        seen_ids = set()

        for conversation in conversations:

            if not isinstance(conversation, dict):
                return False

            conversation_id = conversation.get("id")
            title = conversation.get("title")
            messages = conversation.get("messages")

            if not self._valid_string(conversation_id, 100):
                return False

            if conversation_id in seen_ids:
                return False

            seen_ids.add(conversation_id)

            if not self._valid_string(title, self.MAX_TITLE_LENGTH):
                return False

            if not isinstance(messages, list):
                return False

            for message in messages:

                if not isinstance(message, dict):
                    return False

                role = message.get("role")
                content = message.get("content")
                metadata = message.get("metadata", {})

                if role not in self.ROLES:
                    return False

                if not isinstance(content, str):
                    return False

                if len(content) > self.MAX_MESSAGE_LENGTH:
                    return False

                if not isinstance(metadata, dict):
                    return False

                try:

                    encoded = json.dumps(
                        metadata,
                        ensure_ascii=False
                    )

                    if len(encoded) > self.MAX_METADATA_LENGTH:
                        return False

                except (TypeError, ValueError):
                    return False

        return True

    # --------------------------------------------------
    # FILE SAVING
    # --------------------------------------------------

    def _save(self):

        self.data["updated_at"] = self._timestamp()

        temporary_path = (
            self.filepath
            + "."
            + uuid.uuid4().hex
            + ".tmp"
        )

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

    # --------------------------------------------------
    # FILE LOADING
    # --------------------------------------------------

    def load(self):

        with self.lock:

            try:

                with open(
                    self.filepath,
                    "r",
                    encoding="utf-8"
                ) as file:

                    loaded_data = json.load(file)

                if not self._validate_data(loaded_data):
                    return False

                self.data = loaded_data

                return True

            except (
                OSError,
                json.JSONDecodeError,
                UnicodeDecodeError
            ):

                return False

    # --------------------------------------------------
    # INITIALIZE STORAGE
    # --------------------------------------------------

    def _initialize(self):

        with self.lock:

            try:

                os.makedirs(
                    self.directory,
                    exist_ok=True
                )

            except OSError:
                return False

            if os.path.exists(self.filepath):

                if self.load():
                    return True

            self.data = {
                "version": self.VERSION,
                "created_at": self._timestamp(),
                "updated_at": self._timestamp(),
                "conversations": [],
            }

            return self._save()

    # --------------------------------------------------
    # CONVERSATION LOOKUP
    # --------------------------------------------------

    def _find_conversation(self, conversation_id):

        for conversation in self.data["conversations"]:

            if conversation["id"] == conversation_id:
                return conversation

        return None

    # --------------------------------------------------
    # CREATE CONVERSATION
    # --------------------------------------------------

    def create_conversation(self, title="New conversation"):

        if not isinstance(title, str):
            return None

        title = title.strip() or "New conversation"

        title = title[:self.MAX_TITLE_LENGTH]

        with self.lock:

            if len(self.data["conversations"]) >= self.MAX_CONVERSATIONS:
                return None

            conversation = {
                "id": str(uuid.uuid4()),
                "title": title,
                "created_at": self._timestamp(),
                "updated_at": self._timestamp(),
                "messages": [],
            }

            self.data["conversations"].append(conversation)

            if not self._save():

                self.data["conversations"].pop()

                return None

            return conversation["id"]

    # --------------------------------------------------
    # ADD MESSAGE
    # --------------------------------------------------

    def add_message(
        self,
        conversation_id,
        role,
        content,
        metadata=None
    ):

        if not isinstance(conversation_id, str):
            return False

        if role not in self.ROLES:
            return False

        if not isinstance(content, str):
            return False

        if len(content) > self.MAX_MESSAGE_LENGTH:
            return False

        if metadata is None:
            metadata = {}

        if not isinstance(metadata, dict):
            return False

        try:

            encoded_metadata = json.dumps(
                metadata,
                ensure_ascii=False
            )

            if len(encoded_metadata) > self.MAX_METADATA_LENGTH:
                return False

            safe_metadata = copy.deepcopy(metadata)

        except (TypeError, ValueError):
            return False

        with self.lock:

            conversation = self._find_conversation(
                conversation_id
            )

            if conversation is None:
                return False

            message = {
                "id": str(uuid.uuid4()),
                "role": role,
                "content": content,
                "metadata": safe_metadata,
                "timestamp": self._timestamp(),
            }

            conversation["messages"].append(message)
            previous_updated_at = conversation["updated_at"]

            conversation["updated_at"] = self._timestamp()

            if not self._save():

                conversation["messages"].pop()
                conversation["updated_at"] = previous_updated_at

                return False

            return True

    # --------------------------------------------------
    # GET CONVERSATION
    # --------------------------------------------------

    def get_conversation(self, conversation_id):

        if not isinstance(conversation_id, str):
            return None

        with self.lock:

            conversation = self._find_conversation(
                conversation_id
            )

            if conversation is None:
                return None

            return copy.deepcopy(conversation)

    # --------------------------------------------------
    # GET HISTORY
    # --------------------------------------------------

    def get_history(self, conversation_id, limit=None):

        if limit is not None:

            if (
                not isinstance(limit, int)
                or isinstance(limit, bool)
                or limit < 0
            ):
                return []

        conversation = self.get_conversation(
            conversation_id
        )

        if conversation is None:
            return []

        messages = conversation["messages"]

        if limit is None:
            return messages

        if limit == 0:
            return []

        return messages[-limit:]

    # --------------------------------------------------
    # LIST CONVERSATIONS
    # --------------------------------------------------

    def list_conversations(self):

        with self.lock:

            return [
                {
                    "id": item["id"],
                    "title": item["title"],
                    "created_at": item["created_at"],
                    "updated_at": item["updated_at"],
                    "message_count": len(item["messages"]),
                }
                for item in self.data["conversations"]
            ]

    # --------------------------------------------------
    # SEARCH
    # --------------------------------------------------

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
                            "message": copy.deepcopy(message),
                        })

        return results

    # --------------------------------------------------
    # RENAME CONVERSATION
    # --------------------------------------------------

    def rename_conversation(self, conversation_id, new_title):

        if not isinstance(conversation_id, str):
            return False

        if not isinstance(new_title, str):
            return False

        new_title = new_title.strip()

        if not new_title:
            return False

        new_title = new_title[:self.MAX_TITLE_LENGTH]

        with self.lock:

            conversation = self._find_conversation(
                conversation_id
            )

            if conversation is None:
                return False

            previous_title = conversation["title"]

            conversation["title"] = new_title

            if not self._save():

                conversation["title"] = previous_title

                return False

            return True

    # --------------------------------------------------
    # DELETE CONVERSATION
    # --------------------------------------------------

    def delete_conversation(self, conversation_id):

        if not isinstance(conversation_id, str):
            return False

        with self.lock:

            for index, conversation in enumerate(
                self.data["conversations"]
            ):

                if conversation["id"] == conversation_id:

                    removed = self.data["conversations"].pop(index)

                    if not self._save():

                        self.data["conversations"].insert(
                            index,
                            removed
                        )

                        return False

                    return True

        return False

    # --------------------------------------------------
    # CLEAR MEMORY
    # --------------------------------------------------

    def clear(self):

        with self.lock:

            previous = self.data["conversations"]

            self.data["conversations"] = []

            if not self._save():

                self.data["conversations"] = previous

                return False

            return True

    # --------------------------------------------------
    # STATISTICS
    # --------------------------------------------------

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
                "version": self.VERSION,
            }

    # --------------------------------------------------
    # SYSTEM INFORMATION
    # --------------------------------------------------

    def system_info(self):

        return {
            "engine": "AB-AI Memory Engine",
            "version": self.VERSION,
            "storage": "JSON",
            "persistent": True,
            "thread_safe": True,
            "external_dependencies": False,
            "maximum_message_length": self.MAX_MESSAGE_LENGTH,
            "maximum_conversations": self.MAX_CONVERSATIONS,
        }


# --------------------------------------------------
# BASIC TEST
# --------------------------------------------------

if __name__ == "__main__":

    engine = MemoryEngine(
        directory="test_data",
        filename="test_memory.json"
    )

    conversation_id = engine.create_conversation(
        "AB-AI Test Conversation"
    )

    print("=" * 45)
    print("AB-AI MEMORY ENGINE")
    print("Version:", engine.VERSION)
    print("=" * 45)

    print("\nConversation ID:")
    print(conversation_id)

    if conversation_id:

        engine.add_message(
            conversation_id,
            "user",
            "Hello AB-AI"
        )

        engine.add_message(
            conversation_id,
            "assistant",
            "Welcome to AB-AI"
        )

        print("\nHistory:")
        print(engine.get_history(conversation_id))

        print("\nStatistics:")
        print(engine.statistics())

    print("\nSystem information:")
    print(engine.system_info())
