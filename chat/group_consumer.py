import json
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import AnonymousUser
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from urllib.parse import parse_qs
from .models import Group, GroupMessage, User


class GroupChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = await self.get_authenticated_user()
        self.group_id = self.scope["url_route"]["kwargs"]["group_id"]

        if not self.user or not self.user.is_authenticated:
            await self.close(code=4001)
            return

        is_member = await self.check_membership()
        if not is_member:
            await self.close(code=4003)
            return

        self.room_group_name = f"group-{self.group_id}"
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "room_group_name"):
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        payload = json.loads(text_data)
        content = (payload.get("message") or "").strip()

        if not content:
            await self.send(text_data=json.dumps({"error": "Empty message"}))
            return

        message = await self.create_message(content)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat.message",
                "message": {
                    "id": message.id,
                    "content": message.content,
                    "sender_id": message.sender_id,
                    "sender_username": message.sender.username,
                    "created_at": message.created_at.isoformat(),
                },
            },
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event["message"]))

    @database_sync_to_async
    def check_membership(self):
        return Group.objects.filter(id=self.group_id, members=self.user).exists()

    @database_sync_to_async
    def get_authenticated_user(self):
        query_string = self.scope.get("query_string", b"").decode()
        token = parse_qs(query_string).get("token", [None])[0]
        if not token:
            return AnonymousUser()
        jwt_auth = JWTAuthentication()
        try:
            validated_token = jwt_auth.get_validated_token(token)
            return jwt_auth.get_user(validated_token)
        except (InvalidToken, TokenError):
            return AnonymousUser()

    @database_sync_to_async
    def create_message(self, content):
        message = GroupMessage.objects.create(
            sender=self.user,
            group_id=self.group_id,
            content=content,
        )
        return GroupMessage.objects.select_related("sender").get(id=message.id)