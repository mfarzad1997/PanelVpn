from app.core.security import create_access_token, decode_access_token, hash_password, verify_password


def test_password_hash_roundtrip() -> None:
    hashed = hash_password("S3cret!Pass")
    assert hashed != "S3cret!Pass"
    assert verify_password("S3cret!Pass", hashed)
    assert not verify_password("WrongPass", hashed)


def test_access_token_roundtrip() -> None:
    token = create_access_token(subject="123e4567-e89b-12d3-a456-426614174000", role="SUPER_ADMIN")
    payload = decode_access_token(token)
    assert payload is not None
    assert payload.sub == "123e4567-e89b-12d3-a456-426614174000"
    assert payload.role == "SUPER_ADMIN"


def test_access_token_invalid() -> None:
    assert decode_access_token("not-a-valid-token") is None
