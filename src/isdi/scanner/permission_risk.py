"""How sensitive an Android permission is, and what it lets an app do.

The levels follow what spyware used against intimate partners asks for
("The Spyware Used in Intimate Partner Violence", IEEE S&P 2018):

  high    lets the app watch the person directly (location, microphone,
          camera, messages, calls, contacts, photos, other apps' screens).
  medium  reveals personal data or helps an app hide or persist, but is not
          surveillance on its own.
  low     everything else (network, notifications, vibration, ...).

Permissions not listed here are low and shown under "Other".
"""

HIGH, MEDIUM, LOW = "high", "medium", "low"
LEVELS = (HIGH, MEDIUM, LOW)
LEVEL_LABELS = {
    HIGH: "High sensitivity",
    MEDIUM: "Medium sensitivity",
    LOW: "Low sensitivity",
}

# Display order of categories, with an icon for each.
CATEGORIES = {
    "Location": "📍",
    "Microphone": "🎤",
    "Camera": "📷",
    "Messages (SMS)": "💬",
    "Calls & phone": "📞",
    "Contacts": "👤",
    "Photos, videos & files": "🖼️",
    "Screen & other apps": "🖥️",
    "Accounts": "🔑",
    "Calendar": "📅",
    "Body & activity": "❤️",
    "Nearby devices": "📡",
    "Installs & device control": "⚙️",
    "Network": "🌐",
    "Background running": "🔄",
    "Notifications": "🔔",
    "Other": "•",
}

