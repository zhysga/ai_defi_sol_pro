"""辅助函数模块测试"""

import sys
import os
import pytest

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from ai_defi_sol_pro.utils.helpers import (
    validate_solana_address,
    is_valid_private_key,
    format_sol_amount,
    format_lamports,
    lamports_to_sol,
    sol_to_lamports,
    calculate_portfolio_value,
    calculate_position_weights,
    calculate_returns,
    calculate_volatility,
    calculate_max_drawdown,
    calculate_sharpe_ratio
)


def test_validate_solana_address():
    """测试Solana地址验证"""
    # 有效地址格式
    valid_address = "3iJqY2GmDZU2YQKtvM93z58TQ2cZfLzQb1V7X6K9W4Hn"
    assert validate_solana_address(valid_address) is True  # 有效格式，应该返回True
    
    # 无效地址
    invalid_address = "invalid_address"
    assert validate_solana_address(invalid_address) is False
    
    # 空地址
    assert validate_solana_address("") is False
    
    # None值
    assert validate_solana_address(None) is False
    
    # 测试地址格式但不验证有效性
    assert validate_solana_address("11111111111111111111111111111111") is True  # 有效格式，应该返回True


def test_format_sol_amount():
    """测试SOL金额格式化"""
    amount = 10.5
    formatted = format_sol_amount(amount)
    assert formatted == "10.500000000 SOL"
    
    # 自定义精度
    formatted = format_sol_amount(amount, 2)
    assert formatted == "10.50 SOL"


def test_lamports_conversion():
    """测试Lamports和SOL之间的转换"""
    # SOL to Lamports
    sol_amount = 1.5
    lamports = sol_to_lamports(sol_amount)
    assert lamports == 1500000000  # 1.5 SOL = 1,500,000,000 Lamports
    
    # Lamports to SOL
    converted_sol = lamports_to_sol(lamports)
    assert converted_sol == 1.5
    
    # 格式化测试
    formatted = format_lamports(lamports)
    assert formatted == "1.500000000 SOL"


def test_portfolio_calculations():
    """测试投资组合计算"""
    # 测试投资组合价值计算
    positions = [
        {"value": 1000.0},
        {"value": 2000.0},
        {"value": 3000.0}
    ]
    total_value = calculate_portfolio_value(positions)
    assert total_value == 6000.0
    
    # 测试持仓权重计算
    weighted_positions = calculate_position_weights(positions)
    assert weighted_positions[0]["weight"] == pytest.approx(1/6)
    assert weighted_positions[1]["weight"] == pytest.approx(2/6)
    assert weighted_positions[2]["weight"] == pytest.approx(3/6)


def test_returns_calculation():
    """测试回报率计算"""
    initial_value = 1000.0
    current_value = 1200.0
    returns = calculate_returns(current_value, initial_value)
    assert returns == 20.0  # 20% 回报率
    
    # 负回报测试
    current_value = 800.0
    returns = calculate_returns(current_value, initial_value)
    assert returns == -20.0  # -20% 回报率


def test_risk_metrics():
    """测试风险指标计算"""
    prices = [100, 110, 120, 115, 130, 125, 140]
    
    # 测试波动率计算
    volatility = calculate_volatility(prices)
    assert volatility >= 0
    
    # 测试最大回撤计算
    max_drawdown = calculate_max_drawdown(prices)
    assert max_drawdown >= 0
    
    # 测试夏普比率计算
    returns = [0.02, 0.01, -0.03, 0.05, 0.02]
    sharpe_ratio = calculate_sharpe_ratio(returns)
    assert isinstance(sharpe_ratio, float)