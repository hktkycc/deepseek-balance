import json
from pathlib import Path

CONFIG_DIR = Path.home() / ".deepseek-widget"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "api_key": "",
    "user_token": "",
    "refresh_interval": 30,
    "opacity": 0.85,
    "auto_start": False,
    "window_x": None,
    "window_y": None,
}


class Config:
    def __init__(self):
        self._data = DEFAULT_CONFIG.copy()
        self._load()

    def _load(self):
        if CONFIG_FILE.exists():
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    self._data.update(loaded)
            except (json.JSONDecodeError, IOError):
                pass

    def save(self):
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2, ensure_ascii=False)

    @property
    def api_key(self) -> str:
        return self._data.get("api_key", "")

    @api_key.setter
    def api_key(self, value: str):
        self._data["api_key"] = value
        self.save()

    @property
    def refresh_interval(self) -> int:
        return self._data.get("refresh_interval", 30)

    @refresh_interval.setter
    def refresh_interval(self, value: int):
        self._data["refresh_interval"] = value
        self.save()

    @property
    def opacity(self) -> float:
        return self._data.get("opacity", 0.85)

    @opacity.setter
    def opacity(self, value: float):
        self._data["opacity"] = value
        self.save()

    @property
    def window_pos(self):
        x = self._data.get("window_x")
        y = self._data.get("window_y")
        if x is not None and y is not None:
            return (x, y)
        return None

    def set_window_pos(self, x: int, y: int):
        self._data["window_x"] = x
        self._data["window_y"] = y
        self.save()

    @property
    def auto_start(self) -> bool:
        return self._data.get("auto_start", False)

    @auto_start.setter
    def auto_start(self, value: bool):
        self._data["auto_start"] = value
        self.save()

    @property
    def user_token(self) -> str:
        return self._data.get("user_token", "")

    @user_token.setter
    def user_token(self, value: str):
        self._data["user_token"] = value
        self.save()

    def has_api_key(self) -> bool:
        return bool(self._data.get("api_key", ""))
