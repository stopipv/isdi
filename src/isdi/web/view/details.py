from flask import request, render_template
from isdi.web import app
from isdi.web.view.index import get_device
from isdi.scanner import valid_appid
from isdi.scanner.db import get_device_info, is_hmac_serial
from isdi.scanner.permission_risk import CATEGORIES, LEVEL_LABELS, LEVELS, describe
from isdi.config import get_config
import os
import re

config = get_config()

# Android permission names: dotted Java-style identifiers.
PERMISSION_RE = re.compile(r"^[A-Za-z0-9_.]{1,200}$")


def _is_hashed(sc, device, ser):
    """Whether ser is the stored HMAC of a scanned device (True) or a connected
    device (False); None if it is neither.

    The serial is either a connected device (live scan results) or the
    stored HMAC of a scanned device (results loaded from the database).
    Device info is only read from that device's own dump.
    """
    if sc.is_connected(ser):
        return False
    if is_hmac_serial(ser) and get_device_info(ser).get("device") == device:
        return True
    return None


def _render(**kw):
    return render_template(
        "main.html",
        title=config.TITLE,
        device_primary_user=config.DEVICE_PRIMARY_USER,
        is_termux=bool(os.environ.get("PREFIX")),
        is_debug=config.DEBUG,
        **kw,
    )


@app.route("/details/app/<device>", methods=["GET"])
def app_details(device):
    sc = get_device(device)
    if sc is None:
        return "Unknown device type", 400
    appid = request.args.get("appId", "")
    ser = request.args.get("serial", "")
    if not valid_appid(appid):
        return "Invalid app ID", 400
    hashed = _is_hashed(sc, device, ser)
    if hashed is None:
        return "Unknown or disconnected device", 400

    d, info = sc.app_details(ser, appid, hashed=hashed)
    d["appId"] = appid
    permissions = sc.app_permissions(ser, appid, hashed=hashed) if device == "android" else []
    return _render(
        task="app",
        app=d,
        info=info,
        permissions=permissions,
        levels=LEVELS,
        level_labels=LEVEL_LABELS,
        categories=CATEGORIES,
        device=device,
        serial=ser,
    )


@app.route("/permission/<device>", methods=["GET"])
def permission_apps(device):
    """All apps on the scanned device that have (or ask for) one permission."""
    sc = get_device(device)
    if sc is None or device != "android":
        return "Unknown device type", 400
    name = request.args.get("name", "")
    ser = request.args.get("serial", "")
    if not PERMISSION_RE.match(name):
        return "Invalid permission name", 400
    hashed = _is_hashed(sc, device, ser)
    if hashed is None:
        return "Unknown or disconnected device", 400

    return _render(
        task="permission",
        permission=describe(name),
        level_labels=LEVEL_LABELS,
        apps=sc.apps_with_permission(ser, name, hashed=hashed),
        device=device,
        serial=ser,
    )
