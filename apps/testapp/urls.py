from django.urls import path
from .views import GoogleAuthAPIView

urlpatterns = [
    path("api/v1/auth/google/", GoogleAuthAPIView.as_view(), name="google-auth"),
]