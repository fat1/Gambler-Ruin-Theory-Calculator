# 赌徒破产理论统一计算器

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-Stable-brightgreen.svg)

一个功能完整的赌徒破产理论分析工具，支持三种不同的计算方法：理论计算、蒙特卡洛模拟和马尔可夫链分析。

## 📋 目录

- [功能特性](#功能特性)
- [安装要求](#安装要求)
- [快速开始](#快速开始)
- [核心算法](#核心算法)
- [配置参数](#配置参数)
- [使用示例](#使用示例)
- [算法对比](#算法对比)
- [数学原理](#数学原理)
- [贡献指南](#贡献指南)
- [许可证](#许可证)

## ✨ 功能特性

### 🎯 三种计算方法
- **理论计算**：基于经典赌徒破产公式的精确计算
- **蒙特卡洛模拟**：高性能随机模拟，支持自适应精度控制
- **马尔可夫链分析**：状态转移矩阵方法，支持非整数赔率

### 🚀 高级功能
- ✅ 自动公平游戏检测
- ✅ 自适应样本大小控制
- ✅ 95%置信区间计算
- ✅ 多种赔率格式支持
- ✅ 性能优化和批处理
- ✅ 详细统计分析报告

### 📊 输出信息
- 破产概率及置信区间
- 期望破产时间
- 平均最终资金
- 计算性能指标
- 方法间对比分析

## 🛠️ 安装要求

```bash
# Python 版本要求
Python >= 3.8

# 依赖库
pip install numpy matplotlib
```

### 依赖说明
- `numpy`: 数值计算和矩阵运算
- `matplotlib`: 结果可视化（可选）
- `fractions`: 精确分数计算（内置）

## 🚀 快速开始

### 基本使用

```python
from gambler_ruin_unified import GamblerRuinCalculator

# 创建计算器实例
calculator = GamblerRuinCalculator(
    initial_capital=10000,    # 初始资金
    odds_ratio=2.5,          # 赔率 1:2.5
    bet_amount=1000,         # 每次投注金额
    num_rounds=100,          # 模拟轮次
    max_rounds_per_game=100000  # 单次游戏最大轮数
)

# 运行三种方法对比
calculator.compare_methods(win_probability=0.45)
```

### 命令行运行

```bash
python gambler_ruin_unified.py
```

### 自定义配置

修改 `main()` 函数中的参数：

```python
INITIAL_CAPITAL = 10000      # 初始资金
ODDS_RATIO = 2.5            # 赔率
BET_AMOUNT = 1000           # 投注金额
NUM_ROUNDS = 100            # 模拟轮次
MAX_ROUNDS_PER_GAME = 100000 # 最大轮数
WIN_PROBABILITY = 0.45      # 胜率
```

## 🧮 核心算法

### 1. 理论计算
基于经典赌徒破产理论公式：

```
对于正期望游戏：P(破产) = (q*b/p*a)^(N/b)
对于公平游戏：P(破产) = 1.0
```

其中：
- `p`: 胜率
- `q`: 败率 (1-p)
- `a`: 胜时净收益
- `b`: 败时净损失
- `N`: 初始资金

### 2. 蒙特卡洛模拟
- 高质量随机数生成器 (`numpy.random.default_rng`)
- 自适应样本大小控制
- 批处理优化性能
- 置信区间计算

### 3. 马尔可夫链分析
- 状态转移矩阵构建
- 吸收态概率计算
- 基础矩阵求解
- 非整数赔率支持

## ⚙️ 配置参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `initial_capital` | int | 10000 | 初始资金 |
| `odds_ratio` | float | 2.5 | 赔率（胜时获得倍数） |
| `bet_amount` | int | 1000 | 每次投注金额 |
| `num_rounds` | int | 100 | 最小模拟次数 |
| `max_rounds_per_game` | int | 100000 | 单次游戏最大轮数 |
| `win_probability` | float | 0.45 | 胜率 (0-1) |

## 📝 使用示例

### 示例 1：公平游戏
```python
calculator = GamblerRuinCalculator(
    initial_capital=10000,
    odds_ratio=2.0,  # 1:2赔率
    bet_amount=100,
    win_probability=0.5  # 50%胜率
)
# 结果：必然破产 (P = 1.0)
```

### 示例 2：正期望游戏
```python
calculator = GamblerRuinCalculator(
    initial_capital=10000,
    odds_ratio=2.5,  # 1:2.5赔率
    bet_amount=1000,
    win_probability=0.45  # 45%胜率
)
# 期望值 = 0.45×1500 - 0.55×1000 = 125 > 0
```

### 示例 3：负期望游戏
```python
calculator = GamblerRuinCalculator(
    initial_capital=10000,
    odds_ratio=1.8,  # 1:1.8赔率
    bet_amount=500,
    win_probability=0.4  # 40%胜率
)
# 期望值 < 0，高破产概率
```

## 📊 算法对比

| 方法 | 精度 | 速度 | 适用场景 |
|------|------|------|----------|
| **理论计算** | 最高 | 最快 | 标准情况，理论分析 |
| **蒙特卡洛** | 高 | 中等 | 复杂规则，实际验证 |
| **马尔可夫链** | 高 | 慢 | 状态分析，理论研究 |

## 🔬 数学原理

### 游戏公平性判定
游戏公平性通过期望值判断：
- `E[收益] = p×a - q×b`
- 当 `p×a = q×b` 时为公平游戏
- 当 `p×a > q×b` 时为正期望游戏
- 当 `p×a < q×b` 时为负期望游戏

### 破产概率公式
对于目标资金为无穷大的情况：
```
P(破产) = (q×b / p×a)^(N/b)
```

### 马尔可夫链状态转移
状态定义为资金水平，转移概率：
```
P[i][i+win_gain] = p    # 胜利转移
P[i][i-lose_loss] = q   # 失败转移
```

## 📈 输出解读

### 典型输出示例
```
=== 结果汇总 ===
方法              破产概率            计算时间(秒)
---------------------------------------------
理论计算            0.123456        N/A
蒙特卡洛            0.125000        1.234
马尔可夫链           0.124500        0.567

破产概率: 0.125000
95%置信区间: [0.115000, 0.135000] (±0.010000)
平均最终资金: 15000.00 (±5000.00)
平均破产轮数: 45.2
```

### 关键指标说明
- **破产概率**：在给定条件下破产的可能性
- **置信区间**：统计不确定性范围
- **平均最终资金**：未破产情况下的预期资金
- **平均破产轮数**：破产情况下的平均游戏轮数

## 🔧 高级用法

### 批量参数测试
```python
# 测试不同胜率下的破产概率
win_rates = [0.4, 0.45, 0.5, 0.55, 0.6]
results = []

for rate in win_rates:
    result = calculator.monte_carlo_simulation(rate)
    results.append(result['ruin_probability'])
```

### 性能优化
```python
# 高精度计算
calculator.monte_carlo_simulation(
    win_prob=0.45,
    target_precision=0.001,  # 0.1%精度
    min_simulations=10000,
    max_simulations=100000
)
```

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 开发环境设置
```bash
git clone https://github.com/yourusername/gambler-ruin-calculator.git
cd gambler-ruin-calculator
pip install -r requirements.txt
python -m pytest tests/  # 运行测试
```

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- 基于经典赌徒破产理论
- 使用 NumPy 进行高性能数值计算
- 参考了现代蒙特卡洛方法

## 📞 联系方式

- 项目链接：[https://github.com/yourusername/gambler-ruin-calculator](https://github.com/yourusername/gambler-ruin-calculator)
- 问题报告：[Issues](https://github.com/yourusername/gambler-ruin-calculator/issues)

---

**⭐ 如果这个项目对你有帮助，请给个 Star！**
