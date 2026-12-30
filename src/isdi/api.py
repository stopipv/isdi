"""
Public Python API for ISDi functions & dataclasses

Dependencies that import ISDi (e.g., Sherloc) were breaking all the time whenever 
`isdi.scanner' and `isdi.web' modules were renamed/removed/etc. 

This file should stay relatively stable!!! Do not remove/change names of these classes & class methods without a 
major version bump.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Literal, Optional, cast

from isdi.scanner import (
    AndroidScanner,
    AppScanner,
    IosScanner,
    TestScanner,
    valid_appid,
)

Platform = Literal["android", "ios", "test"]
PLATFORMS = ("android", "ios", "test")

__all__ = [
    "Platform",
    "PLATFORMS",
    "ISDiError",
    "Device",
    "App",
    "ScanResult",
    "Scanner",
]


class ISDiError(RuntimeError):
    """Raised when a device or scan operation fails"""


@dataclass
class Device:
    platform: Platform
    serial: str
    label: str
    state: Optional[str] = None
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    os_version: Optional[str] = None
    last_full_charge: Optional[str] = None


@dataclass
class App:
    app_id: str
    title: str
    flags: List[str]
    score: float
    risk_level: str


@dataclass
class ScanResult:
    device: Device
    apps: List[App]
    is_rooted: Optional[bool]
    rooted_reasons: List[str]


def _require_serial(serial: str) -> str:
    if not isinstance(serial, str) or not serial.strip():
        raise ValueError("Device serial must be a non-empty string")
    return serial.strip()


class Scanner:
    def __init__(self, platform: str, *, redact_dump_pii: bool = False):
        # redact_dump_pii strips PII fields from on-disk iOS dumps
        normalized = platform.strip().lower() if isinstance(platform, str) else ""
        if normalized not in PLATFORMS:
            raise ValueError(
                f"Unsupported platform {platform!r}. Expected one of {PLATFORMS}."
            )
        self.platform: Platform = cast(Platform, normalized)
        scanner_cls = {
            "android": AndroidScanner,
            "ios": IosScanner,
            "test": TestScanner,
        }[self.platform]
        kwargs = {"redact_dump_pii": redact_dump_pii} if self.platform == "ios" else {}
        self._scanner: AppScanner = scanner_cls(**kwargs)

    def connected_devices(self) -> List[Device]:
        return [
            Device(
                platform=self.platform,
                serial=entry["serial"],
                label=entry.get("label", entry["serial"]),
                state=entry.get("state"),
            )
            for entry in self._scanner.connected_devices()
        ]

    def ready_devices(self) -> List[Device]:
        return [d for d in self.connected_devices() if d.state == "ready"]

    def scan(self, serial: str) -> ScanResult:
        serial = _require_serial(serial)
        display_name, device_meta = self._scanner.device_info(serial=serial)
        device_meta = dict(device_meta or {})
        raw_apps = self._scanner.find_spyapps(serialno=serial)
        if not raw_apps:
            raise ISDiError(
                f"Scan produced no apps for {self.platform!r} device."
            )

        rooted, reasons = self._scanner.isrooted(serial)
        reason_list = (
            [reasons] if isinstance(reasons, str) and reasons else list(reasons or [])
        )

        device = Device(
            platform=self.platform,
            serial=serial,
            label=display_name or serial,
            state="ready",
            manufacturer="Apple" if self.platform == "ios" else device_meta.get("brand"),
            model=device_meta.get("model"),
            os_version=device_meta.get("version"),
            last_full_charge=(
                None if self.platform == "ios" else device_meta.get("last_full_charge")
            ),
        )
        apps = [
            App(
                app_id=app_id,
                title=str(info.get("title", "")),
                flags=list(info.get("flags", [])),
                score=float(info.get("score", 0.0)),
                risk_level=str(info.get("class_", "")),
            )
            for app_id, info in raw_apps.items()
        ]
        return ScanResult(
            device=device,
            apps=apps,
            is_rooted=rooted,
            rooted_reasons=[str(reason) for reason in reason_list],
        )

    def app_details(self, serial: str, app_id: str) -> Dict[str, Any]:
        """Returns phone install info and app-info.db data for a single app_id"""
        serial = _require_serial(serial)

        store_info, install_info = self._scanner.app_details(serial, app_id)
        merged: Dict[str, Any] = {**(install_info or {}), **(store_info or {})}
        if "descriptionHTML" in merged:
            # Scanner wraps descriptionHTML in markupsafe.Markup for Flask templates.
            merged["descriptionHTML"] = str(merged["descriptionHTML"])
        return merged

    def uninstall_app(self, serial: str, app_id: str) -> bool:
        serial = _require_serial(serial)
        if not valid_appid(app_id):
            raise ValueError(f"Invalid app_id: {app_id!r}")
        return bool(self._scanner.uninstall(serial, app_id))
