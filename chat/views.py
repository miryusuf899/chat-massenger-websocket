from rest_framework import generics, permissions
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .models import Message, User
from .serializers import MessageSerializer, UserSerializer


class LoginView(TokenObtainPairView):
    permission_classes = [permissions.AllowAny]


class LogoutView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        from rest_framework.response import Response
        from rest_framework import status
        return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


class UserListView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return User.objects.exclude(id=self.request.user.id)


class MessageHistoryView(generics.ListAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        other_user_id = self.kwargs["user_id"]
        user = self.request.user
        return Message.objects.filter(
            sender_id=user.id, receiver_id=other_user_id
        ) | Message.objects.filter(
            sender_id=other_user_id, receiver_id=user.id
        ).order_by("created_at")
    
from .models import Message, User, Group, GroupMessage
from .serializers import (
    MessageSerializer, UserSerializer,
    GroupSerializer, GroupCreateSerializer, GroupMessageSerializer
)
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView


class GroupListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        groups = Group.objects.filter(members=request.user)
        serializer = GroupSerializer(groups, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = GroupCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        member_ids = serializer.validated_data["member_ids"]
        name = serializer.validated_data["name"]
        group = Group.objects.create(name=name, created_by=request.user)
        group.members.add(request.user)
        for uid in member_ids:
            try:
                user = User.objects.get(id=uid)
                group.members.add(user)
            except User.DoesNotExist:
                pass
        return Response(GroupSerializer(group).data, status=status.HTTP_201_CREATED)


class GroupMessageHistoryView(generics.ListAPIView):
    serializer_class = GroupMessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        group_id = self.kwargs["group_id"]
        return GroupMessage.objects.filter(group_id=group_id).select_related("sender")