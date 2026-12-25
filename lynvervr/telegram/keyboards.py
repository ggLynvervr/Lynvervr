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

    def add(self, *buttons):
        self.inline_keyboard.append([b.to_dict() for b in buttons])
        return self

    def row(self, *buttons):
        self.inline_keyboard.append([b.to_dict() for b in buttons])
        return self

    def to_json(self) -> str:
        return json.dumps({"inline_keyboard": self.inline_keyboard})


class KeyboardButton:
    def __init__(self, text: str, request_contact: bool = False, request_location: bool = False):
        self.text = text
        self.request_contact = request_contact
        self.request_location = request_location

    def to_dict(self):
        d = {"text": self.text}
        if self.request_contact:
            d["request_contact"] = True
        if self.request_location:
            d["request_location"] = True
        return d


class ReplyKeyboardMarkup:
    def __init__(self, resize_keyboard: bool = True, one_time_keyboard: bool = False):
        self.keyboard = []
        self.resize_keyboard = resize_keyboard
        self.one_time_keyboard = one_time_keyboard

    def add(self, *buttons):
        self.keyboard.append([b.to_dict() for b in buttons])
        return self

    def row(self, *buttons):
        self.keyboard.append([b.to_dict() for b in buttons])
        return self

    def to_json(self) -> str:
        return json.dumps({
            "keyboard": self.keyboard,
            "resize_keyboard": self.resize_keyboard,
            "one_time_keyboard": self.one_time_keyboard,
        })


class ReplyKeyboardRemove:
    def to_json(self) -> str:
        return json.dumps({"remove_keyboard": True})
