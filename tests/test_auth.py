import pytest
from app import create_app, db
from app.users.models import User


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"

    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def test_register_and_login_pages(client):
    assert client.get("/users/register").status_code == 200
    assert client.get("/users/login").status_code == 200


def test_register_creates_user_with_hashed_password(client):
    res = client.post(
        "/users/register",
        data={
            "username": "test_user_9",
            "email": "test_user_9@example.com",
            "password": "StrongPassword123!",
            "confirm_password": "StrongPassword123!",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200

    user = User.query.filter_by(username="test_user_9").first()
    assert user is not None
    assert user.email == "test_user_9@example.com"
    assert user.password != "StrongPassword123!"
    assert user.check_password("StrongPassword123!") is True


def test_login_and_logout(client):
    user = User(username="auth_user_9", email="auth_user_9@example.com")
    user.set_password("SecretPass123!")
    db.session.add(user)
    db.session.commit()

    res_login = client.post(
        "/users/login",
        data={
            "username": "auth_user_9",
            "password": "SecretPass123!",
        },
        follow_redirects=True,
    )
    assert res_login.status_code == 200

    res_logout = client.get("/users/logout", follow_redirects=True)
    assert res_logout.status_code == 200

    res_profile = client.get("/users/profile", follow_redirects=False)
    assert res_profile.status_code in (301, 302)