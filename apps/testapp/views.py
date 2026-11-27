import secrets
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import GoogleAuthSerializer
from .services import get_google_access_token, get_google_user_info

User = get_user_model()


class GoogleAuthAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = GoogleAuthSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        code = serializer.validated_data["code"]
        token = get_google_access_token(code)
        info = get_google_user_info(token)

        email = info["email"]
        user = User.objects.filter(email__iexact=email).first()
        is_new_user = False

        if not user:
            is_new_user = True
            base_name = email.split("@")[0][:15] or "user"
            suffix = secrets.token_hex(3)  # 6 символов, например '4f9a2c'
            username = f"{base_name}_{suffix}"
            user = User(
                username=username,
                email=email,
                first_name=info.get("name", "")[:150],
            )
            user.set_unusable_password()
            user.save()

        role = getattr(user, "role", None)
        refresh = RefreshToken.for_user(user)
        refresh["email"] = user.email
        refresh["role"] = role

        access = refresh.access_token
        access["email"] = user.email
        access["role"] = role

        return Response(
            {
                "is_new_user": is_new_user,
                "user": {
                    "id": user.pk,
                    "email": user.email,
                    "username": user.username,
                    "role": role,
                },
                "tokens": {
                    "refresh": str(refresh),
                    "access": str(access),
                },
            },
            status=status.HTTP_200_OK,
        )