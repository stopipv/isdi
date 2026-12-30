import pytest

from isdi import api


def test_connected_and_ready_devices():
    scanner = api.Scanner("test")
    devices = scanner.connected_devices()
    assert devices[0] == api.Device(
        platform="test",
        serial="testdevice1",
        label="testdevice1",
        state="ready",
    )
    assert scanner.ready_devices() == devices


def test_scan_device():
    scanner = api.Scanner("test")
    res = scanner.scan("testdevice1")
    assert isinstance(res, api.ScanResult)
    assert res.device.platform == "test"
    assert res.device.serial == "testdevice1"
    assert len(res.apps) > 0
    assert isinstance(res.apps[0], api.App)
    assert res.is_rooted is False
    assert isinstance(res.rooted_reasons, list)


def test_app_details():
    scanner = api.Scanner("test")
    app_id = scanner.scan("testdevice1").apps[0].app_id
    details = scanner.app_details("testdevice1", app_id)
    assert isinstance(details, dict)
    assert type(details.get("descriptionHTML", "")) is str


def test_uninstall_app():
    scanner = api.Scanner("test")
    assert scanner.uninstall_app("testdevice1", "com.example.app") is True


def test_invalid_inputs_and_empty_scan_fail_loudly():
    with pytest.raises(ValueError):
        api.Scanner("windows")

    scanner = api.Scanner("test")
    with pytest.raises(ValueError):
        scanner.scan("")
    with pytest.raises(ValueError):
        scanner.uninstall_app("testdevice1", "../bad")
