from isdi.scanner import parse_dump
from isdi.scanner.permission_risk import HIGH, LOW, MEDIUM, classify, describe


def _dump(packages):
    d = parse_dump.AndroidDump.__new__(parse_dump.AndroidDump)
    d.df = {"package": [{"Packages": packages}]}
    d.apps = None
    return d


PKG = {
    "Package [com.example.spy] (abc": {
        "flags": ["HAS_CODE"],
        "install permissions": {
            "android.permission.INTERNET: granted": True,
            "android.permission.RECEIVE_BOOT_COMPLETED: granted": True,
        },
        # Newer Android: the User block is one string.
        "User 0: ceDataInode": "1 installed=true hidden=false\nruntime permissions:\n"
        "  android.permission.ACCESS_FINE_LOCATION: granted=true, flags=[ USER_SET]\n"
        "  android.permission.RECORD_AUDIO: granted=false, flags=[ ]\n",
        # Not installed for this user: ignored.
        "User 10: ceDataInode": "0 installed=false\nruntime permissions:\n"
        "  android.permission.READ_SMS: granted=true, flags=[ ]\n",
    },
    "Package [com.example.other] (def": {
        "flags": ["SYSTEM"],
        # Older Android: the User block parses into dicts.
        "User 0": [
            {"ceDataInode": "2 installed=true hidden=false"},
            {"runtime permissions": {
                "android.permission.ACCESS_FINE_LOCATION: granted": "false, flags=[ ]",
            }},
        ],
    },
}


def test_permissions_parsed_from_install_and_runtime_blocks():
    perms = {p["name"]: p for p in _dump(PKG).permissions("com.example.spy")}
    assert perms["android.permission.INTERNET"] == {
        "name": "android.permission.INTERNET", "granted": True, "kind": "install"}
    assert perms["android.permission.ACCESS_FINE_LOCATION"]["granted"] is True
    assert perms["android.permission.RECORD_AUDIO"]["granted"] is False
    assert "android.permission.READ_SMS" not in perms


def test_apps_with_permission():
    found = dict(_dump(PKG).apps_with_permission("android.permission.ACCESS_FINE_LOCATION"))
    assert found["com.example.spy"]["granted"] is True
    assert found["com.example.other"]["granted"] is False


def test_classify_orders_by_sensitivity_then_granted():
    perms = classify([
        {"name": "android.permission.INTERNET", "granted": True, "kind": "install"},
        {"name": "android.permission.RECORD_AUDIO", "granted": False, "kind": "runtime"},
        {"name": "android.permission.ACCESS_FINE_LOCATION", "granted": True, "kind": "runtime"},
        {"name": "android.permission.READ_PHONE_STATE", "granted": True, "kind": "runtime"},
    ])
    assert [p["level"] for p in perms] == [HIGH, HIGH, MEDIUM, LOW]
    assert perms[0]["label"] == "Precise location"  # granted before not granted


def test_unknown_permission_is_low():
    p = describe("com.example.permission.C2D_MESSAGE")
    assert p["level"] == LOW and p["category"] == "Other" and p["label"] == "C2d message"


# A small `dumpsys package` in the layout ISDi saves (scanner.AndroidScanner writes
# "DUMP OF SERVICE <name>" headers). Like real dumps, it starts with "Database
# versions:" and ends with loose "Package warning messages" log lines.
DUMPSYS_PACKAGE = """
DUMP OF SERVICE package
Database versions:
  Internal:
    sdkVersion=34 databaseVersion=3

Activity Resolver Table:
  Non-Data Actions:
      android.intent.action.MAIN:
        abc123 com.example.spy/.Main filter def456

Packages:
  Package [com.example.spy] (abc123):
    userId=10123
    pkg=Package{abc123 com.example.spy}
    versionName=1.0
    install permissions:
      android.permission.INTERNET: granted=true
      android.permission.RECEIVE_BOOT_COMPLETED: granted=true
    User 0: ceDataInode=12345 installed=true hidden=false suspended=false stopped=false
      runtime permissions:
        android.permission.ACCESS_FINE_LOCATION: granted=true, flags=[ USER_SET ]
        android.permission.RECORD_AUDIO: granted=false, flags=[ ]

Package warning messages:
1/2/70 3:07 AM: No package manager settings file
1/2/70 3:07 AM: [PM]Build Info: 1234

DUMP OF SERVICE appops
"""


def test_permissions_from_a_parsed_dump(tmp_path):
    # End to end: parse a dump file the way a scan does, then read an app's
    # permissions. Unlike the tests above, this does not assume how the parser
    # shapes d["package"], so a parser change must keep permissions() working.
    f = tmp_path / "phone_android.txt"
    f.write_text(DUMPSYS_PACKAGE, encoding="utf-8")
    dump = parse_dump.AndroidDump(str(f))
    assert list(dump._get_apps()) == ["com.example.spy"]
    perms = {p["name"]: p for p in dump.permissions("com.example.spy")}
    assert perms["android.permission.INTERNET"] == {
        "name": "android.permission.INTERNET", "granted": True, "kind": "install"}
    assert perms["android.permission.ACCESS_FINE_LOCATION"]["granted"] is True
    assert perms["android.permission.ACCESS_FINE_LOCATION"]["kind"] == "runtime"
    assert perms["android.permission.RECORD_AUDIO"]["granted"] is False
    assert dump.info("com.example.spy")   # the app's details page reads the same section
