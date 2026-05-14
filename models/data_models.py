"""
数据模型定义 - 适配Sol链的Python数据结构
"""

from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum


class StrategyType(Enum):
    """策略类型枚举"""
    MARKET_MAKING = "market_making"
    ARBITRAGE = "arbitrage"
    TREND_FOLLOWING = "trend_following"
    CONTRARIAN = "contrarian"
    AI_STRATEGY = "ai_strategy"


class RiskLevel(Enum):
    """风险等级枚举"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class MarketStatus(Enum):
    """市场状态枚举"""
    OPEN = "open"
    CLOSED = "closed"
    SETTLED = "settled"
    DISPUTED = "disputed"


@dataclass
class StrategyParameter:
    """策略参数数据结构"""
    name: str
    value: Any
    data_type: str
    description: Optional[str] = None


@dataclass
class AIStrategy:
    """AI策略数据结构"""
    strategy_id: str
    strategy_type: StrategyType
    name: str
    description: str
    parameters: List[StrategyParameter]
    risk_level: RiskLevel
    creator: str
    performance_score: Optional[float] = None
    risk_score: Optional[float] = None
    status: str = "active"
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class PredictionMarket:
    """预测市场数据结构"""
    market_id: str
    title: str
    description: str
    outcomes: List[str]
    end_time: datetime
    creator: str
    settlement_time: Optional[datetime] = None
    final_outcome: Optional[str] = None
    final_outcome_index: Optional[int] = None
    status: MarketStatus = MarketStatus.OPEN
    liquidity: float = 0.0
    trading_volume: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class MarketTrade:
    """市场交易数据结构"""
    trade_id: str
    market_id: str
    trader: str
    outcome: str
    outcome_index: int
    amount: float
    price: float
    trade_type: str  # "buy" or "sell"
    trade_time: datetime = field(default_factory=datetime.now)


@dataclass
class PortfolioPosition:
    """投资组合持仓数据结构"""
    position_id: str
    asset: str
    amount: float
    price: float
    value: float
    weight: float
    risk_score: float
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class Portfolio:
    """投资组合数据结构"""
    portfolio_id: str
    name: str
    description: str
    positions: List[PortfolioPosition]
    total_value: float
    daily_return: float
    total_return: float
    volatility: float
    sharpe_ratio: float
    max_drawdown: float
    creator: str
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class RiskScore:
    """风险评分数据结构"""
    score_id: str
    portfolio_id: str
    total_risk_score: float
    risk_breakdown: Dict[str, float]
    risk_level: RiskLevel
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class RiskAlert:
    """风险警报数据结构"""
    alert_id: str
    portfolio_id: str
    risk_type: str
    risk_level: RiskLevel
    message: str
    asset: Optional[str] = None
    resolved: bool = False
    resolution_time: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class SolanaTransaction:
    """Solana交易数据结构"""
    transaction_id: str
    from_address: str
    to_address: str
    amount: float
    token: str
    status: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class SolanaAccount:
    """Solana账户数据结构"""
    address: str
    balance: float
    token_accounts: List[Dict[str, Any]]
    transaction_count: int
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class MarketData:
    """市场数据数据结构"""
    asset: str
    price: float
    volume: float
    market_cap: float
    change_24h: float
    high_24h: float
    low_24h: float
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class AIPrediction:
    """AI预测数据结构"""
    prediction_id: str
    market_id: str
    prediction: Dict[str, float]
    confidence: float
    model: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ProgramState:
    """程序状态数据结构"""
    name: str
    description: str
    admin: str
    created_at: datetime
    updated_at: datetime


@dataclass
class Trader:
    """交易者数据结构"""
    pubkey: str
    total_trades: int
    total_volume: float
    created_at: datetime
    updated_at: datetime


# 数据结构映射关系
# Python -> Rust
# 用于与Solana智能合约交互的数据结构映射

PYTHON_RUST_MAPPING = {
    # 基础类型映射
    int: "i64",
    float: "f64",
    str: "string",
    bool: "bool",
    list: "Vec",
    dict: "HashMap",
    datetime: "i64",  # 转换为Unix时间戳
    
    # 枚举类型映射
    StrategyType: "string",
    RiskLevel: "u8",
    MarketStatus: "string",
    
    # 数据类映射
    StrategyParameter: "StrategyParameter",
    AIStrategy: "AIStrategy",
    PredictionMarket: "PredictionMarket",
    MarketTrade: "MarketTrade",
    PortfolioPosition: "PortfolioPosition",
    Portfolio: "Portfolio",
    RiskScore: "RiskScore",
    RiskAlert: "RiskAlert",
    SolanaTransaction: "Transaction",
    SolanaAccount: "Account",
    MarketData: "MarketData",
    AIPrediction: "AIPrediction",
    ProgramState: "ProgramState",
    Trader: "Trader",
}


def convert_python_to_rust(data: Any) -> Any:
    """将Python数据转换为Rust数据格式
    
    Args:
        data: Python数据
        
    Returns:
        Rust数据格式
    """
    if isinstance(data, datetime):
        return data.timestamp()
    elif isinstance(data, Enum):
        if isinstance(data, RiskLevel):
            return {
                RiskLevel.LOW: 0,
                RiskLevel.MEDIUM: 1,
                RiskLevel.HIGH: 2,
                RiskLevel.CRITICAL: 3
            }[data]
        return data.value
    elif isinstance(data, list):
        return [convert_python_to_rust(item) for item in data]
    elif isinstance(data, dict):
        return {key: convert_python_to_rust(value) for key, value in data.items()}
    elif hasattr(data, "__dataclass_fields__"):
        # 数据类转换
        rust_data = {}
        for field_name, field in data.__dataclass_fields__.items():
            value = getattr(data, field_name)
            rust_data[field_name] = convert_python_to_rust(value)
        return rust_data
    else:
        return data


def convert_rust_to_python(data: Any, python_type: Any) -> Any:
    """将Rust数据转换为Python数据格式
    
    Args:
        data: Rust数据
        python_type: 目标Python类型
        
    Returns:
        Python数据格式
    """
    if python_type == datetime:
        return datetime.fromtimestamp(data)
    elif isinstance(python_type, type) and issubclass(python_type, Enum):
        return python_type(data)
    elif python_type == list:
        return [convert_rust_to_python(item, Any) for item in data]
    elif python_type == dict:
        return {key: convert_rust_to_python(value, Any) for key, value in data.items()}
    elif hasattr(python_type, "__dataclass_fields__"):
        # 数据类转换
        python_data = {}
        for field_name, field in python_type.__dataclass_fields__.items():
            if field_name in data:
                field_type = field.type
                python_data[field_name] = convert_rust_to_python(data[field_name], field_type)
        return python_type(**python_data)
    else:
        return data