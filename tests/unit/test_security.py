# tests/unit/test_security.py

from app.core.security import (
    generate_session_id,
    hash_password,
    hash_session_id,
    verify_password,
)


def test_hash_password():
    password = "password123"

    hashed_password = hash_password(password)

    assert hashed_password != password


def test_hash_password_with_random_salt():
    password = "password123"

    hash1 = hash_password(password)
    hash2 = hash_password(password)

    assert hash1 != hash2


def test_verify_correct_password():
    password = "password123"
    hashed_password = hash_password(password)

    assert verify_password(password, hashed_password) is True


def test_verify_incorrect_password():
    hashed_password = hash_password("password123")

    assert verify_password("wrong_password", hashed_password) is False


def test_generate_session_id():
    session_id = generate_session_id()

    assert isinstance(session_id, str)
    assert session_id


def test_generate_unique_session_ids():
    assert generate_session_id() != generate_session_id()


def test_hash_session_id_consistency():
    session_id = generate_session_id()

    assert hash_session_id(session_id) == hash_session_id(session_id)


def test_hash_different_session_ids():
    assert hash_session_id("session1") != hash_session_id("session2")


def test_hash_session_id_format():
    session_id = generate_session_id()
    hashed_id = hash_session_id(session_id)

    assert len(hashed_id) == 64
    assert all(c in "0123456789abcdef" for c in hashed_id)