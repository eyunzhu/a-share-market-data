
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

README_FILE = "README.md"

START_MARKER = "<!-- MONEYTREE_DATA_STATUS_START -->"
END_MARKER = "<!-- MONEYTREE_DATA_STATUS_END -->"

API_URL = os.environ.get("MONEYTREE_STATUS_API_URL", "").strip()

INTERVAL_SECONDS = 300
MAX_ATTEMPTS = 30

SHANGHAI = ZoneInfo("Asia/Shanghai")


def log(message):
    """输出带北京时间的日志，并立即刷新到 GitHub Actions。"""
    now = datetime.now(SHANGHAI).strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{now}] {message}", flush=True)


def fetch_status():
    """请求 MoneyTree 状态接口。日志不输出接口 URL。"""
    if not API_URL:
        raise RuntimeError("缺少环境变量 MONEYTREE_STATUS_API_URL")

    request = urllib.request.Request(
        API_URL,
        headers={
            "Accept": "application/json",
            "User-Agent": "MoneyTree-GitHub-README-Updater",
        },
    )

    started = time.monotonic()

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            http_status = response.status
            body = response.read()

        elapsed = time.monotonic() - started
        log(f"接口请求成功，HTTP {http_status}，耗时 {elapsed:.2f} 秒")

    except urllib.error.HTTPError as error:
        elapsed = time.monotonic() - started
        log(
            f"接口 HTTP 请求失败，状态码：{error.code}，"
            f"耗时 {elapsed:.2f} 秒"
        )
        raise RuntimeError("HTTP request failed") from None

    except urllib.error.URLError as error:
        elapsed = time.monotonic() - started
        reason_type = type(error.reason).__name__
        log(
            f"接口网络请求失败，错误类型：{reason_type}，"
            f"耗时 {elapsed:.2f} 秒"
        )
        raise RuntimeError("Network request failed") from None

    except TimeoutError:
        elapsed = time.monotonic() - started
        log(f"接口请求超时，耗时 {elapsed:.2f} 秒")
        raise RuntimeError("Request timed out") from None

    try:
        result = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        log("接口返回内容不是有效的 UTF-8 JSON")
        raise RuntimeError("Invalid JSON response") from None

    if not isinstance(result, dict):
        raise RuntimeError("接口返回的数据结构不正确")

    if result.get("code") != 0:
        log(f"接口业务状态异常，code={result.get('code')}")
        raise RuntimeError("API returned an unsuccessful response")

    data = result.get("data")

    if not isinstance(data, dict):
        raise RuntimeError("接口 data 字段不是有效对象")

    return data


def check_data_readiness(data):
    """逐项检查数据是否满足更新 README 的条件。"""
    today = datetime.now(SHANGHAI).strftime("%Y%m%d")
    reasons = []

    trade_date = str(data.get("as_of_trade_date") or "")
    stocks_count = data.get("stocks_count")

    latest = data.get("latest_import_status") or {}

    log(f"当前北京时间日期：{today}")
    log(f"接口最新交易日：{trade_date or '未知'}")

    try:
        stock_count = int(stocks_count or 0)
        log(f"股票数量：{stock_count:,}")
        if stock_count <= 0:
            reasons.append("股票数量必须大于 0")
    except (ValueError, TypeError):
        stock_count = 0
        log(f"股票数量格式异常：{stocks_count!r}")
        reasons.append("股票数量不是有效数字")

    # 检查最新交易日
    if trade_date == today:
        log("检查通过：最新交易日是今天")
    else:
        log(
            f"检查未通过：最新交易日不是今天"
            f"（接口：{trade_date or '未知'}，当前：{today}）"
        )
        reasons.append("最新交易日尚未达到今天")

    # 检查最近一次导入
    import_date = str(latest.get("trade_date") or "")
    import_type = latest.get("import_type") or "未知"
    import_status = latest.get("status") or "未知"

    log(
        f"最近一次导入：类型={import_type}，"
        f"日期={import_date or '未知'}，状态={import_status}"
    )

    if import_status == "success":
        log("检查通过：最近一次导入状态成功")
    else:
        reasons.append(
            f"最近一次导入未成功（状态：{import_status}）"
        )
        log(f"检查未通过：最近一次导入状态为 {import_status}")

    if import_date == today:
        log("检查通过：最近一次导入日期是今天")
    else:
        reasons.append("最近一次导入日期不是今天")
        log(
            f"检查未通过：最近一次导入日期不是今天"
            f"（当前：{import_date or '未知'}）"
        )

    # 检查三类数据覆盖日期
    required_ranges = [
        ("daily_bars_date_range", "原始日 K 线"),
        ("adj_factors_date_range", "复权因子"),
        ("adjusted_daily_bars_date_range", "复权日 K 线"),
    ]

    for key, label in required_ranges:
        date_range = data.get(key) or {}
        end_date = str(date_range.get("end") or "")

        log(f"{label}最新日期：{end_date or '未知'}")

        if end_date == today:
            log(f"检查通过：{label}已覆盖今天")
        else:
            reasons.append(
                f"{label}尚未覆盖今天（当前：{end_date or '未知'}）"
            )
            log(f"检查未通过：{label}尚未覆盖今天")

    return reasons


