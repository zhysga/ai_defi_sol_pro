"""风险管理模块测试"""

import sys
import os
import asyncio

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from ai_defi_sol_pro.core.risk.risk_manager import (
    RiskManager, RiskLevel, RiskMetric
)


async def test_risk_manager_initialization():
    """测试风险管理系统初始化"""
    risk_manager = RiskManager(portfolio_id="portfolio_123")
    assert risk_manager is not None
    assert risk_manager.portfolio_id == "portfolio_123"
    assert len(risk_manager.risk_alerts) == 0
    assert len(risk_manager.risk_history) == 0
    assert risk_manager.risk_thresholds is not None
    assert len(risk_manager.risk_thresholds) > 0
    assert risk_manager.auto_stop_enabled is True


async def test_update_portfolio_positions():
    """测试更新投资组合持仓"""
    risk_manager = RiskManager(portfolio_id="portfolio_123")
    
    # 模拟持仓数据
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
    
    # 更新持仓
    risk_manager.update_portfolio_positions(positions)
    
    # 验证持仓已更新
    assert len(risk_manager.portfolio_positions) == 4
    assert "SOL" in risk_manager.portfolio_positions
    assert "USDC" in risk_manager.portfolio_positions
    assert "BTC" in risk_manager.portfolio_positions
    assert "ETH" in risk_manager.portfolio_positions
    
    # 验证持仓权重计算
    sol_position = risk_manager.portfolio_positions["SOL"]
    assert sol_position.weight > 0
    assert sol_position.value == 7500.0
    
    btc_position = risk_manager.portfolio_positions["BTC"]
    assert btc_position.weight > 0
    assert btc_position.value == 15000.0
    
    # 验证BTC权重大于SOL权重，因为BTC价值更高
    assert btc_position.weight > sol_position.weight


async def test_calculate_risk_score():
    """测试计算风险评分"""
    risk_manager = RiskManager(portfolio_id="portfolio_123")
    
    # 先更新持仓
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
        }
    ]
    risk_manager.update_portfolio_positions(positions)
    
    # 计算风险评分
    risk_score = risk_manager.calculate_risk_score()
    
    # 验证风险评分
    assert risk_score is not None
    assert 0 <= risk_score.total_risk_score <= 100
    assert isinstance(risk_score.risk_level, RiskLevel)
    assert len(risk_score.risk_breakdown) > 0
    
    # 验证风险历史记录
    assert len(risk_manager.risk_history) == 1
    
    # 验证风险警报是否生成
    # 注意：风险评分是随机生成的，所以不一定会生成警报
    # 这里只验证方法不会抛出异常


async def test_risk_alerts():
    """测试风险警报功能"""
    risk_manager = RiskManager(portfolio_id="portfolio_123")
    
    # 更新持仓
    positions = [
        {
            "asset": "SOL",
            "amount": 500,
            "price": 150.0,
            "value": 75000.0,
            "risk_score": 85.0  # 高风险资产
        },
        {
            "asset": "BTC",
            "amount": 5,
            "price": 30000.0,
            "value": 150000.0,
            "risk_score": 75.0  # 高风险资产
        }
    ]
    risk_manager.update_portfolio_positions(positions)
    
    # 计算多次风险评分，增加生成警报的概率
    for _ in range(5):
        risk_manager.calculate_risk_score()
    
    # 获取所有警报
    all_alerts = risk_manager.get_alerts()
    assert isinstance(all_alerts, list)
    
    # 获取高风险警报
    high_risk_alerts = risk_manager.get_alerts(risk_level=RiskLevel.HIGH)
    assert isinstance(high_risk_alerts, list)
    
    # 获取未解决警报
    unresolved_alerts = risk_manager.get_alerts(resolved=False)
    assert isinstance(unresolved_alerts, list)
    
    # 如果有未解决警报，尝试解决第一个
    if unresolved_alerts:
        alert_id = unresolved_alerts[0].alert_id
        resolved_alert = risk_manager.resolve_alert(alert_id)
        assert resolved_alert is not None
        assert resolved_alert.resolved is True
        assert resolved_alert.resolution_time is not None


async def test_emergency_stop():
    """测试紧急停止功能"""
    risk_manager = RiskManager(portfolio_id="portfolio_123")
    
    # 执行紧急停止
    result = risk_manager.emergency_stop()
    
    # 验证结果
    assert result is not None
    assert result["success"] is True
    assert "message" in result
    assert result["portfolio_id"] == "portfolio_123"


async def test_generate_risk_report():
    """测试生成风险报告"""
    risk_manager = RiskManager(portfolio_id="portfolio_123")
    
    # 更新持仓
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
        }
    ]
    risk_manager.update_portfolio_positions(positions)
    
    # 生成风险报告
    risk_report = risk_manager.generate_risk_report()
    
    # 验证报告内容
    assert risk_report is not None
    assert risk_report["portfolio_id"] == "portfolio_123"
    assert "timestamp" in risk_report
    assert "risk_score" in risk_report
    assert "portfolio_metrics" in risk_report
    assert "portfolio_composition" in risk_report
    assert "active_alerts" in risk_report
    assert "risk_thresholds" in risk_report
    
    # 验证投资组合指标
    assert "total_value" in risk_report["portfolio_metrics"]
    assert "daily_return" in risk_report["portfolio_metrics"]
    assert "total_return" in risk_report["portfolio_metrics"]
    assert "volatility" in risk_report["portfolio_metrics"]
    assert "max_drawdown" in risk_report["portfolio_metrics"]
    assert "sharpe_ratio" in risk_report["portfolio_metrics"]


async def test_get_portfolio_metrics():
    """测试获取投资组合指标"""
    risk_manager = RiskManager(portfolio_id="portfolio_123")
    
    # 获取投资组合指标
    metrics = risk_manager.get_portfolio_metrics()
    
    # 验证指标
    assert metrics is not None
    assert hasattr(metrics, "total_value")
    assert hasattr(metrics, "daily_return")
    assert hasattr(metrics, "total_return")
    assert hasattr(metrics, "volatility")
    assert hasattr(metrics, "max_drawdown")
    assert hasattr(metrics, "sharpe_ratio")
    assert hasattr(metrics, "sortino_ratio")


if __name__ == "__main__":
    # 运行测试
    asyncio.run(test_risk_manager_initialization())
    asyncio.run(test_update_portfolio_positions())
    asyncio.run(test_calculate_risk_score())
    asyncio.run(test_risk_alerts())
    asyncio.run(test_emergency_stop())
    asyncio.run(test_generate_risk_report())
    asyncio.run(test_get_portfolio_metrics())
    print("✅ 所有风险管理测试通过！")