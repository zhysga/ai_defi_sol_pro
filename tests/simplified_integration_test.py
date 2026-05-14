"""简化版模块间集成测试"""

import sys
import os
import asyncio
from datetime import datetime, timedelta

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from ai_defi_sol_pro.config.config import config
from ai_defi_sol_pro.core.ai_strategy.ai_strategy_engine import AIStrategyEngine, MarketData
from ai_defi_sol_pro.core.prediction.prediction_market import PredictionMarketEngine, MarketType
from ai_defi_sol_pro.core.risk.risk_manager import RiskManager
from ai_defi_sol_pro.blockchain.contracts.ai_defi_contract import AIDefiContract


async def test_ai_strategy_engine():
    """测试AI策略引擎"""
    print("\n🤖 测试AI策略引擎...")
    
    # 初始化AI策略引擎
    engine = AIStrategyEngine()
    
    # 验证引擎初始化成功
    assert engine is not None
    assert len(engine.agents) == 4
    
    # 创建模拟市场数据
    market_data = MarketData(
        timestamp=datetime.now(),
        price=1850.0,
        volume=1000000,
        market_cap=185000000,
        sentiment_score=0.3,
        volatility=0.15,
        trend_direction="bullish"
    )
    
    # 生成策略
    strategy = await engine.generate_strategy(market_data)
    
    # 验证策略生成成功
    assert strategy is not None
    assert strategy.action in ["buy", "sell", "hold"]
    assert 0 <= strategy.confidence <= 1
    assert isinstance(strategy.reasoning, str)
    
    print("✅ AI策略引擎测试通过")
    return True


async def test_prediction_market():
    """测试预测市场"""
    print("\n🔮 测试预测市场...")
    
    # 初始化预测市场引擎
    engine = PredictionMarketEngine()
    
    # 验证引擎初始化成功
    assert engine is not None
    assert len(engine.markets) == 0
    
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
    
    # 验证市场创建成功
    assert market is not None
    assert market.market_id is not None
    assert market.title == "Solana价格会突破200美元吗？"
    assert market.market_type == MarketType.BINARY
    assert market.outcomes == ["是", "否"]
    assert market.status.name == "OPEN"
    
    # 执行交易
    trade = await engine.make_trade(
        trader="user456",
        market_id=market.market_id,
        outcome="是",
        amount=100.0,
        trade_type="buy"
    )
    
    # 验证交易执行成功
    assert trade is not None
    assert trade.trade_id is not None
    assert trade.market_id == market.market_id
    assert trade.trader == "user456"
    assert trade.outcome == "是"
    assert trade.amount == 100.0
    assert trade.trade_type == "buy"
    
    print("✅ 预测市场测试通过")
    return True


async def test_risk_manager():
    """测试风险管理"""
    print("\n⚠️ 测试风险管理...")
    
    # 初始化风险管理系统
    risk_manager = RiskManager(portfolio_id="portfolio_123")
    
    # 验证系统初始化成功
    assert risk_manager is not None
    assert risk_manager.portfolio_id == "portfolio_123"
    assert len(risk_manager.risk_alerts) == 0
    assert len(risk_manager.risk_history) == 0
    
    # 更新投资组合持仓
    positions = [
        {
            "asset": "SOL",
            "amount": 50,
            "price": 150.0,
            "value": 7500.0,
            "risk_score": 45.0
        },
        {
            "asset": "USDC",
            "amount": 1000,
            "price": 1.0,
            "value": 1000.0,
            "risk_score": 10.0
        },
        {
            "asset": "BTC",
            "amount": 0.5,
            "price": 30000.0,
            "value": 15000.0,
            "risk_score": 55.0
        },
        {
            "asset": "ETH",
            "amount": 5,
            "price": 2000.0,
            "value": 10000.0,
            "risk_score": 50.0
        }
    ]
    risk_manager.update_portfolio_positions(positions)
    
    # 验证持仓已更新
    assert len(risk_manager.portfolio_positions) == 4
    assert "SOL" in risk_manager.portfolio_positions
    assert "USDC" in risk_manager.portfolio_positions
    assert "BTC" in risk_manager.portfolio_positions
    assert "ETH" in risk_manager.portfolio_positions
    
    # 计算风险评分
    risk_score = risk_manager.calculate_risk_score()
    
    # 验证风险评分生成成功
    assert risk_score is not None
    assert 0 <= risk_score.total_risk_score <= 100
    assert len(risk_manager.risk_history) == 1
    
    print("✅ 风险管理测试通过")
    return True


