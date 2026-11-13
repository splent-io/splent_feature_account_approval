"""A sign-up files a request; an administrator approves or rejects it."""

import pytest

from splent_framework.db import db
from splent_framework.helpers.test_helpers_auth import login
from splent_io.splent_feature_account_approval.models import AccountRequest
from splent_io.splent_feature_auth.models import User
from splent_io.splent_feature_auth.passwords import MIN_LENGTH_FLOOR
from splent_io.splent_feature_auth.services import EMAIL_CONFIRMATION_SERVICE

FORM = {
    "full_name": "Ada Lovelace",
    "email": "ada@us.es",
    "password": "analytical",
    "profile": "doctorado",
    "reason": "Mi tesis",
}


@pytest.fixture(autouse=True)
def plain_signup(test_app, monkeypatch):
    monkeypatch.delitem(
        test_app.splent_services, EMAIL_CONFIRMATION_SERVICE, raising=False
    )
    monkeypatch.setitem(test_app.config, "AUTH_PASSWORD_MIN_LENGTH", MIN_LENGTH_FLOOR)
    monkeypatch.setitem(test_app.config, "AUTH_PASSWORD_CONFIRM", False)
    monkeypatch.setitem(test_app.config, "ACCOUNT_APPROVAL_DOMAINS", "us.es,alum.us.es")


def _user(client, email):
    with client.application.app_context():
        return db.session.query(User).filter_by(email=email).first()


def _request_of(client, email):
    with client.application.app_context():
        user = db.session.query(User).filter_by(email=email).one()
        return db.session.query(AccountRequest).filter_by(user_id=user.id).first()


def _make_user(client, email, role="user"):
    with client.application.app_context():
        user = User(email=email, active=True, role=role)
        user.set_password("test1234")
        db.session.add(user)
        db.session.commit()
        return user.id


def test_signup_asks_who_and_why(test_client):
    html = test_client.get("/signup/").get_data(as_text=True)
    for name in ("full_name", "profile", "reason"):
        assert f'name="{name}"' in html
    assert "@us.es" in html


def test_signup_files_a_request_and_keeps_the_account_closed(test_client):
    response = test_client.post("/signup/", data=FORM, follow_redirects=True)
    html = response.get_data(as_text=True)

    assert "Solicitud enviada" in html
    assert "confirmation link" not in html
    user = _user(test_client, "ada@us.es")
    assert user is not None and user.is_disabled
    req = _request_of(test_client, "ada@us.es")
    assert (req.full_name, req.profile, req.reason, req.status) == (
        "Ada Lovelace",
        "doctorado",
        "Mi tesis",
        "pending",
    )


def test_a_subdomain_counts(test_client):
    test_client.post("/signup/", data=dict(FORM, email="bob@lsi.us.es"))
    assert _user(test_client, "bob@lsi.us.es") is not None


def test_other_domains_are_refused(test_client):
    response = test_client.post("/signup/", data=dict(FORM, email="eve@gmail.com"))
    assert "Solo se admiten correos @us.es o @alum.us.es" in response.get_data(
        as_text=True
    )
    assert _user(test_client, "eve@gmail.com") is None


def test_a_pending_account_cannot_log_in(test_client):
    test_client.post("/signup/", data=FORM)
    response = login(test_client, "ada@us.es", "analytical")
    assert b"Mis reservas" not in response.data
    with test_client.session_transaction() as s:
        assert "_user_id" not in s


def test_only_administrators_see_the_requests(test_client):
    _make_user(test_client, "user@us.es")
    login(test_client, "user@us.es", "test1234")
    response = test_client.get("/admin/account-requests")
    assert response.status_code in (302, 403)


