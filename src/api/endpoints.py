# DeepSeek API 端点

BASE_URL = "https://api.deepseek.com"

# 余额查询（官方文档: https://api-docs.deepseek.com/api/get-user-balance）
BALANCE_URL = f"{BASE_URL}/user/balance"

# 平台用量（需要 userToken）
PLATFORM_USAGE_URL = "https://platform.deepseek.com/api/v0/usage/cost"

# 用量查询（非官方接口，可能变更）
USAGE_URL = f"{BASE_URL}/v1/usage"

