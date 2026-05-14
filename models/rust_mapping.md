# Python数据结构与Rust合约数据模型映射关系

## 概述

本文档描述了AI DeFi Solana平台中Python数据结构与Solana智能合约Rust数据模型之间的映射关系。这种映射关系确保了Python应用程序能够与Solana智能合约进行无缝交互。

## 基础类型映射

| Python类型 | Rust类型 | 转换说明 |
|------------|----------|----------|
| `int` | `i64` | Python整数转换为Rust 64位整数 |
| `float` | `f64` | Python浮点数转换为Rust 64位浮点数 |
| `str` | `string` | Python字符串转换为Rust字符串 |
| `bool` | `bool` | Python布尔值直接映射到Rust布尔值 |
| `list` | `Vec<T>` | Python列表转换为Rust向量，T为元素类型 |
| `dict` | `HashMap<K, V>` | Python字典转换为Rust哈希映射，K为键类型，V为值类型 |
| `datetime` | `i64` | Python日期时间转换为Unix时间戳（秒） |
| `Enum` | 自定义 | 根据枚举类型不同，转换为字符串或整数 |

## 枚举类型映射

| Python枚举 | Rust类型 | 映射值 |
|------------|----------|--------|
| `StrategyType` | `string` | "market_making", "arbitrage", "trend_following", "contrarian", "ai_strategy" |
| `RiskLevel` | `u8` | 0=LOW, 1=MEDIUM, 2=HIGH, 3=CRITICAL |
| `MarketStatus` | `string` | "open", "closed", "settled", "disputed" |

## 数据类映射

### 1. StrategyParameter（策略参数）

| Python字段 | Rust字段 | 类型 | 说明 |
|------------|----------|------|------|
| `name` | `name` | `string` | 参数名称 |
| `value` | `value` | `string` | 参数值，转换为字符串存储 |
| `data_type` | `data_type` | `string` | 参数数据类型 |
| `description` | 不适用 | - | Rust中不存储描述 |

### 2. AIStrategy（AI策略）

| Python字段 | Rust字段 | 类型 | 说明 |
|------------|----------|------|------|
| `strategy_id` | `strategy_id` | `string` | 策略ID |
| `strategy_type` | `strategy_type` | `string` | 策略类型 |
| `name` | 不适用 | - | Rust中不存储策略名称 |
| `description` | 不适用 | - | Rust中不存储策略描述 |
| `parameters` | `parameters` | `Vec<StrategyParameter>` | 策略参数列表 |
| `risk_level` | `risk_level` | `u8` | 风险等级 |
| `creator` | `creator` | `Pubkey` | 策略创建者 |
| `performance_score` | `performance_score` | `Option<u8>` | 性能评分 |
| `risk_score` | `risk_score` | `Option<u8>` | 风险评分 |
| `status` | `status` | `string` | 策略状态 |
| `created_at` | `created_at` | `i64` | 创建时间（Unix时间戳） |
| `updated_at` | `updated_at` | `i64` | 更新时间（Unix时间戳） |

### 3. PredictionMarket（预测市场）

| Python字段 | Rust字段 | 类型 | 说明 |
|------------|----------|------|------|
| `market_id` | `market_id` | `string` | 市场ID |
| `title` | `title` | `string` | 市场标题 |
| `description` | `description` | `string` | 市场描述 |
| `outcomes` | `outcomes` | `Vec<string>` | 可能结果列表 |
| `end_time` | `end_time` | `i64` | 结束时间（Unix时间戳） |
| `settlement_time` | `settlement_time` | `Option<i64>` | 结算时间（Unix时间戳） |
| `final_outcome` | 不适用 | - | Rust中存储结果索引 |
| `final_outcome_index` | `final_outcome_index` | `Option<u8>` | 最终结果索引 |
| `creator` | `creator` | `Pubkey` | 市场创建者 |
| `status` | `status` | `string` | 市场状态 |
| `liquidity` | `liquidity` | `u64` | 流动性（lamports） |
| `trading_volume` | `trading_volume` | `u64` | 交易量（lamports） |
| `created_at` | `created_at` | `i64` | 创建时间（Unix时间戳） |

### 4. MarketTrade（市场交易）

| Python字段 | Rust字段 | 类型 | 说明 |
|------------|----------|------|------|
| `trade_id` | 不适用 | - | Rust中使用交易签名作为唯一标识 |
| `market_id` | `market_id` | `string` | 市场ID |
| `trader` | `trader` | `Pubkey` | 交易者地址 |
| `outcome` | 不适用 | - | Rust中存储结果索引 |
| `outcome_index` | `outcome_index` | `u8` | 结果索引 |
| `amount` | `amount` | `u64` | 交易金额（lamports） |
| `price` | `price` | `f64` | 交易价格 |
| `trade_type` | `trade_type` | `string` | 交易类型（buy/sell） |
| `trade_time` | `trade_time` | `i64` | 交易时间（Unix时间戳） |

### 5. PortfolioPosition（投资组合持仓）

