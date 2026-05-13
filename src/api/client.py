import requests
from dataclasses import dataclass

from datetime import datetime

from .endpoints import BALANCE_URL, PLATFORM_USAGE_URL
from ..data.tracker import calc_cost


class APIError(Exception):
    pass


@dataclass
class BalanceInfo:
    total_balance: str
    granted_balance: str
    topped_up_balance: str
    is_available: bool
    currency: str


class DeepSeekClient:
    def __init__(self, api_key: str):
        self._api_key = api_key
        self._user_token: str = ""
        self._session = requests.Session()
        self._session.headers.update({
            "Accept": "application/json",
            "Authorization": f"Bearer {api_key}",
        })

    @property
    def user_token(self) -> str:
        return self._user_token

    @user_token.setter
    def user_token(self, value: str):
        self._user_token = value

    def get_balance(self) -> BalanceInfo:
        try:
            resp = self._session.get(BALANCE_URL, timeout=10)
            resp.raise_for_status()
            data = resp.json()

            if not data.get("balance_infos"):
                raise APIError("未找到余额信息")

            info = data["balance_infos"][0]
            return BalanceInfo(
                total_balance=info.get("total_balance", "0.00"),
                granted_balance=info.get("granted_balance", "0.00"),
                topped_up_balance=info.get("topped_up_balance", "0.00"),
                is_available=data.get("is_available", False),
                currency=info.get("currency", "CNY"),
            )
        except requests.RequestException as e:
            raise APIError(f"网络请求失败: {e}") from e
        except (KeyError, ValueError, IndexError) as e:
            raise APIError(f"解析响应失败: {e}") from e

    def get_platform_cost(self) -> float:
        """查询本月资金消耗（需要 userToken）"""
        if not self._user_token:
            raise APIError("未配置 UserToken")

        now = datetime.now()
        params = {"month": now.month, "year": now.year}

        try:
            resp = requests.get(
                PLATFORM_USAGE_URL,
                params=params,
                headers={
                    "Authorization": f"Bearer {self._user_token}",
                    "Accept": "application/json",
                },
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()

            biz_data = data.get("data", {}).get("biz_data", [])
            if not biz_data:
                return 0.0

            total_cost = 0.0
            for entry in biz_data[0].get("total", []):
                model = entry.get("model", "")
                prompt_tokens = 0
                completion_tokens = 0

                for usage in entry.get("usage", []):
                    t = usage.get("type", "")
                    amount = float(usage.get("amount", 0)) * 1_000_000
                    if t in ("PROMPT_TOKEN", "PROMPT_CACHE_HIT_TOKEN", "PROMPT_CACHE_MISS_TOKEN"):
                        prompt_tokens += int(amount)
                    elif t == "RESPONSE_TOKEN":
                        completion_tokens += int(amount)

                if prompt_tokens or completion_tokens:
                    total_cost += calc_cost(model, prompt_tokens, completion_tokens)

            return round(total_cost, 2)

        except requests.RequestException as e:
            raise APIError(f"用量查询失败: {e}") from e
        except (KeyError, ValueError, IndexError) as e:
            raise APIError(f"解析用量数据失败: {e}") from e

    def validate_key(self) -> bool:
        try:
            self.get_balance()
            return True
        except APIError:
            return False
