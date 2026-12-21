from rest_framework import generics, status

from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .serializers import (
    RegisterSerializer,
    UserSerializer,
    LogoutSerializer,
)

from .throttles import (
    RegisterThrottle,
    LoginThrottle,
    RefreshThrottle,
)


class RegisterView(generics.CreateAPIView):

    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [RegisterThrottle]


class LoginView(TokenObtainPairView):

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [LoginThrottle]


class RefreshView(TokenRefreshView):

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [RefreshThrottle]


class MeView(generics.RetrieveAPIView):

    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class LogoutView(generics.GenericAPIView):

    serializer_class = LogoutSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )
