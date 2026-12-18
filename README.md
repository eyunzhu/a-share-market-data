# A股股票数据下载与 API | A-Share Market Data

<!-- MONEYTREE_DATA_STATUS_START -->

## 最新数据状态 | Latest Data Status

**最新交易日：** 2026-12-18

**股票数量：** 6,008 只

**最近更新时间：** 2026-12-18 18:16:32（北京时间）

### 历史数据覆盖范围

| 数据类型 | 历史覆盖范围 |
|---|---|
| 原始日 K 线 | 1990-12-19 至 2026-12-18 |
| 复权因子 | 1990-12-19 至 2026-12-18 |
| 复权日 K 线 | 1990-12-19 至 2026-12-18 |

> 数据在每个 A 股交易日收盘后更新

<!-- MONEYTREE_DATA_STATUS_END -->

**免费 A 股数据下载 · 历史日 K 线 · 前复权 / 后复权 · CSV 数据源 · 全量历史压缩包 · 股票行情 API**

​[**MoneyTree（发财树）**](https://money-tree.eyunzhu.com/)是一个面向个人开发者、量化研究者和数据分析人员的 A 股股票数据服务，提供标准化 CSV 股票数据下载及 API 接口。

支持沪深北交易所股票基础信息、每日全市场行情、单只股票历史 K 线、原始行情、前复权行情、后复权行情及股票复权因子等数据。

无需复杂的数据采集程序，通过 HTTP 请求即可获取 CSV 文件，方便使用 Python、Pandas、Excel、MySQL、PostgreSQL 等工具进行处理和分析。

**官方网站： ​** [**https://money-tree.eyunzhu.com/**](https://money-tree.eyunzhu.com/)

## 目录

* [数据服务概览](#数据服务概览)
* [提供哪些股票数据](#提供哪些股票数据)
* [快速开始](#快速开始)
* [数据下载接口](#数据下载接口)
* [CSV 数据字段](#csv-数据字段)
* [Python 使用示例](#python-使用示例)
* [数据应用场景](#数据应用场景)
* [免费数据与 Token](#免费数据与-token)
* [常见问题](#常见问题)
* [相关链接](#相关链接)

## 数据服务概览

| 数据类型       | 数据内容                     | 格式       |
| ---------------- | ------------------------------ | ------------ |
| 股票基础信息   | 沪深北股票列表及已收录 B 股  | CSV        |
| 全市场每日行情 | 指定交易日的全市场日 K 线    | CSV        |
| 单股历史行情   | 指定股票的历史日 K 线        | CSV        |
| 原始行情       | 未复权历史行情               | CSV        |
| 前复权行情     | 前复权历史 K 线              | CSV        |
| 后复权行情     | 后复权历史 K 线              | CSV        |
| 复权因子       | 全市场或指定股票历史复权因子 | CSV        |
| 数据接口       | HTTP API、临时签名下载链接   | JSON / CSV |

数据采用统一的 CSV 格式，适合批量下载、长期归档、数据库导入和量化策略研究。

## 提供哪些股票数据

### 1. A 股股票基础信息（Stock List）

提供沪深北交易所股票基础列表，覆盖全量 A 股及已收录 B 股。

包含：

* 股票代码及交易所标识
* 股票名称及公司全称
* 所属地区、所属行业
* 股票市场类别
* 上市日期及退市日期
* 上市状态
* 沪深港通标的状态
* 实际控制人信息

下载地址：

```
https://money-tree.eyunzhu.com/stocks/stocks_list.csv
```

### 2. 全市场每日 K 线数据（Daily Market Data）

根据交易日期下载全市场股票日 K 线数据。

包含：

* 股票代码
* 交易日期
* 开盘价、最高价、最低价、收盘价
* 昨收参考价
* 涨跌额、涨跌幅
* 成交量、成交额

接口格式：

```
https://money-tree.eyunzhu.com/daily_kline/date/{yyyymmdd}.csv
```

下载示例：

```
curl -L "https://money-tree.eyunzhu.com/daily_kline/date/20260814.csv" -o daily_kline.csv
```

适合全市场行情分析、横截面研究、股票筛选和量化策略回测。

### 3. 单只股票历史 K 线（Historical Stock Prices）

支持根据股票代码获取单只股票的历史行情。

提供三种价格处理方式：

| 类型     | 接口路径                               | 说明           |
| ---------- | ---------------------------------------- | ---------------- |
| 原始行情 | `/daily_kline/origin/{symbol}.csv` | 未复权历史行情 |
| 前复权   | `/daily_kline/qfq/{symbol}.csv`    | 前复权历史行情 |
| 后复权   | `/daily_kline/hfq/{symbol}.csv`    | 后复权历史行情 |

例如，获取平安银行（000001.SZ）的前复权日 K：

```
curl -L "https://money-tree.eyunzhu.com/daily_kline/qfq/000001.SZ.csv" -o 000001_qfq.csv
```

也可以直接在浏览器打开：

[https://money-tree.eyunzhu.com/daily_kline/qfq/000001.SZ.csv](https://money-tree.eyunzhu.com/daily_kline/qfq/000001.SZ.csv)

### 4. 股票复权因子（Adjustment Factors）

提供全市场或指定股票的历史复权因子。

全市场指定日期：

```
/adj_factor/date/{yyyymmdd}.csv
```

指定股票历史数据：

```
/adj_factor/stock/{symbol}.csv
```

示例：

```
curl -L "https://money-tree.eyunzhu.com/adj_factor/stock/000001.SZ.csv" -o adj_factor.csv
```

复权因子可用于自行计算历史价格复权、验证行情数据以及构建自定义行情处理流程。

## 快速开始

普通访问可以直接下载当前开放的免 Token 资源。

### 使用 curl 下载

```
# 1. 下载股票列表
curl -L "https://money-tree.eyunzhu.com/stocks/stocks_list.csv" -o stocks_list.csv

# 2. 下载某个交易日的全市场行情
curl -L "https://money-tree.eyunzhu.com/daily_kline/date/20260814.csv" -o daily_kline.csv

# 3. 下载平安银行前复权历史行情
curl -L "https://money-tree.eyunzhu.com/daily_kline/qfq/000001.SZ.csv" -o 000001_qfq.csv

# 4. 下载某日全市场复权因子
curl -L "https://money-tree.eyunzhu.com/adj_factor/date/20260814.csv" -o adj_factor.csv
```

### 使用 Python 下载

```
import pandas as pd

BASE_URL = "https://money-tree.eyunzhu.com"

# 股票列表
stocks = pd.read_csv(
    f"{BASE_URL}/stocks/stocks_list.csv",
    dtype={"code": str}
)

# 平安银行前复权历史行情
kline = pd.read_csv(
    f"{BASE_URL}/daily_kline/qfq/000001.SZ.csv"
)

print(stocks.head())
print(kline.tail())
```

### 下载指定日期的全市场行情

```
import pandas as pd

date = "20260814"

url = f"https://money-tree.eyunzhu.com/daily_kline/date/{date}.csv"

df = pd.read_csv(url)

# 查看涨幅靠前的股票
df = df.sort_values("pct_chg", ascending=False)

print(df.head(20))
```

## 数据下载接口

以下为主要 API 路径。

| 接口                                   | 请求方式 | 说明                   |
| ---------------------------------------- | ---------- | ------------------------ |
| `/stocks/stocks_list.csv`          | GET      | 股票基础列表           |
| `/daily_kline/date/{yyyymmdd}.csv` | GET      | 指定日期全市场日 K     |
| `/daily_kline/origin/{symbol}.csv` | GET      | 单股原始日 K           |
| `/daily_kline/qfq/{symbol}.csv`    | GET      | 单股前复权日 K         |
| `/daily_kline/hfq/{symbol}.csv`    | GET      | 单股后复权日 K         |
| `/adj_factor/date/{yyyymmdd}.csv`  | GET      | 指定日期全市场复权因子 |
| `/adj_factor/stock/{symbol}.csv`   | GET      | 单股历史复权因子       |

### 获取临时下载链接

支持通过签名接口获取临时 CSV 下载地址。

```
curl "https://money-tree.eyunzhu.com/v1/sign?path=/stocks/stocks_list.csv"
```

接口返回 JSON，可从 `data.url` 获取实际下载地址。

### Token 身份验证

对于高频调用、独立调用额度及需要更高数据访问权限的用户，可以使用 Token。

推荐使用 Authorization Header：

```
curl \
  -H "Authorization: Bearer sk_eyz_your_token_here" \
  "https://money-tree.eyunzhu.com/v1/sign?path=/daily_kline/qfq/000001.SZ.csv"
```

注意：请勿将真实 Token 提交到公开 GitHub 仓库。

具体开放资源和调用权限以官方网站说明为准。

## CSV 数据字段

### 股票列表

文件：`stocks_list.csv`

主要字段：

```
symbol,code,exchange,name,area,industry,fullname,
enname,cnspell,market,exchange_code,curr_type,
list_status,list_date,delist_date,is_hs,
act_name,act_ent_type,source,observed_date
```

### 日 K 线

文件：`daily_kline/*.csv`

主要字段：

```
symbol,trade_date,open,high,low,close,
pre_close,change,pct_chg,vol,amount
```

### 前复权 / 后复权 K 线

主要字段：

```
symbol,trade_date,open,high,low,close,
pre_close,change,pct_chg,vol,amount,
adj_factor,adjust,adjust_anchor_factor
```

### 复权因子

主要字段：

```
symbol,trade_date,adj_factor
```

完整字段解释、单位、复权计算规则及数据口径：

[https://money-tree.eyunzhu.com/](https://money-tree.eyunzhu.com/)

## 数据应用场景

本项目提供的标准化股票行情数据适用于多种开发和研究场景。

**量化交易与策略回测**

* A 股量化策略研究
* 均线、MACD、RSI 等技术指标计算
* 股票筛选与因子研究
* 历史行情回测
* 多股票横截面分析

**金融数据分析**

* A 股历史行情分析
* 股票涨跌幅统计
* 成交量及成交额分析
* 股票价格走势研究
* 市场数据可视化

**数据开发与数据库建设**

* Python Pandas 数据处理
* MySQL / PostgreSQL 数据导入
* ClickHouse 行情数据库
* 股票数据仓库建设
* CSV 历史数据归档

**金融软件及应用开发**

* 股票行情网站
* 股票分析工具
* 量化交易系统
* 金融数据可视化平台
* 股票模拟交易及回测系统

## 免费数据与 Token

MoneyTree 提供免 Token 的常规数据访问，同时支持 Token 身份验证及更高频率的数据调用。

| 访问方式      | 适用场景                             |
| --------------- | -------------------------------------- |
| 免 Token 下载 | 普通用户、个人学习、数据试用         |
| 免 Token API  | 常规程序调用                         |
| Token API     | 高频访问、独立调用额度及相应授权资源 |

目前免 Token 开放的资源包括：

* 股票基础列表
* 指定日期的全市场日 K
* 指定股票前复权历史日 K
* 指定日期的全市场复权因子

具体开放范围、请求频率和数据权限请以网站实时说明为准。

**查看完整数据服务：**

[https://money-tree.eyunzhu.com/](https://money-tree.eyunzhu.com/)

## 常见问题

### 1. A 股历史行情数据可以免费下载吗？

可以。网站开放了部分免 Token 数据资源，普通用户可以直接通过浏览器或程序下载。

### 2. 支持哪些股票市场？

主要覆盖上海证券交易所、深圳证券交易所和北京证券交易所股票，同时包含已收录的 B 股。

### 3. 可以下载单只股票的完整历史 K 线吗？

支持通过股票代码获取单只股票的历史日 K 线，并提供原始、前复权和后复权三种行情。

具体历史覆盖范围以实际数据文件为准。

### 4. 数据可以用于 Python 量化分析吗？

可以。数据采用标准 CSV 格式，可以使用 Pandas、NumPy 等 Python 工具处理，也可以导入常见数据库。

### 5. 如何获取更多数据或提高调用频率？

可以访问官方网站了解完整数据目录、Token 权限及相关服务。

### 6. 股票代码使用什么格式？

采用六位股票代码加交易所后缀的格式，例如：

* `000001.SZ`：深圳证券交易所
* `600000.SH`：上海证券交易所
* `430047.BJ`：北京证券交易所

股票代码建议按字符串处理，以保留前导零。

## 相关链接

| 资源                     | 地址                                                                                                                      |
| -------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| MoneyTree 官方网站       | [https://money-tree.eyunzhu.com/](https://money-tree.eyunzhu.com/)                                                           |
| 数据接口与调用指南       | [https://money-tree.eyunzhu.com/](https://money-tree.eyunzhu.com/)                                                           |
| 股票列表 CSV             | [https://money-tree.eyunzhu.com/stocks/stocks_list.csv](https://money-tree.eyunzhu.com/stocks/stocks_list.csv)               |
| 示例：平安银行前复权日 K | [https://money-tree.eyunzhu.com/daily_kline/qfq/000001.SZ.csv](https://money-tree.eyunzhu.com/daily_kline/qfq/000001.SZ.csv) |

## 关于 MoneyTree

MoneyTree（发财树）致力于提供方便获取、易于处理的中国 A 股市场数据。

我们希望通过标准化的数据文件和简单的 HTTP API，降低股票历史数据获取、数据整理及量化研究的门槛。

如果你正在寻找：

* A 股数据下载
* A 股历史行情数据
* 免费股票数据源
* A 股 CSV 数据
* 股票日 K 线数据
* 沪深北股票列表
* 股票前复权、后复权数据
* 中国股票市场 API
* A-share historical stock market data
* China stock market CSV dataset
* Chinese stock price API

欢迎访问：

[**https://money-tree.eyunzhu.com/**](https://money-tree.eyunzhu.com/)

## 免责声明

本项目提供的股票数据仅供学习、研究、数据分析和软件开发使用，不构成任何投资建议或交易建议。

金融市场数据可能存在延迟、缺失或修订，请在重要业务场景中自行核验数据的完整性和准确性。投资者应独立判断并承担相应风险。