async def test_ai_defi_contract():
    """测试AI DeFi合约"""
    print("\n📝 测试AI DeFi合约...")
    
    # 初始化合约客户端
    contract = AIDefiContract("AIDeFiSol1234567890abcdefghijklmnopqrstuvwxyzABCDE")
    
    # 验证合约客户端初始化成功
    assert contract is not None
    assert contract.program_id is not None
    
    # 初始化程序
    init_result = contract.initialize_program(
        name="AI DeFi Solana",
        description="基于AI16Z理念的智能投资和预测市场DeFi平台",
        admin="3B7BjJ1x1G4C8Y8h6K3L9M7N2O1P5Q0R6S4T2U0V8W2X6Y4Z8"
    )
    
    # 验证程序初始化成功
    assert init_result["success"] is True
    assert init_result["program_state"] is not None
    assert init_result["program_state"]["name"] == "AI DeFi Solana"
    
    # 创建AI策略
    strategy_params = [
        {"name": "risk_level", "value": "medium", "data_type": "string"},
        {"name": "timeframe", "value": "7d", "data_type": "string"},
        {"name": "max_position_size", "value": "0.2", "data_type": "float"}
    ]
    
    create_strategy_result = contract.create_ai_strategy(
        strategy_id="strategy_001",
        strategy_type="market_making",
        parameters=strategy_params,
        risk_level=2,
        creator="3B7BjJ1x1G4C8Y8h6K3L9M7N2O1P5Q0R6S4T2U0V8W2X6Y4Z8"
    )
    
    # 验证策略创建成功
    assert create_strategy_result["success"] is True
    assert "ai_strategy" in create_strategy_result
    assert create_strategy_result["ai_strategy"]["strategy_id"] == "strategy_001"
    
    print("✅ AI DeFi合约测试通过")
    return True


async def test_config_module():
    """测试配置模块"""
    print("\n⚙️ 测试配置模块...")
    
    # 验证配置模块已加载
    assert config is not None
    
    # 验证配置部分存在
    assert hasattr(config, 'SOLANA')
    assert hasattr(config, 'AI')
    assert hasattr(config, 'RISK')
    assert hasattr(config, 'LOGGING')
    assert hasattr(config, 'MARKET')
    assert hasattr(config, 'WEB')
    
    # 验证配置值类型
    assert isinstance(config.ENVIRONMENT, str)
    assert isinstance(config.SOLANA, dict)
    assert isinstance(config.AI, dict)
    assert isinstance(config.RISK, dict)
    assert isinstance(config.LOGGING, dict)
    assert isinstance(config.MARKET, dict)
    assert isinstance(config.WEB, dict)
    
    print("✅ 配置模块测试通过")
    return True


async def test_core_modules_integration():
    """测试核心模块集成"""
    print("\n🚀 测试核心模块集成...")
    
    # 初始化各个核心模块
    ai_engine = AIStrategyEngine()
    prediction_engine = PredictionMarketEngine()
    risk_manager = RiskManager(portfolio_id="portfolio_123")
    contract = AIDefiContract("AIDeFiSol1234567890abcdefghijklmnopqrstuvwxyzABCDE")
    
    # 验证所有核心模块初始化成功
    assert ai_engine is not None
    assert prediction_engine is not None
    assert risk_manager is not None
    assert contract is not None
    
    # 测试AI策略生成
    market_data = MarketData(
        timestamp=datetime.now(),
        price=1850.0,
        volume=1000000,
        market_cap=185000000,
        sentiment_score=0.3,
        volatility=0.15,
        trend_direction="bullish"
    )
    
    strategy = await ai_engine.generate_strategy(market_data)
    
    # 测试预测市场创建
    market = await prediction_engine.create_market(
        creator="user123",
        title="测试市场",
        description="测试市场描述",
        market_type=MarketType.BINARY,
        outcomes=["是", "否"],
        start_time=datetime.now(),
        end_time=datetime.now() + timedelta(days=7),
        initial_liquidity=1000.0
    )
    
    # 测试风险管理
    risk_manager.update_portfolio_positions([
        {
            "asset": "SOL",
            "amount": 50,
            "price": 150.0,
            "value": 7500.0,
            "risk_score": 45.0
        }
    ])
    
    risk_score = risk_manager.calculate_risk_score()
    
    # 验证所有操作成功
    assert strategy is not None
    assert market is not None
    assert risk_score is not None
    
    print("✅ 核心模块集成测试通过")
    return True


async def main():
    """运行所有简化版集成测试"""
    print("📋 开始简化版模块间集成测试")
    print("=" * 50)
    
    # 运行所有测试
    tests = [
        test_config_module,
        test_ai_strategy_engine,
        test_prediction_market,
        test_risk_manager,
        test_ai_defi_contract,
        test_core_modules_integration
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            result = await test()
            if result:
                passed += 1
            else:
                failed += 1
        except Exception as e:
            failed += 1
            print(f"❌ 测试失败: {test.__name__} - {e}")
    
    # 输出测试结果
    print("\n" + "=" * 50)
    print(f"📊 集成测试结果: {passed}/{len(tests)} 测试通过")
    if failed > 0:
        print(f"❌ {failed} 测试失败")
    else:
        print("✅ 所有集成测试通过")
    print("=" * 50)
    
    return passed, failed


if __name__ == "__main__":
    asyncio.run(main())