def is_data_ready(data):
    """保留原有判断接口，供其他代码复用。"""
    return not check_data_readiness(data)


def wait_for_data():
    log("=" * 60)
    log("开始检查 MoneyTree 数据状态")
    log(f"最大检查次数：{MAX_ATTEMPTS}")
    log(f"检查间隔：{INTERVAL_SECONDS // 60} 分钟")
    log(f"单次请求超时：30 秒")
    log("=" * 60)

    for attempt in range(1, MAX_ATTEMPTS + 1):
        log("")
        log(f"========== 第 {attempt}/{MAX_ATTEMPTS} 次检查 ==========")

        try:
            data = fetch_status()
            reasons = check_data_readiness(data)

            if not reasons:
                log("=" * 60)
                log("数据检查通过！")
                log("所有必要数据均已更新到当天。")
                log("=" * 60)
                return data

            log("数据尚未准备完成，原因汇总：")
            for reason in reasons:
                log(f"  - {reason}")

        except Exception as error:
            # 不打印异常堆栈或 URL，避免意外泄露接口地址。
            log(f"本次检查发生异常：{type(error).__name__}: {error}")

        if attempt < MAX_ATTEMPTS:
            next_check = datetime.fromtimestamp(
                time.time() + INTERVAL_SECONDS,
                SHANGHAI,
            ).strftime("%Y-%m-%d %H:%M:%S")

            log(
                f"将在 {INTERVAL_SECONDS // 60} 分钟后重试，"
                f"预计下次检查时间：{next_check}"
            )
            time.sleep(INTERVAL_SECONDS)

    log("=" * 60)
    log("等待超时，数据仍未达到发布条件。")
    log("README 保持原样，不会提交更新。")
    log("=" * 60)

    raise RuntimeError("MoneyTree data update timed out")


def format_date(value):
    value = str(value or "")

    if not re.fullmatch(r"\d{8}", value):
        return "未知"

    return f"{value[:4]}-{value[4:6]}-{value[6:8]}"


def format_datetime(value):
    if not value:
        return "未知"

    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt.astimezone(SHANGHAI).strftime("%Y-%m-%d %H:%M:%S")
    except (ValueError, TypeError):
        return "未知"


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

    stock_count = int(data.get("stocks_count") or 0)

    content = f"""## 最新数据状态 | Latest Data Status

**最新交易日：** {trade_date}

**股票数量：** {stock_count:,} 只

**最近更新时间：** {format_datetime(latest.get('finished_at'))}（北京时间）

### 历史数据覆盖范围

| 数据类型 | 历史覆盖范围 |
|---|---|
| 原始日 K 线 | {format_range(data.get('daily_bars_date_range'))} |
| 复权因子 | {format_range(data.get('adj_factors_date_range'))} |
| 复权日 K 线 | {format_range(data.get('adjusted_daily_bars_date_range'))} |

> 数据在每个 A 股交易日收盘后更新

"""

    return content


def update_readme(content):
    log("开始读取 README.md")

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
        log("README 内容没有变化，无需提交")
        return False

    with open(README_FILE, "w", encoding="utf-8") as f:
        f.write(updated)

    log("README 更新成功")
    return True


if __name__ == "__main__":
    try:
        status_data = wait_for_data()
        content = render_status(status_data)
        update_readme(content)
        log("脚本执行完成")

    except Exception as error:
        log(f"Workflow failed，错误类型：{type(error).__name__}")
        sys.exit(1)
