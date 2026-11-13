"""The feature's screens and messages in English, and in Spanish by default."""

from splent_framework.helpers.test_helpers_auth import login

from splent_io.splent_feature_account_approval.tests.functional.test_routes import (  # noqa: F401
    FORM,
    _make_user,
    plain_signup,
)


def _text(response):
    return response.get_data(as_text=True)


def test_signup_in_english(in_english):
    html = _text(in_english.get("/signup/"))
    assert "Full name" in html and "What for" in html
    assert (
        "Bachelor&#39;s / Master&#39;s thesis" in html
        or "Bachelor's / Master's thesis" in html
    )
    assert "Only @us.es or @alum.us.es addresses." in html
    assert "Nombre y apellidos" not in html and "Solo correos" not in html


def test_signup_in_spanish_by_default(test_client):
    html = _text(test_client.get("/signup/"))
    assert "Nombre y apellidos" in html and "Para qué" in html
    assert "Solo correos @us.es o @alum.us.es." in html
    assert "Full name" not in html


def test_refused_domain_in_english(in_english):
    html = _text(in_english.post("/signup/", data=dict(FORM, email="eve@gmail.com")))
    assert "Only @us.es or @alum.us.es addresses are accepted." in html
    assert "Solo se admiten" not in html


def test_filed_request_in_english(in_english):
    html = _text(in_english.post("/signup/", data=FORM, follow_redirects=True))
    assert "Request sent." in html
    assert "Solicitud enviada" not in html


def test_admin_page_in_english(in_english):
    in_english.post("/signup/", data=FORM)
    _make_user(in_english, "admin@us.es", role="admin")
    login(in_english, "admin@us.es", "test1234")
    with in_english.session_transaction() as session:
        session["locale"] = "en"
    html = _text(in_english.get("/admin/account-requests"))
    for text in ("Access requests", "Pending requests", "Approve", "Reject", "PhD"):
        assert text in html, text
    assert "Solicitudes de acceso" not in html and "Aprobar" not in html


def test_admin_page_in_spanish_by_default(test_client):
    test_client.post("/signup/", data=FORM)
    _make_user(test_client, "admin@us.es", role="admin")
    login(test_client, "admin@us.es", "test1234")
    html = _text(test_client.get("/admin/account-requests"))
    for text in ("Solicitudes de acceso", "Pendientes", "Aprobar", "Doctorado"):
        assert text in html, text
    assert "Access requests" not in html


def test_signing_up_is_asking_for_access(test_client):
    """An account here is asked for, so signup says so, not «Sign up»."""
    assert test_client.application.config["SIGNUP_BY_REQUEST"] is True
    html = _text(test_client.get("/signup/"))
    assert "<h1>Solicitar acceso</h1>" in html and "Enviar solicitud" in html
    assert "Regístrate" not in _text(test_client.get("/login"))


def test_asking_for_access_in_english(in_english):
    html = _text(in_english.get("/signup/"))
    assert "<h1>Request access</h1>" in html and "Send request" in html