def test_approving_opens_the_account(test_client):
    test_client.post("/signup/", data=FORM)
    _make_user(test_client, "admin@us.es", role="admin")
    login(test_client, "admin@us.es", "test1234")
    req = _request_of(test_client, "ada@us.es")

    page = test_client.get("/admin/account-requests").get_data(as_text=True)
    assert "Ada Lovelace" in page

    test_client.post(f"/admin/account-requests/{req.id}/approve")

    assert not _user(test_client, "ada@us.es").is_disabled
    req = _request_of(test_client, "ada@us.es")
    assert req.status == "approved" and req.decided_at is not None
    assert req.decided_by_id == _user(test_client, "admin@us.es").id


def test_enabling_the_account_anywhere_approves_it(test_client):
    test_client.post("/signup/", data=FORM)
    with test_client.application.app_context():
        user = db.session.query(User).filter_by(email="ada@us.es").one()
        user.enable()
        db.session.commit()
    assert _request_of(test_client, "ada@us.es").status == "approved"


def test_rejecting_keeps_it_closed_and_can_be_reopened(test_client):
    test_client.post("/signup/", data=FORM)
    _make_user(test_client, "admin@us.es", role="admin")
    login(test_client, "admin@us.es", "test1234")
    req = _request_of(test_client, "ada@us.es")

    test_client.post(f"/admin/account-requests/{req.id}/reject")
    assert _request_of(test_client, "ada@us.es").status == "rejected"
    assert _user(test_client, "ada@us.es").is_disabled

    test_client.post(f"/admin/account-requests/{req.id}/reopen")
    assert _request_of(test_client, "ada@us.es").status == "pending"


def test_deleting_the_account_removes_its_request(test_client):
    test_client.post("/signup/", data=FORM)
    with test_client.application.app_context():
        user = db.session.query(User).filter_by(email="ada@us.es").one()
        db.session.delete(user)
        db.session.commit()
        assert db.session.query(AccountRequest).count() == 0


def test_people_cannot_approve_themselves(test_client):
    test_client.post("/signup/", data=FORM)
    _make_user(test_client, "eve@us.es")
    req = _request_of(test_client, "ada@us.es")
    login(test_client, "eve@us.es", "test1234")
    for verb in ("approve", "reject", "reopen"):
        assert test_client.post(
            f"/admin/account-requests/{req.id}/{verb}"
        ).status_code in (302, 403)
    assert _request_of(test_client, "ada@us.es").status == "pending"
    assert _user(test_client, "ada@us.es").is_disabled


def test_a_decision_is_taken_once(test_client):
    test_client.post("/signup/", data=FORM)
    _make_user(test_client, "admin@us.es", role="admin")
    login(test_client, "admin@us.es", "test1234")
    req = _request_of(test_client, "ada@us.es")
    test_client.post(f"/admin/account-requests/{req.id}/approve")
    html = test_client.post(
        f"/admin/account-requests/{req.id}/reject", follow_redirects=True
    ).get_data(as_text=True)
    assert "ya no está pendiente" in html
    assert _request_of(test_client, "ada@us.es").status == "approved"
    assert not _user(test_client, "ada@us.es").is_disabled
    html = test_client.post(
        f"/admin/account-requests/{req.id}/reopen", follow_redirects=True
    ).get_data(as_text=True)
    assert "Solo se puede reabrir" in html
    html = test_client.post(
        "/admin/account-requests/999/approve", follow_redirects=True
    ).get_data(as_text=True)
    assert "ya no está pendiente" in html


def test_the_same_address_cannot_ask_twice(test_client):
    test_client.post("/signup/", data=FORM)
    test_client.post("/signup/", data=FORM)
    with test_client.application.app_context():
        assert db.session.query(AccountRequest).count() == 1
        assert db.session.query(User).filter_by(email="ada@us.es").count() == 1


def test_approved_people_can_log_in(test_client):
    test_client.post("/signup/", data=FORM)
    _make_user(test_client, "admin@us.es", role="admin")
    login(test_client, "admin@us.es", "test1234")
    test_client.post(
        f"/admin/account-requests/{_request_of(test_client, 'ada@us.es').id}/approve"
    )
    test_client.get("/logout")
    login(test_client, "ada@us.es", "analytical")
    with test_client.session_transaction() as s:
        assert "_user_id" in s