| Python字段 | Rust字段 | 类型 | 说明 |
|------------|----------|------|------|
| `position_id` | 不适用 | - | Rust中不使用单独的持仓ID |
| `asset` | `asset` | `Pubkey` | 资产地址 |
| `amount` | `amount` | `u64` | 资产数量 |
| `price` | `price` | `f64` | 持仓价格 |
| `value` | `value` | `f64` | 持仓价值 |
| `weight` | `weight` | `f64` | 持仓权重 |
| `risk_score` | `risk_score` | `f64` | 风险评分 |
| `created_at` | `created_at` | `i64` | 创建时间（Unix时间戳） |
| `updated_at` | `updated_at` | `i64` | 更新时间（Unix时间戳） |

### 6. RiskScore（风险评分）

| Python字段 | Rust字段 | 类型 | 说明 |
|------------|----------|------|------|
| `score_id` | 不适用 | - | Rust中不使用单独的评分ID |
| `portfolio_id` | `portfolio_id` | `string` | 投资组合ID |
| `total_risk_score` | `total_risk_score` | `f64` | 总风险评分 |
| `risk_breakdown` | `risk_breakdown` | `HashMap<string, f64>` | 风险细分 |
| `risk_level` | `risk_level` | `u8` | 风险等级 |
| `timestamp` | `timestamp` | `i64` | 评分时间（Unix时间戳） |

### 7. ProgramState（程序状态）

| Python字段 | Rust字段 | 类型 | 说明 |
|------------|----------|------|------|
| `name` | `name` | `string` | 程序名称 |
| `description` | `description` | `string` | 程序描述 |
| `admin` | `admin` | `Pubkey` | 管理员地址 |
| `created_at` | `created_at` | `i64` | 创建时间（Unix时间戳） |
| `updated_at` | `updated_at` | `i64` | 更新时间（Unix时间戳） |

### 8. Trader（交易者）

| Python字段 | Rust字段 | 类型 | 说明 |
|------------|----------|------|------|
| `pubkey` | `pubkey` | `Pubkey` | 交易者地址 |
| `total_trades` | `total_trades` | `u64` | 总交易次数 |
| `total_volume` | `total_volume` | `u64` | 总交易量（lamports） |
| `created_at` | `created_at` | `i64` | 创建时间（Unix时间戳） |
| `updated_at` | `updated_at` | `i64` | 更新时间（Unix时间戳） |

## 数据转换示例

### Python到Rust的数据转换

```python
from models.data_models import convert_python_to_rust, AIStrategy, StrategyType, RiskLevel

# 创建Python数据结构
strategy = AIStrategy(
    strategy_id="strategy_001",
    strategy_type=StrategyType.AI_STRATEGY,
    name="AI策略1",
    description="这是一个AI驱动的交易策略",
    parameters=[],
    risk_level=RiskLevel.MEDIUM,
    creator="user123"
)

# 转换为Rust数据格式
rust_data = convert_python_to_rust(strategy)
print(rust_data)
# 输出:
# {
#     'strategy_id': 'strategy_001',
#     'strategy_type': 'ai_strategy',
#     'parameters': [],
#     'risk_level': 1,
#     'creator': 'user123',
#     'performance_score': None,
#     'risk_score': None,
#     'status': 'active',
#     'created_at': 1700000000,
#     'updated_at': 1700000000
# }
```

### Rust到Python的数据转换

```python
from models.data_models import convert_rust_to_python, AIStrategy

# Rust数据（从合约获取）
rust_data = {
    'strategy_id': 'strategy_001',
    'strategy_type': 'ai_strategy',
    'parameters': [],
    'risk_level': 1,
    'creator': 'user123',
    'performance_score': 85,
    'risk_score': 45,
    'status': 'active',
    'created_at': 1700000000,
    'updated_at': 1700000000
}

# 转换为Python数据结构
python_strategy = convert_rust_to_python(rust_data, AIStrategy)
print(python_strategy)
# 输出AIStrategy对象
```

## 智能合约交互

在与Solana智能合约交互时，需要使用Borsh或其他序列化库来序列化和反序列化数据。以下是交互流程：

1. **调用合约指令**：
   - 在Python中创建指令数据结构
   - 转换为Rust兼容格式
   - 使用Borsh序列化
   - 发送交易到Solana网络

2. **读取合约数据**：
   - 从Solana网络获取合约账户数据
   - 使用Borsh反序列化
   - 转换为Python数据结构

## 最佳实践

1. **使用类型注解**：在Python代码中使用类型注解，便于类型检查和转换
2. **验证数据完整性**：在转换前后验证数据完整性
3. **处理空值**：注意Rust中的Option类型，在Python中使用None
4. **测试转换逻辑**：编写单元测试验证数据转换的正确性
5. **文档化映射关系**：保持映射关系文档的更新

## 工具函数

AI DeFi Solana平台提供了两个核心工具函数来处理数据转换：

- `convert_python_to_rust(data: Any) -> Any`：将Python数据转换为Rust兼容格式
- `convert_rust_to_python(data: Any, python_type: Any) -> Any`：将Rust数据转换为Python对象

这些函数位于`models/data_models.py`文件中，可以直接导入使用。

## 结论

本映射关系文档确保了Python应用程序与Solana智能合约之间的无缝数据交互。通过遵循这些映射规则，开发者可以轻松构建跨语言的DeFi应用程序，充分利用Python