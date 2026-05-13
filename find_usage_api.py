"""探测 DeepSeek 平台用量内部 API 地址"""
import requests
import json
from pathlib import Path

token = input("请输入从浏览器复制的 userToken: ").strip()
if not token:
    print("未输入 Token，退出")
    exit()

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
}

# 要探测的候选路径
paths_to_try = [
    # 常见内部 API 路径
    ("GET", "/api/v1/usage"),
    ("GET", "/api/usage"),
    ("GET", "/api/billing/usage"),
    ("GET", "/api/billing"),
    ("GET", "/api/v1/billing"),
    ("GET", "/api/user/usage"),
    ("GET", "/api/dashboard/usage"),
    ("GET", "/api/statistics"),
    ("GET", "/api/v1/statistics"),
    ("GET", "/api/overview"),
    ("GET", "/v1/api/usage"),
    ("GET", "/api/spend"),
    ("GET", "/api/cost"),
    ("GET", "/api/consumption"),
    ("POST", "/api/v1/usage"),
    ("POST", "/api/usage/query"),
    # 试试看不同域名下的路径
    ("GET", "/v1/usage", "https://platform.deepseek.com"),
    ("GET", "/usage", "https://platform.deepseek.com"),
]

base_url = "https://platform.deepseek.com"
results = []

for entry in paths_to_try:
    method = entry[0]
    path = entry[1]
    domain = entry[2] if len(entry) > 2 else base_url
    url = f"{domain}{path}"

    try:
        if method == "GET":
            r = requests.get(url, headers=headers, timeout=10)
        else:
            r = requests.post(url, headers=headers, json={}, timeout=10)

        results.append((method, url, r.status_code, r.text[:500]))
        status = r.status_code
        if status == 200:
            print(f"  ✅ {method} {url} -> {status}")
            try:
                print(f"     Response: {json.dumps(r.json(), indent=2, ensure_ascii=False)[:400]}")
            except:
                print(f"     Raw: {r.text[:200]}")
        elif status == 401 or status == 403:
            print(f"  ❌ {method} {url} -> {status} (需要登录)")
        else:
            print(f"  ⬜ {method} {url} -> {status}")
    except Exception as e:
        results.append((method, url, 0, str(e)))
        print(f"  ⚠️  {method} {url} -> Error: {e}")

# 保存结果
log = Path.home() / ".deepseek-widget" / "api_scan.log"
log.parent.mkdir(parents=True, exist_ok=True)
with open(log, "w", encoding="utf-8") as f:
    for method, url, status, body in results:
        f.write(f"=== {method} {url} (status={status}) ===\n{body}\n\n")

print(f"\n结果已保存到: {log}")
print("\n找一下上面有没有返回 200 的地址，把那一行的 URL 告诉我。")
input("\n按 Enter 退出...")
