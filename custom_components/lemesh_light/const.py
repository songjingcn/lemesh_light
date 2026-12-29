"""Constants for the LeMesh Light integration."""

from datetime import timedelta

DOMAIN = "lemesh_light"
MANUFACTURER = "LeMesh"
DEFAULT_NAME = "LeMesh 灯"
# DataUpdateCoordinator.update_interval takes a timedelta, not a number of
# seconds. Passing an int raises AttributeError on int.total_seconds().
SCAN_INTERVAL_SECONDS = 20
DEFAULT_SCAN_INTERVAL = timedelta(seconds=SCAN_INTERVAL_SECONDS)
DEFAULT_TIMEOUT = 8

CONF_IP = "ip"
CONF_TOKEN = "token"
CONF_NAME = "name"
CONF_DID = "did"
CONF_MODEL = "model"

MODEL_WY02 = "lemesh.light.wy02"
SUPPORTED_MODEL_PREFIXES = ("lemesh.light.",)

# MIoT properties, siid 2 = light service. Verified on lemesh.light.wy02.
PROP_ON = (2, 1)
PROP_BRIGHTNESS = (2, 2)
PROP_COLOR_TEMP = (2, 3)
PROP_MODE = (2, 5)

READ_PROPS = (PROP_ON, PROP_BRIGHTNESS, PROP_COLOR_TEMP, PROP_MODE)

BRIGHTNESS_MIN = 1
BRIGHTNESS_MAX = 100
KELVIN_MIN = 3000
KELVIN_MAX = 6400
KELVIN_STEP = 1

# Scene modes exposed by lemesh.light.wy02 (siid 2 / piid 5).
# 0 is the plain manual mode, 1-4 are the user slots, 5-16 are presets,
# 17-20 are the "我的 1-4" slots.
MODE_NAMES = {
    0: "自定义",
    1: "自定义 1",
    2: "自定义 2",
    3: "自定义 3",
    4: "自定义 4",
    5: "日光",
    7: "月光夜间",
    8: "温馨",
    9: "电视影院",
    10: "阅读",
    11: "电脑",
    12: "会客",
    13: "娱乐",
    14: "清晨唤醒",
    15: "黄昏明亮",
    16: "夜晚助眠",
    17: "我的 1",
    18: "我的 2",
    19: "我的 3",
    20: "我的 4",
}

MODE_VALUE_BY_NAME = {name: value for value, name in MODE_NAMES.items()}
MODE_OPTIONS = [MODE_NAMES[value] for value in sorted(MODE_NAMES)]
