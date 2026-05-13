"""DeepSeek API 用量接口调试工具"""
import requests
import json
from datetime import datetime, timedelta

key = input("请输入你的 DeepSeek API Key: ").strip()
if not key:
    print("未输入 Key，退出")
    exit()

headers = {"Authorization": f"Bearer {key}", "Accept": "application/json"}
end = datetime.now().strftime("%Y-%m-%d")
start = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

results = []

# 1. 余额 API（官方）
print("\n1. 余额 API (官方) GET /user/balance")
try:
    r = requests.get("https://api.deepseek.com/user/balance", headers=headers, timeout=10)
    results.append(("balance", r.status_code, r.text[:1000]))
    print(f"   Status: {r.status_code}")
    print(f"   Response: {json.dumps(r.json(), indent=2, ensure_ascii=False)[:600]}")
except Exception as e:
    results.append(("balance", 0, str(e)))
    print(f"   Error: {e}")

# 2. /v1/usage（非官方）
print("\n2. 用量 API (非官方) GET /v1/usage")
try:
    url = f"https://api.deepseek.com/v1/usage?start_date={start}&end_date={end}"
    print(f"   URL: {url}")
    r = requests.get(url, headers=headers, timeout=10)
    results.append(("v1/usage", r.status_code, r.text[:2000]))
    print(f"   Status: {r.status_code}")
    print(f"   Response: {r.text[:1500]}")
except Exception as e:
    results.append(("v1/usage", 0, str(e)))
    print(f"   Error: {e}")

# 3. OpenRouter 风格的 usage API
urls_to_try = [
    ("/dashboard/usage", "https://api.deepseek.com/dashboard/usage"),
    ("/billing/usage", "https://api.deepseek.com/billing/usage"),
    ("/usage (POST)", "https://api.deepseek.com/usage"),
    ("/v1/dashboard/billing/usage", "https://api.deepseek.com/v1/dashboard/billing/usage"),
]

for name, url in urls_to_try:
    print(f"\n3. {name}")
    try:
        if "POST" in name:
            r = requests.post(url, headers=headers, json={"start_date": start, "end_date": end}, timeout=10)
        else:
            r = requests.get(url, headers=headers, params={"start_date": start, "end_date": end}, timeout=10)
        results.append((name, r.status_code, r.text[:1000]))
        print(f"   Status: {r.status_code}")
        if r.status_code == 200:
            print(f"   Response: {r.text[:800]}")
        else:
            print(f"   Body: {r.text[:300]}")
    except Exception as e:
        results.append((name, 0, str(e)))
        print(f"   Error: {e}")

# 保存结果
from pathlib import Path
log = Path.home() / ".deepseek-widget" / "usage_debug.log"
log.parent.mkdir(parents=True, exist_ok=True)
with open(log, "w", encoding="utf-8") as f:
    for name, status, body in results:
        f.write(f"=== {name} (status={status}) ===\n{body}\n\n")
print(f"\n调试日志已保存到: {log}")
input("\n按 Enter 退出...")
