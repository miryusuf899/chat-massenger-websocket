from django.urls import path
from .consumers import ChatConsumer
from .group_consumer import GroupChatConsumer

websocket_urlpatterns = [
    path("ws/chat/<int:user_id>/", ChatConsumer.as_asgi()),
    path("ws/group/<int:group_id>/", GroupChatConsumer.as_asgi()),
]