# 使用说明

**作者**：余天赐 · 淮北师范大学

**模型名称**：`ytcmodle`（Python 包名与对外标识；类名 `YtcModle`）

---

## 1. 安装（Python）

在项目根目录 `ytcmodle/` 下：

```bash
pip install -e ".[dev]"
```

仅使用核心功能时：

```bash
pip install -e .
```

---

## 2. Python API 概览

### 2.1 拉取 K 线（ccxt）

```python
from ytcmodle.data.ccxt_fetcher import fetch_ohlcv_ccxt

df = fetch_ohlcv_ccxt("binance", "BTC/USDT", timeframe="1h", limit=500)
print(df.head())
```

### 2.2 时间语境：K 线周期 + 交易时段 + 工作日

```python
from ytcmodle.time_ctx.sessions import attach_session_columns
from ytcmodle.time_ctx.calendar import attach_calendar_columns

df = attach_session_columns(df, ts_col="timestamp")
df = attach_calendar_columns(df, ts_col="timestamp", market="crypto")
```

### 2.3 事件语境（占位）

```python
from ytcmodle.events.news_stub import attach_event_columns

df = attach_event_columns(df, ts_col="timestamp")
```

### 2.4 YtcModle 模型（核心）

```python
from ytcmodle import YtcModle, YtcModleResult
from ytcmodle.learning.ytc_modle import discretize_returns

X_sets, meta = discretize_returns(df, return_col="ret_1")
model = YtcModle(min_support=0.05, jaccard_weight=0.5)
result = model.fit_score(df, X_sets, meta)
print(result.feature_ranking.head(20))
```

包内常量：`import ytcmodle; ytcmodle.__model_name__` 为 `"ytcmodle"`。

---

## 3. 使用 HTTP POST / WebSocket

在 `ytcmodle/data/http_client.py` 中封装了 `post_json` / `get_json`。

`ytcmodle/data/ws_client.py` 提供异步订阅骨架。

---

## 4. Rust 库 `ytcmodle_core`

进入 `rust/ytcmodle_core`：

```bash
cargo build --release
cargo test
```

### 从 Python 调用 Rust（可选）

1. 安装 [maturin](https://www.maturin.rs/)：`pip install maturin`
2. 按需配置 `maturin develop --release`

---

## 5. 命令行示例

```bash
python -m ytcmodle
```

或安装后：

```bash
ytcmodle-demo --quick
```

---

## 6. 与 XGBoost 等树模型的区别

| 维度 | 树模型 | ytcmodle (YtcModle) |
|------|--------|---------------------|
| 结构 | 递归分裂路径 | 多集合包含与交集 |
| 解释 | 分裂点、增益 | 哪些语境集合重叠 |
| 时序语境 | 常作普通特征 | 显式构造集合成员关系 |

---

## 7. 扩展建议（论文/工程）

- 将新闻情感、战争与政策事件改为 **结构化时间轴** 与 NLP 打分，再映射到集合标签。
- 对不同资产（币、股、金、汇）使用 **不同会话与节假日日历**。
- 交集结果可作为 **第二层线性模型或风险约束** 的输入。
