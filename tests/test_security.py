from app.core.security import hash_password, verify_password


def test_correct_password_is_accepted() -> None:
    hashed = hash_password("Pravin@123")
    assert verify_password("Pravin@123", hashed) is True

def test_wrong_password_is_rejected() -> None:
    hashed = hash_password("Pravin@123")
    assert verify_password("Pravin@123456", hashed) is False