"""AI策略引擎测试"""

import sys
import os
import asyncio
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from ai_defi_sol_pro.core.ai_strategy.ai_strategy_engine import (
    AIStrategyEngine, MarketData, CommunityProposal
)


async def test_ai_strategy_engine_initialization():
    """测试AI策略引擎初始化"""
    engine = AIStrategyEngine()
    assert engine is not None
    assert len(engine.agents) == 4  # 4个AI代理
    assert engine.portfolio is not None
    assert len(engine.strategy_history) == 0


async def test_generate_strategy():
    """测试生成策略"""
    engine = AIStrategyEngine()
    
    # 创建模拟市场数据
    market_data = MarketData(
        timestamp=datetime.now(),
        price=1850.0,
        volume=1000000,
        market_cap=185000000,
        sentiment_score=0.3,  # 略微看涨
        volatility=0.15,
        trend_direction="bullish"
    )
    
    # 创建模拟社区提案
    community_proposals = [
        CommunityProposal(
            proposal_id="PROP_001",
            proposer="CommunityMember1",
            strategy_description="增加DeFi代币配置，特别是DEX代币",
            expected_return=0.25,
            risk_level="medium",
            community_support=0.75,
            trust_score=0.8
        )
    ]
    
    # 生成策略
    strategy = await engine.generate_strategy(market_data, community_proposals)
    
    # 验证策略
    assert strategy is not None
    assert strategy.action in ["buy", "sell", "hold"]
    assert 0 <= strategy.confidence <= 1
    assert 0 <= strategy.target_allocation <= 1
    assert isinstance(strategy.reasoning, str)
    assert isinstance(strategy.risk_score, float)
    
    # 验证策略历史记录
    assert len(engine.strategy_history) == 1


async def test_get_portfolio_status():
    """测试获取投资组合状态"""
    engine = AIStrategyEngine()
    
    # 获取投资组合状态
    portfolio_status = engine.get_portfolio_status()
    
    # 验证投资组合状态
    assert portfolio_status is not None
    assert "portfolio" in portfolio_status
    assert "total_value" in portfolio_status
    assert "performance" in portfolio_status
    assert isinstance(portfolio_status["total_value"], float)
    assert isinstance(portfolio_status["performance"], dict)


async def test_performance_calculation():
    """测试性能计算"""
    engine = AIStrategyEngine()
    
    # 获取性能指标
    performance = engine._calculate_performance()
    
    # 验证性能指标
    assert "total_return" in performance
    assert "sharpe_ratio" in performance
    assert "max_drawdown" in performance
    assert "win_rate" in performance
    
    assert isinstance(performance["total_return"], float)
    assert isinstance(performance["sharpe_ratio"], float)
    assert isinstance(performance["max_drawdown"], float)
    assert isinstance(performance["win_rate"], float)


if __name__ == "__main__":
    # 运行测试
    asyncio.run(test_ai_strategy_engine_initialization())
    asyncio.run(test_generate_strategy())
    asyncio.run(test_get_portfolio_status())
    asyncio.run(test_performance_calculation())
    print("✅ 所有AI策略引擎测试通过！")
