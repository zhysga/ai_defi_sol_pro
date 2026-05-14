"""预测市场模块测试"""

import sys
import os
import asyncio
from datetime import datetime, timedelta

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from ai_defi_sol_pro.core.prediction.prediction_market import (
    PredictionMarketEngine, MarketType, MarketStatus
)


async def test_prediction_market_engine_initialization():
    """测试预测市场引擎初始化"""
    engine = PredictionMarketEngine()
    assert engine is not None
    assert len(engine.markets) == 0
    assert len(engine.trades) == 0
    assert len(engine.positions) == 0
    assert engine.ai_oracle is not None


async def test_create_market():
    """测试创建预测市场"""
    engine = PredictionMarketEngine()
    
    # 创建预测市场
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
    
    # 验证市场
    assert market is not None
    assert market.market_id is not None
    assert market.title == "Solana价格会突破200美元吗？"
    assert market.market_type == MarketType.BINARY
    assert market.outcomes == ["是", "否"]
    assert market.status == MarketStatus.OPEN
    assert market.liquidity == 1000.0
    assert market.trading_volume == 0.0
    
    # 验证市场已添加到引擎
    assert market.market_id in engine.markets
    assert engine.markets[market.market_id] == market


async def test_make_trade():
    """测试执行交易"""
    engine = PredictionMarketEngine()
    
    # 先创建市场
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
    
    # 执行交易
    trade = await engine.make_trade(
        trader="user456",
        market_id=market.market_id,
        outcome="是",
        amount=100.0,
        trade_type="buy"
    )
    
    # 验证交易
    assert trade is not None
    assert trade.trade_id is not None
    assert trade.market_id == market.market_id
    assert trade.trader == "user456"
    assert trade.outcome == "是"
    assert trade.amount == 100.0
    assert trade.trade_type == "buy"
    
    # 验证交易已添加到引擎
    assert trade.trade_id in engine.trades
    
    # 验证市场交易量已更新
    assert market.trading_volume == 100.0


async def test_close_and_settle_market():
    """测试关闭和结算市场"""
    engine = PredictionMarketEngine()
    
    # 先创建市场
    market = await engine.create_market(
        creator="user123",
        title="Solana价格会突破200美元吗？",
        description="预测未来7天内Solana价格是否会突破200美元",
        market_type=MarketType.BINARY,
        outcomes=["是", "否"],
        start_time=datetime.now(),
        end_time=datetime.now() - timedelta(days=1),  # 设置为已过期的市场
        initial_liquidity=1000.0
    )
    
    # 执行一些交易
    await engine.make_trade(
        trader="user456",
        market_id=market.market_id,
        outcome="是",
        amount=100.0,
        trade_type="buy"
    )
    
    await engine.make_trade(
        trader="user789",
        market_id=market.market_id,
        outcome="否",
        amount=150.0,
        trade_type="buy"
    )
    
    # 关闭市场
    closed_market = await engine.close_market(market.market_id)
    assert closed_market.status == MarketStatus.CLOSED
    
    # 结算市场
    settled_market = await engine.settle_market(market.market_id)
    assert settled_market.status == MarketStatus.SETTLED
    assert settled_market.final_outcome is not None
    assert settled_market.settlement_time is not None


async def test_list_markets():
    """测试列出市场"""
    engine = PredictionMarketEngine()
    
    # 创建多个市场
    for i in range(3):
        await engine.create_market(
            creator="user123",
            title=f"市场 {i+1}",
            description=f"测试市场 {i+1}",
            market_type=MarketType.BINARY,
            outcomes=["是", "否"],
            start_time=datetime.now(),
            end_time=datetime.now() + timedelta(days=7),
            initial_liquidity=500.0
        )
    
    # 列出所有市场
    all_markets = await engine.list_markets()
    assert len(all_markets) == 3
    
    # 列出开放市场
    open_markets = await engine.list_markets(status=MarketStatus.OPEN)
    assert len(open_markets) == 3
    
    # 关闭一个市场
    await engine.close_market(all_markets[0].market_id)
    
    # 再次列出开放市场
    open_markets = await engine.list_markets(status=MarketStatus.OPEN)
    assert len(open_markets) == 2
    
    # 列出已关闭市场
    closed_markets = await engine.list_markets(status=MarketStatus.CLOSED)
    assert len(closed_markets) == 1


async def test_get_position():
    """测试获取持仓"""
    engine = PredictionMarketEngine()
    
    # 创建市场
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
    
    # 执行交易
    await engine.make_trade(
        trader="user456",
        market_id=market.market_id,
        outcome="是",
        amount=100.0,
        trade_type="buy"
    )
    
    # 获取持仓
    position = await engine.get_position("user456", market.market_id)
    
    # 验证持仓
    assert position is not None
    assert position.market_id == market.market_id
    assert position.trader == "user456"
    assert position.outcomes["是"] > 0
    assert position.total_invested == 100.0


if __name__ == "__main__":
    # 运行测试
    asyncio.run(test_prediction_market_engine_initialization())
    asyncio.run(test_create_market())
    asyncio.run(test_make_trade())
    asyncio.run(test_close_and_settle_market())
    asyncio.run(test_list_markets())
    asyncio.run(test_get_position())
    print("✅ 所有预测市场测试通过！")