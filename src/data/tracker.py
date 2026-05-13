import json
from datetime import datetime, timedelta
from pathlib import Path

CONFIG_DIR = Path.home() / ".deepseek-widget"
DATA_FILE = CONFIG_DIR / "usage_data.json"

# 模型单价（元/百万 tokens）— (input_price, output_price)
MODEL_PRICES = {
    "deepseek-chat": (2.0, 8.0),
    "deepseek-reasoner": (4.0, 16.0),
    "deepseek-v4-pro": (2.0, 8.0),
    "deepseek-v4-flash": (0.5, 2.0),
}


def calc_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    input_price, output_price = MODEL_PRICES.get(model, (2.0, 8.0))
    return (prompt_tokens / 1_000_000 * input_price) + (completion_tokens / 1_000_000 * output_price)


class UsageTracker:
    def __init__(self):
        self._data: dict = {"records": []}
        self._load()

    def _load(self):
        if DATA_FILE.exists():
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self._data = json.load(f)
            except (json.JSONDecodeError, IOError):
                pass

    def _save(self):
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2, ensure_ascii=False)

    def add_record(self, model: str, prompt_tokens: int, completion_tokens: int):
        self._data.setdefault("records", []).append({
            "timestamp": datetime.now().isoformat(),
            "model": model,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
        })
        # 只保留最近 30 天
        cutoff = (datetime.now() - timedelta(days=30)).isoformat()
        self._data["records"] = [
            r for r in self._data["records"]
            if r.get("timestamp", "") >= cutoff
        ]
        self._save()

    def get_daily_usage(self, days: int = 7):
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        records = [r for r in self._data.get("records", []) if r.get("timestamp", "") >= cutoff]

        daily = {}
        for r in records:
            date = r["timestamp"][:10]
            if date not in daily:
                daily[date] = {"date": date, "prompt_tokens": 0, "completion_tokens": 0}
            daily[date]["prompt_tokens"] += r.get("prompt_tokens", 0)
            daily[date]["completion_tokens"] += r.get("completion_tokens", 0)

        result = sorted(daily.values(), key=lambda x: x["date"])
        for d in result:
            d["total_tokens"] = d["prompt_tokens"] + d["completion_tokens"]
        return result

    def get_model_summary(self):
        now = datetime.now()
        month_start = now.replace(day=1).isoformat()
        records = [r for r in self._data.get("records", []) if r.get("timestamp", "") >= month_start]

        model_data = {}
        for r in records:
            model = r.get("model", "unknown")
            if model not in model_data:
                model_data[model] = {
                    "model": model, "prompt_tokens": 0, "completion_tokens": 0
                }
            model_data[model]["prompt_tokens"] += r.get("prompt_tokens", 0)
            model_data[model]["completion_tokens"] += r.get("completion_tokens", 0)

        result = []
        for m in model_data.values():
            m["total_tokens"] = m["prompt_tokens"] + m["completion_tokens"]
            m["estimated_cost"] = round(
                calc_cost(m["model"], m["prompt_tokens"], m["completion_tokens"]), 4
            )
            result.append(m)
        return result

    def has_data(self) -> bool:
        return len(self._data.get("records", [])) > 0
