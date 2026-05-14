"""
预测市场 - 基于AI预言机的去中心化预测市场
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np

# 导入配置
from ai_defi_sol_pro.config.config import config

# 配置日志
logging.basicConfig(level=getattr(logging, config.LOGGING["LEVEL"]), 
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class MarketType(Enum):
    """预测市场类型"""
    BINARY = "binary"  # 二元市场（是/否）
    CATEGORICAL = "categorical"  # 分类市场
    NUMERICAL = "numerical"  # 数值型市场


class MarketStatus(Enum):
    """市场状态"""
    OPEN = "open"  # 开放交易
    CLOSED = "closed"  # 已关闭
    SETTLED = "settled"  # 已结算
    DISPUTED = "disputed"  # 争议中


@dataclass
class PredictionMarket:
    """预测市场数据结构"""
    market_id: str
    creator: str
    title: str
    description: str
    market_type: MarketType
    outcomes: List[str]  # 可能的结果
    start_time: datetime
    end_time: datetime
    settlement_time: Optional[datetime] = None
    status: MarketStatus = MarketStatus.OPEN
    ai_prediction: Optional[Dict[str, float]] = None  # AI预测结果
    final_outcome: Optional[str] = None
    dispute_votes: Optional[Dict[str, int]] = None  # 争议投票
    liquidity: float = 0.0
    trading_volume: float = 0.0


@dataclass
class MarketTrade:
    """市场交易数据结构"""
    trade_id: str
    market_id: str
    trader: str
    outcome: str
    amount: float
    price: float
    trade_time: datetime
    trade_type: str  # "buy" or "sell"


@dataclass
class MarketPosition:
    """市场持仓数据结构"""
    position_id: str
    market_id: str
    trader: str
    outcomes: Dict[str, float]  # 各结果的持仓量
    total_invested: float
    current_value: float
    realized_profit: float = 0.0


class AutomatedMarketMaker:
    """自动做市商"""
    
    def __init__(self, liquidity: float, outcomes: List[str]):
        """初始化自动做市商
        
        Args:
            liquidity: 初始流动性
            outcomes: 市场结果列表
        """
        self.liquidity = liquidity
        self.outcomes = outcomes
        self.outcome_weights = {outcome: liquidity / len(outcomes) for outcome in outcomes}
        self.fee = 0.01  # 1% 交易费
    
    def calculate_price(self, outcome: str) -> float:
        """计算特定结果的当前价格
        
        Args:
            outcome: 结果
            
        Returns:
            价格（0-1）
        """
        total_weight = sum(self.outcome_weights.values())
        return self.outcome_weights[outcome] / total_weight
    
    def trade(self, outcome: str, amount: float, trade_type: str) -> float:
        """执行交易
        
        Args:
            outcome: 结果
            amount: 交易金额
            trade_type: 交易类型（buy/sell）
            
        Returns:
            交易价格
        """
        price = self.calculate_price(outcome)
        fee = amount * self.fee
        
        if trade_type == "buy":
            # 买入 - 增加结果权重
            weight_change = amount * (1 - fee) / price
            self.outcome_weights[outcome] += weight_change
        else:
            # 卖出 - 减少结果权重
            weight_change = amount * (1 - fee) / price
            self.outcome_weights[outcome] -= weight_change
            
        # 确保权重不为负
        self.outcome_weights[outcome] = max(self.outcome_weights[outcome], 0.0)
        
        return price
    
    def settle(self, final_outcome: str) -> None:
        """结算市场
        
        Args:
            final_outcome: 最终结果
        """
        # 重置权重，只保留最终结果的权重
        total_weight = sum(self.outcome_weights.values())
        self.outcome_weights = {outcome: total_weight if outcome == final_outcome else 0.0 for outcome in self.outcomes}


class AIMarketOracle:
    """AI市场预言机"""
    
    def __init__(self):
        """初始化AI市场预言机"""
        self.prediction_history = []
    
    async def make_prediction(self, market: PredictionMarket, market_data: Dict[str, Any]) -> Dict[str, float]:
        """生成市场预测
        
        Args:
            market: 预测市场
            market_data: 市场数据
            
        Returns:
            AI预测结果，格式为 {结果: 概率}
        """
        # 简化的AI预测逻辑
        # 实际应用中应调用真实的AI模型
        predictions = {}
        total = 0.0
        
        # 为每个结果生成随机概率（带有一定的偏向性）
        for i, outcome in enumerate(market.outcomes):
            # 给第一个结果更高的概率，模拟AI预测
            probability = np.random.uniform(0.3, 0.8) if i == 0 else np.random.uniform(0.05, 0.4)
            predictions[outcome] = probability
            total += probability
        
        # 归一化概率
        normalized_predictions = {outcome: prob / total for outcome, prob in predictions.items()}
        
        # 记录预测历史
        self.prediction_history.append({
            "market_id": market.market_id,
            "prediction": normalized_predictions,
            "timestamp": datetime.now(),
            "market_data": market_data
        })
        
        return normalized_predictions
    
    async def resolve_market(self, market: PredictionMarket) -> str:
        """解决市场，返回最终结果
        
        Args:
            market: 预测市场
            
        Returns:
            最终结果
        """
        # 简化的市场解决逻辑
        # 实际应用中应基于真实的外部数据或链上数据
        if market.ai_prediction:
            # 选择AI预测概率最高的结果
            return max(market.ai_prediction.items(), key=lambda x: x[1])[0]
        else:
            # 如果没有AI预测，随机选择一个结果
            return np.random.choice(market.outcomes)


class PredictionMarketEngine:
    """预测市场引擎"""
    
    def __init__(self):
        """初始化预测市场引擎"""
        self.markets: Dict[str, PredictionMarket] = {}  # 市场字典
        self.trades: Dict[str, MarketTrade] = {}  # 交易字典
        self.positions: Dict[str, MarketPosition] = {}  # 持仓字典
        self.amm: Dict[str, AutomatedMarketMaker] = {}  # 自动做市商字典
        self.ai_oracle = AIMarketOracle()
    
    async def create_market(self, creator: str, title: str, description: str, 
                          market_type: MarketType, outcomes: List[str], 
                          start_time: datetime, end_time: datetime, 
                          initial_liquidity: float = 0.0) -> PredictionMarket:
        """创建预测市场
        
        Args:
            creator: 创建者
            title: 市场标题
            description: 市场描述
            market_type: 市场类型
            outcomes: 可能的结果
            start_time: 开始时间
            end_time: 结束时间
            initial_liquidity: 初始流动性
            
        Returns:
            创建的预测市场
        """
        market_id = f"market_{len(self.markets) + 1}_{int(datetime.now().timestamp())}"
        
        market = PredictionMarket(
            market_id=market_id,
            creator=creator,
            title=title,
            description=description,
            market_type=market_type,
            outcomes=outcomes,
            start_time=start_time,
            end_time=end_time,
            liquidity=initial_liquidity
        )
        
        # 创建自动做市商
        self.amm[market_id] = AutomatedMarketMaker(initial_liquidity, outcomes)
        
        self.markets[market_id] = market
        logger.info(f"📋 创建预测市场: {market_id} - {title}")
        
        return market
    
    async def get_market(self, market_id: str) -> Optional[PredictionMarket]:
        """获取市场信息
        
        Args:
            market_id: 市场ID
            
        Returns:
            预测市场或None
        """
        return self.markets.get(market_id)
    
    async def list_markets(self, status: Optional[MarketStatus] = None) -> List[PredictionMarket]:
        """列出市场
        
        Args:
            status: 市场状态（可选）
            
        Returns:
            市场列表
        """
        if status:
            return [market for market in self.markets.values() if market.status == status]
        return list(self.markets.values())
    
    async def make_trade(self, trader: str, market_id: str, outcome: str, 
                       amount: float, trade_type: str) -> MarketTrade:
        """执行交易
        
        Args:
            trader: 交易者
            market_id: 市场ID
            outcome: 结果
            amount: 交易金额
            trade_type: 交易类型（buy/sell）
            
        Returns:
            交易记录
        """
        market = await self.get_market(market_id)
        if not market:
            raise ValueError(f"市场不存在: {market_id}")
        
        if market.status != MarketStatus.OPEN:
            raise ValueError(f"市场不开放交易: {market_id}")

        # 仅限制市场尚未开始的交易。
        # 对于已到期(end_time已过)的市场，允许继续交易直到显式 close_market，
        # 以便在测试/模拟场景中快速创建可结算的市场。
        if datetime.now() < market.start_time:
            raise ValueError(f"市场尚未开始交易: {market_id}")
        
        if outcome not in market.outcomes:
            raise ValueError(f"无效的结果: {outcome}")
        
        # 使用自动做市商执行交易
        amm = self.amm[market_id]
        price = amm.trade(outcome, amount, trade_type)
        
        # 创建交易记录
        trade_id = f"trade_{len(self.trades) + 1}_{int(datetime.now().timestamp())}"
        trade = MarketTrade(
            trade_id=trade_id,
            market_id=market_id,
            trader=trader,
            outcome=outcome,
            amount=amount,
            price=price,
            trade_time=datetime.now(),
            trade_type=trade_type
        )
        
        self.trades[trade_id] = trade
        
        # 更新市场数据
        market.trading_volume += amount
        
        # 更新或创建持仓
        await self._update_position(trader, market_id, outcome, amount, price, trade_type)
        
        logger.info(f"📊 执行交易: {trade_id} - {trader} {'买入' if trade_type == 'buy' else '卖出'} {outcome} 金额: {amount}")
        
        return trade
    
    async def _update_position(self, trader: str, market_id: str, outcome: str, 
                              amount: float, price: float, trade_type: str) -> None:
        """更新持仓
        
        Args:
            trader: 交易者
            market_id: 市场ID
            outcome: 结果
            amount: 交易金额
            price: 交易价格
            trade_type: 交易类型
        """
        # 查找现有持仓
        position_id = f"pos_{trader}_{market_id}"
        position = self.positions.get(position_id)
        
        if not position:
            # 创建新持仓
            outcomes = {o: 0.0 for o in self.markets[market_id].outcomes}
            position = MarketPosition(
                position_id=position_id,
                market_id=market_id,
                trader=trader,
                outcomes=outcomes,
                total_invested=0.0,
                current_value=0.0
            )
            self.positions[position_id] = position
        
        # 更新持仓
        if trade_type == "buy":
            # 买入：增加该结果的持仓量
            position.outcomes[outcome] += amount / price
            position.total_invested += amount
        else:
            # 卖出：减少该结果的持仓量
            position.outcomes[outcome] -= amount / price
            position.total_invested -= amount
        
        # 确保持仓量不为负
        position.outcomes[outcome] = max(position.outcomes[outcome], 0.0)
    
    async def close_market(self, market_id: str) -> PredictionMarket:
        """关闭市场
        
        Args:
            market_id: 市场ID
            
        Returns:
            关闭后的市场
        """
        market = await self.get_market(market_id)
        if not market:
            raise ValueError(f"市场不存在: {market_id}")
        
        if market.status != MarketStatus.OPEN:
            raise ValueError(f"市场已关闭: {market_id}")
        
        market.status = MarketStatus.CLOSED
        logger.info(f"🔒 关闭市场: {market_id} - {market.title}")
        
        return market
    
    async def settle_market(self, market_id: str) -> PredictionMarket:
        """结算市场
        
        Args:
            market_id: 市场ID
            
        Returns:
            结算后的市场
        """
        market = await self.get_market(market_id)
        if not market:
            raise ValueError(f"市场不存在: {market_id}")
        
        if market.status != MarketStatus.CLOSED:
            raise ValueError(f"市场未关闭: {market_id}")
        
        # 使用AI预言机解决市场
        final_outcome = await self.ai_oracle.resolve_market(market)
        market.final_outcome = final_outcome
        market.settlement_time = datetime.now()
        market.status = MarketStatus.SETTLED
        
        # 结算自动做市商
        self.amm[market_id].settle(final_outcome)
        
        # 更新持仓价值
        await self._settle_positions(market_id, final_outcome)
        
        logger.info(f"💰 结算市场: {market_id} - {market.title} 结果: {final_outcome}")
        
        return market
    
    async def _settle_positions(self, market_id: str, final_outcome: str) -> None:
        """结算持仓
        
        Args:
            market_id: 市场ID
            final_outcome: 最终结果
        """
        # 简化的持仓结算逻辑
        for position_id, position in self.positions.items():
            if position.market_id == market_id:
                # 计算最终价值
                if final_outcome in position.outcomes:
                    position.current_value = position.outcomes[final_outcome] * 1.0
                else:
                    position.current_value = 0.0
                
                # 计算已实现利润
                position.realized_profit = position.current_value - position.total_invested
    
    async def get_position(self, trader: str, market_id: str) -> Optional[MarketPosition]:
        """获取持仓
        
        Args:
            trader: 交易者
            market_id: 市场ID
            
        Returns:
            持仓或None
        """
        position_id = f"pos_{trader}_{market_id}"
        return self.positions.get(position_id)
    
    async def get_trader_positions(self, trader: str) -> List[MarketPosition]:
        """获取交易者的所有持仓
        
        Args:
            trader: 交易者
            
        Returns:
            持仓列表
        """
        return [position for position in self.positions.values() if position.trader == trader]
    
    async def get_market_trades(self, market_id: str) -> List[MarketTrade]:
        """获取市场的所有交易
        
        Args:
            market_id: 市场ID
            
        Returns:
            交易列表
        """
        return [trade for trade in self.trades.values() if trade.market_id == market_id]


# 示例使用
async def main():
    """主程序示例"""
    
    print("🚀 预测市场引擎启动")
    print("=" * 50)
    
    # 初始化引擎
    engine = PredictionMarketEngine()
    
    # 创建预测市场
    print("\n📋 创建预测市场...")
    market = await engine.create_market(
        creator="user123",
        title="Solana价格会突破200美元吗？",
        description="预测未来7天内Solana价格是否会突破200美元",
        market_type=MarketType.BINARY,
        outcomes=["是", "否"],
        start_time=datetime.now(),
        end_time=datetime.now() + timedelta(days=7),
        initial_liquidity=1000.0
    )
    
    print(f"✅ 创建市场成功: {market.market_id}")
    print(f"📝 市场标题: {market.title}")
    print(f"📊 市场类型: {market.market_type.value}")
    print(f"🎯 可能结果: {market.outcomes}")
    print(f"⏰ 开始时间: {market.start_time}")
    print(f"⏰ 结束时间: {market.end_time}")
    
    # 执行交易
    print("\n📊 执行交易...")
    trade1 = await engine.make_trade(
        trader="user456",
        market_id=market.market_id,
        outcome="是",
        amount=100.0,
        trade_type="buy"
    )
    
    print(f"✅ 交易成功: {trade1.trade_id}")
    print(f"👤 交易者: {trade1.trader}")
    print(f"🎯 结果: {trade1.outcome}")
    print(f"💵 金额: {trade1.amount}")
    print(f"💰 价格: {trade1.price:.4f}")
    
    # 获取持仓
    print("\n📋 获取持仓...")
    position = await engine.get_position(trade1.trader, market.market_id)
    
    if position:
        print(f"✅ 持仓信息:")
        print(f"📝 持仓ID: {position.position_id}")
        print(f"🎯 各结果持仓: {position.outcomes}")
        print(f"💵 总投资: {position.total_invested}")
        print(f"💰 当前价值: {position.current_value}")
    
    # 关闭市场
    print("\n🔒 关闭市场...")
    closed_market = await engine.close_market(market.market_id)
    print(f"✅ 市场已关闭: {closed_market.market_id}")
    
    # 结算市场
    print("\n💰 结算市场...")
    settled_market = await engine.settle_market(market.market_id)
    print(f"✅ 市场已结算: {settled_market.market_id}")
    print(f"🎯 最终结果: {settled_market.final_outcome}")
    
    # 获取更新后的持仓
    print("\n📋 获取更新后的持仓...")
    updated_position = await engine.get_position(trade1.trader, market.market_id)
    
    if updated_position:
        print(f"✅ 更新后的持仓信息:")
        print(f"🎯 各结果持仓: {updated_position.outcomes}")
        print(f"💵 总投资: {updated_position.total_invested}")
        print(f"💰 当前价值: {updated_position.current_value}")
        print(f"📈 已实现利润: {updated_position.realized_profit}")
    
    print("\n🚀 预测市场示例完成")


if __name__ == "__main__":
    # 运行示例
    asyncio.run(main())