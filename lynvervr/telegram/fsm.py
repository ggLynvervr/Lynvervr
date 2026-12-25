from typing import Dict, Any


class State:
    def __init__(self, name: str):
        self.name = name

    def __str__(self):
        return self.name


class StatesGroup:
    pass


class MemoryStorage:
    def __init__(self):
        self._data: Dict[int, Dict[str, Any]] = {}

    def get(self, chat_id: int) -> dict:
        return self._data.setdefault(chat_id, {})

    def set_state(self, chat_id: int, state: str):
        self.get(chat_id)["state"] = state

    def get_state(self, chat_id: int) -> str:
        return self.get(chat_id).get("state")

    def set_data(self, chat_id: int, key: str, value: Any):
        self.get(chat_id)[key] = value

    def get_data(self, chat_id: int, key: str = None):
        if key is None:
            return self.get(chat_id)
        return self.get(chat_id).get(key)

    def clear(self, chat_id: int):
        self._data.pop(chat_id, None)
