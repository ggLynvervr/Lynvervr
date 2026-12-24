class Command:
    def __init__(self, *commands: str):
        self.commands = [c.lstrip("/") for c in commands]

    def check(self, message) -> bool:
        if not message.text:
            return False
        if not message.text.startswith("/"):
            return False
        komut = message.text.split()[0][1:].split("@")[0]
        return komut in self.commands


class Text:
    def __init__(self, text: str):
        self.text = text

    def check(self, message) -> bool:
        return message.text == self.text