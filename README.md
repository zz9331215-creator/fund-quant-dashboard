# 全天候基金量化决策仪表盘

> 技术择时 × 大师价值 · 双系统协同的基金量化分析网页

项目路径：**D:\fund-quant-dashboard**（所有文件均在 D 盘）

## 功能模块

### 战术层（中短期择时）
- **估值时钟**：净值/PE 代理历史分位数 + 均值回归概率
- **情绪温度计**：净值动量 + 股债收益差 + 社交情绪代理
- **趋势风向标**：EMA 多头排列 + 板块拥挤度
- **新闻催化剂**：美债收益率、北向资金等宏观标签

### 战略层（巴菲特 / 芒格 / 段永平）
- **本分指数**：基金经理换手率与跨界追热点检测
- **护城河 & 现金流**：重仓股毛利率稳定性、现金转换
- **ROE 复利因子**：长期 ROE > 15% 占比
- **安全边际**：内在价值 proxy vs 当前净值
- **熬鹰指数**：最大回撤与平均恢复天数
- **反过来想**：质押率/坏账预警，一票否决

### 决策输出
- **Alpha 智能行动指南**：BUY_3X / HOLD / PAUSE_DCA / ROTATE / REDUCE
- **持仓重叠预警**：多基金底层相似度矩阵
- **压力测试模拟器**：流动性踩踏 / 美股回调 / 芯片暴跌

## 快速启动

### 1. 后端（Python）

```powershell
cd D:\fund-quant-dashboard\backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

后端地址：http://127.0.0.1:8000  
API 文档：http://127.0.0.1:8000/docs

### 2. 前端（Vue 3 + ECharts）

```powershell
cd D:\fund-quant-dashboard\frontend
npm install
npm run dev
```

前端地址：http://127.0.0.1:5173

### 一键启动

双击 `D:\fund-quant-dashboard\start.bat`

### Docker 部署

```powershell
cd D:\fund-quant-dashboard
docker compose up --build
```

- 前端：http://localhost:8080
- 后端 API：http://localhost:8000/docs

## 近期改进

- **后端状态指示**：页头实时显示 API 在线/离线
- **分析骨架屏**：长耗时分析时展示占位布局，减少空白等待感
- **错误重试**：分析/刷新失败时可一键重试（自动重连 502/503）
- **数据导出**：持仓 CSV、完整分析 JSON
- **板块配置 API**：`/api/portfolio/allocation` 统一前后端板块分布逻辑
- **ECharts 按需加载**：图表组件异步加载，减小首屏体积
- **分析结果缓存**：切换已分析基金秒开，后台静默刷新（30 分钟 TTL）
- **组件化重构**：`PortfolioPanel`、`PositionMetrics`、`StressTestSection` + composables
- **新闻催化剂表盘**：战术层第四联表（宏观新闻）
- **中美宏观情报面板**：Fed/NFP/CPI/PMI/LPR、短期展望、财新头条、重仓财报预约
- **重合仓位明细**：基金两两对比，列出具体重合的重仓股及各自权重
- **最近分析**：页头快速切换最近分析过的基金
- **前端测试**：`npm run test`（Vitest，覆盖粘贴解析 / 缓存 / 持仓规范化）

## 宏观情报 API

分析完成后，前端会异步加载（或使用分析结果中的缓存快照）：

- `GET /api/macro/intel?fund_code=008282&lang=zh` — 简单查询
- `POST /api/macro/intel` — 推荐，可传入持仓列表以匹配基金类型

```json
{
  "fund_code": "270042",
  "lang": "zh",
  "portfolio_funds": [{"code": "270042", "name": "...", "category": "qdii"}],
  "force_refresh": false
}
```

返回字段：`outlook`（短期偏向）、`upcoming_watch`（待公布宏观数据）、`recent_releases`、`holdings_watch`（A 股财报预约 + QDII Mag7 提醒）、`headlines`。

首次加载约 30–90 秒（并行拉取 AkShare），磁盘缓存 30 分钟。

### 宏观提醒与邮件

- **桌面提醒**：分析结果页「宏观提醒与邮件」→ 开启通知 → 非农/FOMC/Mag7 财报前 0–3 天提醒
- **Mag7 财报日历**：内置 AAPL/MSFT/NVDA 等具体日期（见 `backend/app/data/macro_calendar.json`）
- **每日摘要邮件**：在 `backend/.env` 配置 SMTP（参考 `.env.example`），面板中输入邮箱点击「发送今日摘要」

```http
GET  /api/macro/alerts?days=3&lang=zh
POST /api/macro/digest
POST /api/macro/email/send  { "to_email": "you@mail.com", "fund_code": "270042" }
```

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | FastAPI + Pandas + AkShare |
| 前端 | Vue 3 + Vite + ECharts |
| 数据 | 东方财富 / AkShare（离线时自动降级模拟） |

## 免责声明

本工具仅供学习研究，不构成投资建议。量化模型基于历史数据与假设，无法预测未来。
