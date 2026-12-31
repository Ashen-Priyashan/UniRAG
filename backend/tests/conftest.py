from uuid import UUID

import pytest

from app.core.auth import AuthenticatedUser, get_current_user
from app.main import app


TEST_USER_ID = UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")


@pytest.fixture(autouse=True)
def override_authentication_dependency():
    app.dependency_overrides[get_current_user] = lambda: AuthenticatedUser(
        id=TEST_USER_ID,
        email="student@example.edu",
    )
    yield
    app.dependency_overrides.pop(get_current_user, None)
