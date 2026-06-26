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

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | FastAPI + Pandas + AkShare |
| 前端 | Vue 3 + Vite + ECharts |
| 数据 | 东方财富 / AkShare（离线时自动降级模拟） |

## 免责声明

本工具仅供学习研究，不构成投资建议。量化模型基于历史数据与假设，无法预测未来。
