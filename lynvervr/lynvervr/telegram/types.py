from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    id: int
    is_bot: bool = False
    first_name: str = ""
    last_name: Optional[str] = None
    username: Optional[str] = None


@dataclass
class Chat:
    id: int
    type: str = "private"
    username: Optional[str] = None


@dataclass
class Message:
    message_id: int
    chat: Chat
    from_user: Optional[User] = None
    text: Optional[str] = None
    photo: Optional[list] = None
    _bot: object = None

    async def answer(self, text: str, **kwargs):
        if self._bot:
            return await self._bot.send_message(self.chat.id, text, **kwargs)
        return None

    async def reply(self, text: str, **kwargs):
        kwargs["reply_to_message_id"] = self.message_id
        return await self.answer(text, **kwargs)


@dataclass
class Update:
    update_id: int
    message: Optional[Message] = None