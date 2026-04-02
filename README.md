# ytcmodle（YtcModle）

面向加密货币、美股、黄金、外汇等标的的**非树模型**时序学习框架。核心思想来自集合的**包含与交集**：不同时间语境（K 线周期、亚盘/欧盘/美盘、工作日/周末/节假日）与事件语境（新闻利好利空、地缘与政策等）各自形成特征集合；**多集合稳定交集**处视为高质量、可迁移的信号。

**模型名称 `ytcmodle`**：纪念作者姓名缩写 **YTC**（余天赐）。

**作者**：余天赐 · 淮北师范大学 · 大四

注：本模型仓库暂时没ytc指标系列参考，后续笔者会进一步优化

---

## 特性概览

| 模块 | 说明 |
|------|------|
| 数据层 | `ccxt`、HTTP POST、WebSocket 抽象（可对接交易所公开接口） |
| 时序语境 | 多周期重采样；亚盘/欧盘/美盘；工作日/周末；节假日（可扩展日历） |
| 事件语境 | 重大新闻/战争/政策等标签占位，可接入外部 NLP 或新闻 API |
| 学习核心 | **`YtcModle`（ytcmodle）**：韦恩式集交评分，交集强度与 Jaccard |

> 树模型（XGBoost 等）不是本仓库目标；核心是**集合几何**上的可解释重叠学习。

---

## 快速开始（Python）

```bash
cd ytcmodle
pip install -e ".[dev]"
```

```bash
python examples/python_quickstart.py
# 或
python -m ytcmodle
```

详见 [docs/USAGE.md](docs/USAGE.md)。

---

## Rust 核心库

数值密集的交集与 Jaccard 可用 Rust 加速，见 `rust/ytcmodle_core/`。

```bash
cd rust/ytcmodle_core
cargo build --release
cargo test
```

从 Python 调用 Rust：见 [docs/USAGE.md](docs/USAGE.md)（可选 `maturin` 绑定）。

---

## 目录结构

```
ytcmodle/
├── pyproject.toml
├── README.md
├── docs/USAGE.md
├── examples/python_quickstart.py
├── src/ytcmodle/
│   ├── data/          # ccxt / http / ws
│   ├── time_ctx/      # 时段、日历、周期
│   ├── events/        # 新闻/事件标签接口
│   └── learning/      # YtcModle（ytc_modle.py）
└── rust/ytcmodle_core/
```

---

## 引用与许可

若本工作对您的研究有帮助，欢迎引用本仓库。许可证：MIT（见 `LICENSE`）。

---

## 免责声明

金融市场有风险，本代码仅供学习与研究，不构成投资建议。
本项目基于 MIT 协议开源，仅供学术研究与学习使用，禁止用于任何商业交易、非法金融活动等违规场景。
作者：余天赐（淮北师范大学），对任何违规使用本项目造成的后果不承担责任。
