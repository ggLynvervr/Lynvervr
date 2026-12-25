from dataclasses import dataclass, field
from typing import Optional, List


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
class MessageEntity:
    type: str
    offset: int
    length: int
    url: Optional[str] = None


@dataclass
class Message:
    message_id: int
    chat: Chat
    from_user: Optional[User] = None
    text: Optional[str] = None
    photo: Optional[list] = None
    entities: List[MessageEntity] = field(default_factory=list)
    _bot: object = None

    async def answer(self, text: str, **kwargs):
        if self._bot:
            return await self._bot.send_message(self.chat.id, text, **kwargs)
        return None

    async def reply(self, text: str, **kwargs):
        kwargs["reply_to_message_id"] = self.message_id
        return await self.answer(text, **kwargs)

    async def answer_photo(self, photo: str, **kwargs):
        if self._bot:
            return await self._bot.send_photo(self.chat.id, photo, **kwargs)
        return None

    async def edit_text(self, text: str, **kwargs):
        if self._bot:
            kwargs["chat_id"] = self.chat.id
            kwargs["message_id"] = self.message_id
            kwargs["text"] = text
            return self._bot._istek("editMessageText", kwargs)
        return None

    async def delete(self):
        if self._bot:
            return self._bot._istek("deleteMessage", {
                "chat_id": self.chat.id,
                "message_id": self.message_id,
            })
        return None


@dataclass
class CallbackQuery:
    id: str
    from_user: User
    data: Optional[str] = None
    message: Optional[Message] = None
    _bot: object = None

    async def answer(self, text: str = "", show_alert: bool = False):
        if self._bot:
            return self._bot._istek("answerCallbackQuery", {
                "callback_query_id": self.id,
                "text": text,
                "show_alert": show_alert,
            })
        return None

    async def edit_message_text(self, text: str, **kwargs):
        if self._bot and self.message:
            return await self.message.edit_text(text, **kwargs)
        return None


@dataclass
class Update:
    update_id: int
    message: Optional[Message] = None
    callback_query: Optional[CallbackQuery] = None
