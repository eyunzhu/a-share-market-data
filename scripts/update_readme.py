
import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

README_FILE = "README.md"

START_MARKER = "<!-- MONEYTREE_DATA_STATUS_START -->"
END_MARKER = "<!-- MONEYTREE_DATA_STATUS_END -->"

API_URL = os.environ["MONEYTREE_STATUS_API_URL"]

INTERVAL_SECONDS = 300
MAX_ATTEMPTS = 30

SHANGHAI = ZoneInfo("Asia/Shanghai")


def fetch_status():
    request = urllib.request.Request(
        API_URL,
        headers={
            "Accept": "application/json",
            "User-Agent": "MoneyTree-GitHub-README-Updater",
        },
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.loads(response.read().decode("utf-8"))

    if result.get("code") != 0:
        raise RuntimeError("API returned an unsuccessful response")

    data = result.get("data")

    if not isinstance(data, dict):
        raise RuntimeError("Invalid API response")

    return data


def is_data_ready(data):
    today = datetime.now(SHANGHAI).strftime("%Y%m%d")

    trade_date = str(data.get("as_of_trade_date", ""))

    # 必须已经更新到今天的交易日
    if trade_date != today:
        return False

    # 股票基础数据必须存在
    if not data.get("stocks_count"):
        return False

    # 最近一次导入必须成功，并且属于当天
    latest = data.get("latest_import_status") or {}

    if latest.get("status") != "success":
        return False

    if str(latest.get("trade_date", "")) != today:
        return False

    # 三类主要数据都必须覆盖当天
    required_ranges = [
        "daily_bars_date_range",
        "adj_factors_date_range",
        "adjusted_daily_bars_date_range",
    ]

    for key in required_ranges:
        date_range = data.get(key) or {}

        if str(date_range.get("end", "")) != today:
            return False

    return True


def wait_for_data():
    for attempt in range(1, MAX_ATTEMPTS + 1):
        print(f"Checking MoneyTree data: {attempt}/{MAX_ATTEMPTS}")

        try:
            data = fetch_status()

            if is_data_ready(data):
                print("MoneyTree data is ready!")
                return data

            latest_date = data.get("as_of_trade_date", "unknown")
            latest_import = data.get("latest_import_status") or {}

            print(
                f"Data not ready. Latest date: {latest_date}, "
                f"import status: {latest_import.get('status', 'unknown')}"
            )

        except Exception:
            # 不打印异常详情，避免将完整接口 URL 输出到日志
            print("Request failed. Will retry later.")

        if attempt < MAX_ATTEMPTS:
            print(f"Waiting {INTERVAL_SECONDS // 60} minutes...")
            time.sleep(INTERVAL_SECONDS)

    raise RuntimeError("MoneyTree data update timed out")


def format_date(value):
    value = str(value or "")

    if not re.fullmatch(r"\d{8}", value):
        return "未知"

    return f"{value[:4]}-{value[4:6]}-{value[6:8]}"


def format_datetime(value):
    if not value:
        return "未知"

    dt = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

    return dt.astimezone(SHANGHAI).strftime(
        "%Y-%m-%d %H:%M:%S"
    )


def format_range(value):
    value = value or {}

    return (
        f"{format_date(value.get('start'))} 至 "
        f"{format_date(value.get('end'))}"
    )


def render_status(data):
    trade_date = format_date(data.get("as_of_trade_date"))

    latest = data.get("latest_import_status") or {}

    completeness = data.get(
        "data_completeness_status", "unknown"
    )

    completeness_labels = {
        "complete": "完整",
        "has_gaps": "存在历史数据缺口",
    }

    completeness_label = completeness_labels.get(
        completeness, completeness
    )

    import_labels = {
        "success": "成功",
        "failed": "失败",
        "running": "进行中",
    }

    import_status = latest.get("status", "unknown")

    content = f"""## 最新数据状态 | Latest Data Status

<badge-placeholder>

**最新交易日：** {trade_date}

**股票数量：** {data.get('stocks_count', '未知'):,} 只

**最近更新时间：** {format_datetime(latest.get('finished_at'))}（北京时间）

### 历史数据覆盖范围

| 数据类型 | 历史覆盖范围 |
|---|---|
| 原始日 K 线 | {format_range(data.get('daily_bars_date_range'))} |
| 复权因子 | {format_range(data.get('adj_factors_date_range'))} |
| 复权日 K 线 | {format_range(data.get('adjusted_daily_bars_date_range'))} |

> 数据在每个 A 股交易日收盘后更新。
> 数据完整性状态反映数据覆盖情况，存在历史缺口不代表当天数据未更新。

"""

    return content.replace("<badge-placeholder>", "")


def update_readme(content):
    with open(README_FILE, "r", encoding="utf-8") as f:
        readme = f.read()

    pattern = re.compile(
        re.escape(START_MARKER)
        + r".*?"
        + re.escape(END_MARKER),
        re.DOTALL,
    )

    replacement = (
        START_MARKER
        + "\n\n"
        + content.rstrip()
        + "\n\n"
        + END_MARKER
    )

    if not pattern.search(readme):
        raise RuntimeError("README status markers not found")

    updated = pattern.sub(
        lambda _: replacement,
        readme,
        count=1,
    )

    if updated == readme:
        print("README is already up to date")
        return False

    with open(README_FILE, "w", encoding="utf-8") as f:
        f.write(updated)

    print("README updated successfully")
    return True


if __name__ == "__main__":
    try:
        status_data = wait_for_data()
        content = render_status(status_data)
        update_readme(content)

    except Exception as error:
        print(f"Workflow failed: {error}")
        sys.exit(1)
