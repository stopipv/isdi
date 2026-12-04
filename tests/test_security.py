"""Regression tests for the 1.0.9 security fixes."""

import pytest

from isdi.config import get_config
from isdi.scanner import (
    AndroidScanner,
    redact_emails,
    sanitize_description,
    valid_appid,
)
from isdi.scanner import runcmd


# --- Device commands --------------------------------------------------------


def test_run_never_uses_a_shell():
    p = runcmd.run(["echo", "$(id)", ";", "touch", "/tmp/isdi-pwned"])
    assert p.returncode == 0
    assert p.stdout.strip() == "$(id) ; touch /tmp/isdi-pwned"


def test_run_missing_binary_does_not_raise():
    p = runcmd.run(["isdi-no-such-binary"])
    assert p.returncode == 127
    assert runcmd.output(["isdi-no-such-binary"]) == ""


def test_root_checks_pass_serial_as_one_argument(monkeypatch):
    from isdi.scanner import root_check

    calls = []

    def fake_run(argv, **kwargs):
        calls.append(argv)
        return runcmd.subprocess.CompletedProcess(argv, 1, "", "")

    monkeypatch.setattr(runcmd, "run", fake_run)
    root_check.check_android_root("x; reboot", ["adb"])
    assert calls
    for argv in calls:
        assert argv[:4] == ["adb", "-s", "x; reboot", "shell"] and len(argv) == 5


def test_rooted_reasons_are_escaped(app):
    from isdi.web.view.scan import _rooted_html

    html = str(_rooted_html(True, ["Detected: '<script>alert(1)</script>'"]))
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


@pytest.mark.parametrize(
    "appid,ok",
    [
        ("com.example.app", True),
        ("com.example_app-2", True),
        ("com.apple.mobilenotes", True),
        ("", False),
        ("com.x; reboot", False),
        ("$(id)", False),
        ("-k", False),
        ("../../etc/passwd", False),
    ],
)
def test_valid_appid(appid, ok):
    assert valid_appid(appid) is ok


def test_uninstall_rejects_bad_appid(monkeypatch):
    sc = AndroidScanner()
    monkeypatch.setattr(runcmd, "run", lambda *a, **k: pytest.fail("ran a command"))
    monkeypatch.setattr(runcmd, "output", lambda *a, **k: pytest.fail("ran a command"))
    assert sc.uninstall("serial", "com.x; reboot") is False


def test_dumps_are_keyed_by_serial(monkeypatch):
    sc = AndroidScanner()
    assert sc.dump_path("serial-a") != sc.dump_path("serial-b")
    # Reading a dump never talks to the device, and a missing dump is None
    # rather than another device's dump.
    monkeypatch.setattr(sc, "_dump_phone", lambda s: pytest.fail("dumped device"))
    assert sc._get_dump("serial-b") is None


# --- Redaction and sanitizing -----------------------------------------------


def test_redact_emails():
    out = redact_emails(
        "account bob.smith@example.co.uk a@b.museum "
        "/data/data/com.google.android.gms/databases/alice_gmail.com.db"
    )
    assert "bob.smith" not in out and "a@b.museum" not in out
    assert "alice" not in out
    assert "<db_email>.db" in out


def test_sanitize_description_keeps_only_br():
    out = sanitize_description('Hi<br>there<BR /><script>alert(1)</script><img src=x onerror="x">')
    assert "<br>" in out
    assert "<script" not in out and "<img" not in out
    assert "&lt;script&gt;" in out


# --- Web UI -------------------------------------------------------------------


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def authed(client):
    token = get_config().ACCESS_TOKEN
    r = client.get(f"/instruction?token={token}")
    assert r.status_code == 302
    assert "token" not in r.headers["Location"]
    with client.session_transaction() as s:
        csrf = s["csrf"]
    return client, csrf


def test_default_host_is_loopback():
    assert get_config().host == "127.0.0.1"


def test_routes_require_token(client):
    assert client.get("/instruction").status_code == 403
    assert client.get("/instruction?token=wrong").status_code == 403
    assert client.post("/kill").status_code == 403


def test_token_grants_access(authed):
    client, _ = authed
    r = client.get("/instruction")
    assert r.status_code == 200
    assert "Content-Security-Policy" in r.headers
    assert r.headers["X-Frame-Options"] == "DENY"


def test_static_files_do_not_need_token(client):
    assert client.get("/static/myjscript.js").status_code == 200


def test_post_requires_csrf(authed):
    client, csrf = authed
    assert client.post("/delete_device", data={"serial": "x"}).status_code == 403
    r = client.post("/delete_device", data={"serial": "x"}, headers={"X-CSRFToken": "bad"})
    assert r.status_code == 403
    r = client.post("/delete_device", data={"serial": "x", "csrf_token": csrf})
    assert r.status_code == 400  # past CSRF; rejected for the invalid serial


@pytest.mark.parametrize("path", ["/kill", "/delete/app/1"])
def test_state_changing_routes_reject_get(authed, path):
    client, _ = authed
    assert client.get(path).status_code == 405


def test_live_scan_requires_post(authed):
    client, _ = authed
    with client.session_transaction() as s:
        s["clientid"] = "test-client"
    r = client.get("/scan?device=test&device_owner=x&devid=testdevice1")
    assert r.status_code == 302