# Short name (after "android.permission.") or full name ->
# (label, category, level, what it allows).
_P = {
    # Location
    "ACCESS_FINE_LOCATION": ("Precise location", "Location", HIGH,
        "Read the phone's exact location from GPS and nearby networks."),
    "ACCESS_COARSE_LOCATION": ("Approximate location", "Location", HIGH,
        "Read the phone's location to within about a city block."),
    "ACCESS_BACKGROUND_LOCATION": ("Location in the background", "Location", HIGH,
        "Read the location at any time, even when the app is not open."),
    "ACCESS_MEDIA_LOCATION": ("Location in photos", "Location", MEDIUM,
        "Read where photos and videos were taken."),
    "FOREGROUND_SERVICE_LOCATION": ("Track location while running", "Location", MEDIUM,
        "Keep using location from a service that runs with a notification."),
    # Microphone
    "RECORD_AUDIO": ("Record audio", "Microphone", HIGH,
        "Record from the microphone."),
    "CAPTURE_AUDIO_OUTPUT": ("Capture audio output", "Microphone", HIGH,
        "Record audio played by the phone, such as calls."),
    "FOREGROUND_SERVICE_MICROPHONE": ("Record while running", "Microphone", MEDIUM,
        "Keep using the microphone from a service that runs with a notification."),
    "MODIFY_AUDIO_SETTINGS": ("Change audio settings", "Microphone", LOW,
        "Change volume and which speaker is used."),
    # Camera
    "CAMERA": ("Take pictures and video", "Camera", HIGH,
        "Use the camera."),
    "FOREGROUND_SERVICE_CAMERA": ("Use camera while running", "Camera", MEDIUM,
        "Keep using the camera from a service that runs with a notification."),
    # SMS
    "READ_SMS": ("Read text messages", "Messages (SMS)", HIGH,
        "Read all SMS and MMS messages stored on the phone."),
    "RECEIVE_SMS": ("Receive text messages", "Messages (SMS)", HIGH,
        "See incoming SMS messages as they arrive."),
    "RECEIVE_MMS": ("Receive picture messages", "Messages (SMS)", HIGH,
        "See incoming MMS messages as they arrive."),
    "RECEIVE_WAP_PUSH": ("Receive WAP push messages", "Messages (SMS)", MEDIUM,
        "See incoming WAP push messages."),
    "SEND_SMS": ("Send text messages", "Messages (SMS)", HIGH,
        "Send SMS messages, which can cost money and can be used to forward data."),
    # Calls & phone
    "READ_CALL_LOG": ("Read call history", "Calls & phone", HIGH,
        "Read who the phone called and was called by, and when."),
    "WRITE_CALL_LOG": ("Change call history", "Calls & phone", MEDIUM,
        "Add or delete entries in the call history."),
    "PROCESS_OUTGOING_CALLS": ("See outgoing calls", "Calls & phone", HIGH,
        "See the number being dialed, and redirect or end the call."),
    "READ_PHONE_STATE": ("Read phone status", "Calls & phone", MEDIUM,
        "See whether a call is active, and read the phone's identifiers."),
    "READ_PHONE_NUMBERS": ("Read phone numbers", "Calls & phone", MEDIUM,
        "Read the phone numbers of this phone."),
    "READ_PRECISE_PHONE_STATE": ("Read detailed call status", "Calls & phone", MEDIUM,
        "See detailed call and network status."),
    "CALL_PHONE": ("Make phone calls", "Calls & phone", MEDIUM,
        "Call numbers without the person confirming."),
    "ANSWER_PHONE_CALLS": ("Answer phone calls", "Calls & phone", MEDIUM,
        "Answer incoming calls."),
    "MANAGE_OWN_CALLS": ("Manage its own calls", "Calls & phone", LOW,
        "Route its own calls (for calling apps)."),
    "USE_SIP": ("Make internet calls", "Calls & phone", LOW,
        "Make and receive SIP calls."),
    "ADD_VOICEMAIL": ("Add voicemail", "Calls & phone", LOW,
        "Add messages to the voicemail inbox."),
    # Contacts & accounts
    "READ_CONTACTS": ("Read contacts", "Contacts", HIGH,
        "Read all contacts, and how often the person contacts them."),
    "WRITE_CONTACTS": ("Change contacts", "Contacts", MEDIUM,
        "Add, change, or delete contacts."),
    "GET_ACCOUNTS": ("Find accounts on the phone", "Accounts", MEDIUM,
        "List the accounts (e.g. Google, email) set up on the phone."),
    "MANAGE_ACCOUNTS": ("Manage accounts", "Accounts", MEDIUM,
        "Add and remove accounts, and delete their passwords."),
    "USE_CREDENTIALS": ("Use account credentials", "Accounts", MEDIUM,
        "Ask for sign-in tokens of accounts on the phone."),
    "AUTHENTICATE_ACCOUNTS": ("Create accounts", "Accounts", LOW,
        "Act as an account provider."),
    "READ_PROFILE": ("Read your own contact card", "Accounts", MEDIUM,
        "Read the owner's own contact information."),
    # Calendar
    "READ_CALENDAR": ("Read calendar", "Calendar", MEDIUM,
        "Read calendar events, including where and with whom."),
    "WRITE_CALENDAR": ("Change calendar", "Calendar", MEDIUM,
        "Add, change, or delete calendar events."),
    # Photos & files
    "READ_EXTERNAL_STORAGE": ("Read photos and files", "Photos, videos & files", HIGH,
        "Read photos, videos, downloads, and other shared files."),
    "WRITE_EXTERNAL_STORAGE": ("Change photos and files", "Photos, videos & files", MEDIUM,
        "Add, change, or delete shared files."),
    "MANAGE_EXTERNAL_STORAGE": ("Access all files", "Photos, videos & files", HIGH,
        "Read and change every file in shared storage."),
    "READ_MEDIA_IMAGES": ("Read photos", "Photos, videos & files", HIGH,
        "Read all photos on the phone."),
    "READ_MEDIA_VIDEO": ("Read videos", "Photos, videos & files", HIGH,
        "Read all videos on the phone."),
    "READ_MEDIA_AUDIO": ("Read music and audio", "Photos, videos & files", MEDIUM,
        "Read audio files, including voice recordings."),
    "READ_MEDIA_VISUAL_USER_SELECTED": ("Read selected photos", "Photos, videos & files", LOW,
        "Read only the photos and videos the person picked."),
    # Screen & other apps
    "BIND_ACCESSIBILITY_SERVICE": ("Accessibility service", "Screen & other apps", HIGH,
        "Read everything on screen and act on other apps. Often used by spyware."),
    "BIND_NOTIFICATION_LISTENER_SERVICE": ("Read all notifications", "Screen & other apps", HIGH,
        "Read every notification, including message previews."),
    "PACKAGE_USAGE_STATS": ("See app usage", "Screen & other apps", HIGH,
        "See which apps are used, when, and for how long."),
    "READ_LOGS": ("Read system logs", "Screen & other apps", HIGH,
        "Read the system log, which can contain personal information."),
    "SYSTEM_ALERT_WINDOW": ("Draw over other apps", "Screen & other apps", MEDIUM,
        "Show windows on top of other apps."),
    "DETECT_SCREEN_CAPTURE": ("Detect screenshots", "Screen & other apps", LOW,
        "Know when a screenshot is taken of the app."),
    "DETECT_SCREEN_RECORDING": ("Detect screen recording", "Screen & other apps", LOW,
        "Know when the app's screen is being recorded."),
    "FOREGROUND_SERVICE_MEDIA_PROJECTION": ("Record the screen while running", "Screen & other apps", MEDIUM,
        "Keep capturing the screen from a service that runs with a notification."),
    "QUERY_ALL_PACKAGES": ("See all installed apps", "Screen & other apps", MEDIUM,
        "List every app installed on the phone."),
    "GET_TASKS": ("See running apps", "Screen & other apps", MEDIUM,
        "See which apps are running."),
    "REORDER_TASKS": ("Bring itself to front", "Screen & other apps", LOW,
        "Move apps to the foreground."),
    # Body & activity
    "BODY_SENSORS": ("Body sensors", "Body & activity", MEDIUM,
        "Read heart rate and other body sensors."),
    "BODY_SENSORS_BACKGROUND": ("Body sensors in the background", "Body & activity", MEDIUM,
        "Read body sensors when the app is not open."),
    "ACTIVITY_RECOGNITION": ("Physical activity", "Body & activity", MEDIUM,
        "Know whether the person is walking, driving, etc."),
    "HIGH_SAMPLING_RATE_SENSORS": ("Fast motion sensors", "Body & activity", LOW,
        "Read motion sensors at a high rate."),
    # Nearby devices
    "BLUETOOTH_SCAN": ("Find nearby Bluetooth devices", "Nearby devices", MEDIUM,
        "Scan for Bluetooth devices, which can reveal location."),
    "BLUETOOTH_CONNECT": ("Connect to Bluetooth devices", "Nearby devices", LOW,
        "Connect to paired Bluetooth devices."),
    "BLUETOOTH_ADVERTISE": ("Be visible over Bluetooth", "Nearby devices", LOW,
        "Make this phone discoverable to nearby devices."),
    "NEARBY_WIFI_DEVICES": ("Find nearby Wi-Fi devices", "Nearby devices", MEDIUM,
        "Scan for nearby Wi-Fi devices, which can reveal location."),
    "UWB_RANGING": ("Ultra-wideband ranging", "Nearby devices", MEDIUM,
        "Measure distance to nearby devices."),
    "BLUETOOTH": ("Use Bluetooth", "Nearby devices", LOW, "Use Bluetooth."),
    "BLUETOOTH_ADMIN": ("Manage Bluetooth", "Nearby devices", LOW, "Turn Bluetooth on and pair devices."),
    "NFC": ("Use NFC", "Nearby devices", LOW, "Use near-field communication."),
    # Installs & device control
    "BIND_DEVICE_ADMIN": ("Device administrator", "Installs & device control", HIGH,
        "Lock or wipe the phone and stop itself from being uninstalled."),
    "REQUEST_INSTALL_PACKAGES": ("Install other apps", "Installs & device control", MEDIUM,
        "Ask to install apps from outside the app store."),
    "REQUEST_DELETE_PACKAGES": ("Uninstall apps", "Installs & device control", LOW,
        "Ask to uninstall apps."),
    "REQUEST_IGNORE_BATTERY_OPTIMIZATIONS": ("Ignore battery limits", "Background running", MEDIUM,
        "Ask to keep running in the background without battery limits."),
    "BIND_VPN_SERVICE": ("VPN", "Network", HIGH,
        "Route all of the phone's internet traffic through the app."),
    "WRITE_SETTINGS": ("Change system settings", "Installs & device control", MEDIUM,
        "Change system settings such as screen brightness."),
    "WRITE_SECURE_SETTINGS": ("Change secure settings", "Installs & device control", HIGH,
        "Change protected system settings."),
    "DISABLE_KEYGUARD": ("Disable the lock screen", "Installs & device control", MEDIUM,
        "Turn off the screen lock."),
    "CHANGE_WIFI_STATE": ("Change Wi-Fi", "Network", LOW, "Connect to and disconnect from Wi-Fi."),
    "CHANGE_NETWORK_STATE": ("Change network", "Network", LOW, "Change network connectivity."),
    # Network
    "INTERNET": ("Internet access", "Network", LOW, "Send and receive data over the internet."),
    "ACCESS_NETWORK_STATE": ("See network connections", "Network", LOW, "See whether the phone is online."),
    "ACCESS_WIFI_STATE": ("See Wi-Fi connections", "Network", LOW, "See which Wi-Fi network the phone uses."),
    # Background running
    "RECEIVE_BOOT_COMPLETED": ("Start at boot", "Background running", LOW,
        "Start itself when the phone turns on."),
    "FOREGROUND_SERVICE": ("Run in the foreground", "Background running", LOW,
        "Keep running with a notification."),
    "WAKE_LOCK": ("Keep the phone awake", "Background running", LOW,
        "Stop the phone from sleeping."),
    "SCHEDULE_EXACT_ALARM": ("Exact alarms", "Background running", LOW,
        "Run at exact times."),
    "USE_EXACT_ALARM": ("Exact alarms", "Background running", LOW, "Run at exact times."),
    "FOREGROUND_SERVICE_DATA_SYNC": ("Sync data while running", "Background running", LOW,
        "Sync data from a service that runs with a notification."),
    # Notifications
    "POST_NOTIFICATIONS": ("Show notifications", "Notifications", LOW, "Show notifications."),
    "VIBRATE": ("Vibrate", "Notifications", LOW, "Make the phone vibrate."),
    # Common non-android.permission names
    "com.google.android.c2dm.permission.RECEIVE": ("Receive push messages", "Network", LOW,
        "Receive messages from the app's servers through Google."),
    "com.google.android.gms.permission.AD_ID": ("Advertising ID", "Other", LOW,
        "Read the advertising ID used for ad tracking."),
    "com.android.vending.BILLING": ("In-app purchases", "Other", LOW,
        "Use Google Play billing."),
}

_PREFIX = "android.permission."


def describe(name: str) -> dict:
    """Label, category, level and description of an Android permission name."""
    short = name[len(_PREFIX):] if name.startswith(_PREFIX) else name
    entry = _P.get(short) or _P.get(name)
    if entry:
        label, category, level, description = entry
    else:
        tail = name.rsplit(".", 1)[-1]
        label = tail[:1] + tail[1:].lower().replace("_", " ")
        category, level, description = "Other", LOW, ""
    return {
        "name": name,
        "label": label,
        "category": category,
        "icon": CATEGORIES.get(category, ""),
        "level": level,
        "description": description,
    }


def _sort_key(p: dict):
    return (
        LEVELS.index(p["level"]),
        p.get("granted") is False,
        list(CATEGORIES).index(p["category"]),
        p["label"].lower(),
    )


def classify(permissions: list) -> list:
    """Add describe() fields to each {name, granted, kind} and sort them,
    most sensitive (and granted) first."""
    return sorted(({**describe(p["name"]), **p} for p in permissions), key=_sort_key)
