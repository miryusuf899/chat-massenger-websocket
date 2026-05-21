from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    LoginView, LogoutView, UserListView,
    MessageHistoryView, GroupListCreateView, GroupMessageHistoryView
)

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("users/", UserListView.as_view(), name="user-list"),
    path("messages/<int:user_id>/", MessageHistoryView.as_view(), name="message-history"),
    path("groups/", GroupListCreateView.as_view(), name="groups"),
    path("groups/<int:group_id>/messages/", GroupMessageHistoryView.as_view(), name="group-messages"),
]