def test_scan_start_rejects_unknown_serial(authed):
    client, csrf = authed
    with client.session_transaction() as s:
        s["clientid"] = "test-client"
    r = client.post(
        "/scan/start",
        data={"device": "test", "device_owner": "x", "devid": "$(reboot)"},
        headers={"X-CSRFToken": csrf},
    )
    assert r.status_code == 400


def test_details_rejects_unknown_serial(authed):
    client, _ = authed
    r = client.get("/details/app/test?appId=com.example&serial=not-connected")
    assert r.status_code == 400
    r = client.get("/details/app/test?appId=$(id)&serial=testdevice1")
    assert r.status_code == 400


def test_privacy_checkup_is_gone(authed):
    """Replaced by PhoneView; its routes, including the screenshot route, no longer exist."""
    client, csrf = authed
    screenshots = get_config().screenshots_dir
    (screenshots / "0123456789abcdef.png").write_bytes(b"\x89PNG")
    try:
        assert client.get("/privacy").status_code == 404
        assert client.get("/privacy/screenshot/0123456789abcdef.png").status_code == 404
        r = client.post("/privacy/android/account", headers={"X-CSRFToken": csrf})
        assert r.status_code == 404
        page = client.get("/").get_data(as_text=True)
        assert "Privacy Checkup" not in page and "PhoneView" in page
    finally:
        (screenshots / "0123456789abcdef.png").unlink()


def test_view_results_escapes_scan_id(authed):
    client, _ = authed
    r = client.get("/view_results?scan_res=<script>x</script>")
    assert r.status_code == 404
    assert b"<script>" not in r.data


# --- iOS jailbreak check (pymobiledevice3 11.x async API) -------------------------


def test_afc2_check_uses_async_lockdown(monkeypatch):
    """Regression: the old call passed udid= (no such parameter) and never ran."""
    import pymobiledevice3.lockdown as lockdown_mod
    from isdi.scanner import root_check

    calls = []

    class Service:
        async def close(self):
            calls.append("service.close")

    class Lockdown:
        async def start_lockdown_service(self, name):
            calls.append(name)
            return Service()

        async def close(self):
            calls.append("lockdown.close")

    async def fake_create(serial=None, autopair=True, **kwargs):
        calls.append(("create", serial, autopair))
        return Lockdown()

    monkeypatch.setattr(lockdown_mod, "create_using_usbmux", fake_create)
    rooted, reasons = root_check.check_ios_jailbreak("SERIAL", ["pymobiledevice3"], [])
    assert rooted is True and "afc2" in reasons[0]
    assert calls == [("create", "SERIAL", False), "com.apple.afc2", "service.close", "lockdown.close"]

    async def no_afc2(serial=None, autopair=True, **kwargs):
        raise RuntimeError("InvalidService")

    monkeypatch.setattr(lockdown_mod, "create_using_usbmux", no_afc2)
    rooted, _ = root_check.check_ios_jailbreak("SERIAL", ["pymobiledevice3"], [])
    assert rooted is False


def test_sign_in_page_asks_for_token(client, capsys):
    import isdi.app as isdi_app

    isdi_app._last_banner = 0.0
    r = client.get("/instruction?x=1")
    assert r.status_code == 403
    page = r.get_data(as_text=True)
    assert 'action="/login"' in page and 'name="token"' in page
    assert 'value="/instruction?x=1"' in page          # comes back here after sign-in
    # The token is printed again, in a box, on the terminal (stderr) — never in the page.
    err = capsys.readouterr().err
    token = get_config().ACCESS_TOKEN
    assert "ISDi ACCESS TOKEN" in err and token in err
    assert token not in page


def test_sign_in_with_pasted_token(client):
    token = get_config().ACCESS_TOKEN
    r = client.post("/login", data={"token": "wrong", "next": "/instruction"})
    assert r.status_code == 403 and "Invalid token" in r.get_data(as_text=True)
    assert client.get("/instruction").status_code == 403

    r = client.post("/login", data={"token": f"  {token}\n", "next": "/instruction"})
    assert r.status_code == 303 and r.headers["Location"].endswith("/instruction")
    assert client.get("/instruction").status_code == 200
    with client.session_transaction() as s:
        assert s["csrf"]


def test_sign_in_with_pasted_link(client):
    token = get_config().ACCESS_TOKEN
    link = f"https://wyse-03.tail1234.ts.net/?token={token}"
    r = client.post("/login", data={"token": f" {link}\n", "next": "/instruction"})
    assert r.status_code == 303
    assert client.get("/instruction").status_code == 200


def test_session_cookie_is_lax_httponly(client):
    # Lax so that a link clicked in an email or a sheet signs in (Strict cookies set
    # during a cross-site redirect are not sent back); CSRF tokens guard changes.
    r = client.get(f"/?token={get_config().ACCESS_TOKEN}")
    cookie = r.headers.get("Set-Cookie", "")
    assert "SameSite=Lax" in cookie and "HttpOnly" in cookie


@pytest.mark.parametrize("target", ["https://evil.example/", "//evil.example/", "/\\evil.example", ""])
def test_sign_in_never_redirects_off_site(client, target):
    r = client.post("/login", data={"token": get_config().ACCESS_TOKEN, "next": target})
    assert r.status_code == 303
    assert r.headers["Location"] in ("/", "http://localhost/")


def test_pages_do_not_render_python_objects(authed):
    # e.g. {{ title.title }} on a str renders "<built-in method title ...>"
    client, _ = authed
    for path in ("/", "/instruction"):
        page = client.get(path).get_data(as_text=True)
        assert "built-in method" not in page and "object at 0x" not in page, path
