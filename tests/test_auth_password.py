from auth.password import hash_password, verify_password
import pytest

def test_password_hash_and_verify():
    hashed = hash_password("correct-horse-battery")
    assert hashed != "correct-horse-battery"
    assert verify_password(hashed, "correct-horse-battery")
    assert not verify_password(hashed, "wrong-password")

def test_short_password_rejected():
    with pytest.raises(ValueError):
        hash_password("short")
