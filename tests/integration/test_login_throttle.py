from datetime import datetime, timedelta, timezone

import pytest
import sqlalchemy as sa
from reflex.model import ModelRegistry
from sqlmodel import Session

from contracting_hub.services import auth, login_throttle
from contracting_hub.services.auth import (
    AuthServiceError,
    AuthServiceErrorCode,
    login_user,
    register_user,
)
from contracting_hub.services.login_throttle import (
    ATTEMPT_WINDOW,
    MAX_ACCOUNT_FAILURES,
    MAX_CONNECTION_FAILURES,
    LoginThrottle,
)

START = datetime(2026, 1, 1, tzinfo=timezone.utc)
PASSWORD = "correct horse battery staple"


@pytest.fixture
def session():
    engine = sa.create_engine("sqlite:///:memory:")
    ModelRegistry.get_metadata().create_all(engine)
    with Session(engine) as session:
        for name in ("alice", "bob"):
            register_user(
                session=session, email=f"{name}@example.com", username=name, password=PASSWORD
            )
        yield session


@pytest.fixture
def password_checks(monkeypatch):
    checks = []
    verify = auth.verify_password
    monkeypatch.setattr(auth, "verify_password", lambda *a: checks.append(1) or verify(*a))
    return checks


def attempt(session, name="alice", password="wrong password", *, connection=None, now=START):
    try:
        login_user(
            session=session,
            email=f"{name}@example.com",
            password=password,
            connection_id=connection,
            now=now,
        )
    except AuthServiceError as error:
        return error
    return None


def test_an_account_refuses_guesses_before_checking_the_password(session, password_checks):
    for index in range(MAX_ACCOUNT_FAILURES):
        error = attempt(session, connection=f"c{index}", now=START + timedelta(seconds=index))
        assert error.code is AuthServiceErrorCode.INVALID_CREDENTIALS

    refused = attempt(session, password=PASSWORD, now=START + timedelta(minutes=5))
    assert refused.code is AuthServiceErrorCode.TOO_MANY_ATTEMPTS
    assert (refused.field, str(refused)) == (
        "form",
        "Too many failed sign-ins. Try again in 10 minutes.",
    )
    assert len(password_checks) == MAX_ACCOUNT_FAILURES
    # Other accounts are unaffected, and waiting is enough.
    assert attempt(session, "bob", PASSWORD, now=START + timedelta(minutes=5)) is None
    assert attempt(session, password=PASSWORD, now=START + ATTEMPT_WINDOW) is None


def test_a_successful_login_clears_the_accounts_failures(session):
    for _ in range(3):
        for _ in range(MAX_ACCOUNT_FAILURES - 1):
            attempt(session)
        assert attempt(session, password=PASSWORD) is None


def test_a_connection_is_limited_across_accounts_known_or_not(session, password_checks):
    for index in range(MAX_CONNECTION_FAILURES - 1):
        attempt(session, f"nobody{index}", connection="c")
    # Successes neither count nor buy new guesses.
    assert attempt(session, "bob", PASSWORD, connection="c") is None
    assert attempt(session, "bob", connection="c").code is AuthServiceErrorCode.INVALID_CREDENTIALS
    password_checks.clear()
    refused = attempt(session, "bob", PASSWORD, connection="c")
    assert refused.code is AuthServiceErrorCode.TOO_MANY_ATTEMPTS
    assert password_checks == []
    assert attempt(session, "bob", PASSWORD, connection="other") is None


def test_wait_message_uses_the_singular(session):
    for _ in range(MAX_ACCOUNT_FAILURES):
        attempt(session)
    refused = attempt(session, now=START + ATTEMPT_WINDOW - timedelta(seconds=30))
    assert str(refused) == "Too many failed sign-ins. Try again in 1 minute."


def test_the_throttle_keeps_a_bounded_number_of_keys(monkeypatch):
    monkeypatch.setattr(login_throttle, "MAX_TRACKED_KEYS", 2)
    throttle = LoginThrottle()
    for key in ("a", "b", "a", "c"):
        assert throttle.reserve(("connection", key), limit=2, now=START) is None
    # "b" was used longest ago and was dropped; "a" keeps both attempts.
    assert throttle.reserve(("connection", "a"), limit=2, now=START) == 15
    assert len(throttle._attempts) == 2
