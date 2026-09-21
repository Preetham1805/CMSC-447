from app.auth import create_access_token, decode_access_token, hash_password, verify_password
from app.routers.services import hash_student_reference


def test_password_hash_round_trip():
    hashed = hash_password("Example123!")
    assert hashed != "Example123!"
    assert verify_password("Example123!", hashed)
    assert not verify_password("wrong", hashed)


def test_jwt_contains_user_and_role():
    token = create_access_token(7, "staff")
    payload = decode_access_token(token)
    assert payload["sub"] == "7"
    assert payload["role"] == "staff"


def test_student_identifier_is_one_way_hashed_for_storage():
    digest = hash_student_reference("AB12345")
    assert digest
    assert digest != "AB12345"
    assert digest == hash_student_reference("ab12345")
