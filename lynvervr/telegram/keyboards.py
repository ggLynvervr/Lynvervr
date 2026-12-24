import json


class InlineKeyboardButton:
    def __init__(self, text: str, callback_data: str = None, url: str = None):
        self.text = text
        self.callback_data = callback_data
        self.url = url

    def to_dict(self):
        d = {"text": self.text}
        if self.callback_data:
            d["callback_data"] = self.callback_data
        if self.url:
            d["url"] = self.url
        return d


class InlineKeyboardMarkup:
    def __init__(self, inline_keyboard: list = None):
        self.inline_keyboard = inline_keyboard or []

    def add(self, *buttons: InlineKeyboardButton):
        self.inline_keyboard.append([b.to_dict() for b in buttons])
        return self

    def to_json(self) -> str:
        return json.dumps({"inline_keyboard": self.inline_keyboard})