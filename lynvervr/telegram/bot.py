import json
import urllib.request
import urllib.parse
from ..logger import log

API_URL = "https://api.telegram.org/bot{token}/{method}"


class Bot:
    def __init__(self, token: str):
        self.token = token
        self._offset = 0
        log.info(f"Bot oluşturuldu: {token[:10]}...")

    def _istek(self, method: str, data: dict = None) -> dict:
        url = API_URL.format(token=self.token, method=method)
        data = data or {}
        body = urllib.parse.urlencode(data).encode()
        req = urllib.request.Request(url, data=body, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            return {"ok": False, "description": str(e)}

    async def send_message(self, chat_id: int, text: str, **kwargs) -> dict:
        data = {"chat_id": chat_id, "text": text}
        data.update(kwargs)
        return self._istek("sendMessage", data)

    async def send_photo(self, chat_id: int, photo: str, **kwargs) -> dict:
        data = {"chat_id": chat_id, "photo": photo}
        data.update(kwargs)
        return self._istek("sendPhoto", data)

    async def send_chat_action(self, chat_id: int, action: str = "typing") -> dict:
        return self._istek("sendChatAction", {"chat_id": chat_id, "action": action})

    async def set_my_commands(self, commands: list) -> dict:
        return self._istek("setMyCommands", {"commands": json.dumps(commands)})

    async def get_updates(self, timeout: int = 25) -> list:
        url = API_URL.format(token=self.token, method="getUpdates")
        params = urllib.parse.urlencode({
            "offset": self._offset,
            "timeout": timeout,
            "allowed_updates": json.dumps(["message", "callback_query"]),
        })
        try:
            with urllib.request.urlopen(f"{url}?{params}", timeout=timeout + 5) as r:
                veri = json.loads(r.read().decode())
                if veri.get("ok"):
                    return veri.get("result", [])
                return []
        except Exception as e:
            log.error(f"getUpdates hata: {e}")
            return []

    async def delete_webhook(self) -> dict:
        return self._istek("deleteWebhook")

    def parse_update(self, raw: dict):
        from .types import Update, Message, Chat, User, CallbackQuery
        update_id = raw.get("update_id", 0)
        msg = raw.get("message")
        if msg:
            chat_d = msg.get("chat", {})
            user_d = msg.get("from", {})
            chat = Chat(id=chat_d.get("id"), type=chat_d.get("type", "private"), username=chat_d.get("username"))
            user = User(
                id=user_d.get("id", 0),
                is_bot=user_d.get("is_bot", False),
                first_name=user_d.get("first_name", ""),
                last_name=user_d.get("last_name"),
                username=user_d.get("username"),
            )
            m = Message(
                message_id=msg.get("message_id", 0),
                chat=chat,
                from_user=user,
                text=msg.get("text"),
                _bot=self,
            )
            return Update(update_id=update_id, message=m)

        cb = raw.get("callback_query")
        if cb:
            user_d = cb.get("from", {})
            user = User(
                id=user_d.get("id", 0),
                is_bot=user_d.get("is_bot", False),
                first_name=user_d.get("first_name", ""),
                last_name=user_d.get("last_name"),
                username=user_d.get("username"),
            )
            msg_d = cb.get("message", {})
            chat_d = msg_d.get("chat", {})
            chat = Chat(id=chat_d.get("id"), type=chat_d.get("type", "private"), username=chat_d.get("username"))
            inner_msg = Message(
                message_id=msg_d.get("message_id", 0),
                chat=chat,
                from_user=user,
                text=msg_d.get("text"),
                _bot=self,
            ) if msg_d else None
            cq = CallbackQuery(id=cb.get("id", ""), from_user=user, data=cb.get("data"), message=inner_msg, _bot=self)
            return Update(update_id=update_id, callback_query=cq)

        return Update(update_id=update_id)
