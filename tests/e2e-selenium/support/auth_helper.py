import base64
import json
import time

COGNITO_CLIENT_ID = "6fnd0k4ll3kn5td28a09ld9jmp"
COGNITO_ISSUER = "https://cognito-idp.us-east-1.amazonaws.com/us-east-1_nh10bzBWJ"


def _b64url(payload: dict) -> str:
    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def build_fake_id_token(email: str) -> str:
    header = _b64url({"alg": "RS256", "typ": "JWT"})
    payload = _b64url(
        {
            "sub": "11111111-aaaa-4aaa-8aaa-111111111111",
            "email": email,
            "aud": COGNITO_CLIENT_ID,
            "iss": COGNITO_ISSUER,
            "token_use": "id",
            "exp": int(time.time()) + 3600,
        }
    )
    return f"{header}.{payload}.fake-signature"
