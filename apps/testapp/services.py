import requests
from django.conf import settings
from rest_framework.exceptions import AuthenticationFailed

GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"
REQUEST_TIMEOUT = 10


def get_google_access_token(code: str) -> str:
    payload = {
        "code": code,
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }

    try:
        response = requests.post(GOOGLE_TOKEN_URL, data=payload, timeout=REQUEST_TIMEOUT)
    except requests.RequestException as exc:
        raise AuthenticationFailed("Ошибка соединения с Google OAuth.") from exc

    if response.status_code != 200:
        raise AuthenticationFailed("Не удалось обменять код Google на access_token.")

    access_token = response.json().get("access_token")
    if not access_token:
        raise AuthenticationFailed("Google не вернул access_token.")

    return access_token


def get_google_user_info(access_token: str) -> dict:
    try:
        response = requests.get(
            GOOGLE_USERINFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=REQUEST_TIMEOUT,
        )
    except requests.RequestException as exc:
        raise AuthenticationFailed("Ошибка соединения при запросе профиля Google.") from exc

    if response.status_code != 200:
        raise AuthenticationFailed("Не удалось получить данные профиля из Google.")

    data = response.json()
    email = data.get("email")
    if not email:
        raise AuthenticationFailed("В профиле Google отсутствует email.")

    return {
        "email": email.strip().lower(),
        "name": data.get("name", ""),
    }