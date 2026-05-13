"""测试 DeepSeek 用量 API"""
import requests, json
from datetime import datetime
from pathlib import Path

token = input("请输入 userToken: ").strip()
if not token:
    print("未输入 Token")
    exit()

headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
}

now = datetime.now()
url = f"https://platform.deepseek.com/api/v0/usage/cost?month={now.month}&year={now.year}"
print(f"请求: {url}")

r = requests.get(url, headers=headers, timeout=10)
print(f"状态: {r.status_code}")
print(f"响应:")
try:
    data = r.json()
    print(json.dumps(data, indent=2, ensure_ascii=False)[:2000])
except:
    print(r.text[:1000])

# 保存
log = Path.home() / ".deepseek-widget" / "usage_response.json"
with open(log, "w", encoding="utf-8") as f:
    f.write(r.text)
print(f"\n原始响应已保存到: {log}")
input("\n按 Enter 退出...")
