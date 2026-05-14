"""测试配置文件"""

import sys
from pathlib import Path

import pytest
from solders.pubkey import Pubkey

_project_root = None
for _p in Path(__file__).resolve().parents:
    if (_p / "ai_defi_sol_pro").exists():
        _project_root = _p
        break
if _project_root and str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))


@pytest.fixture
def mock_admin():
    """模拟管理员地址"""
    return "3B7BjJ1x1G4C8Y8h6K3L9M7N2O1P5Q0R6S4T2U0V8W2X6Y4Z8"


@pytest.fixture
def mock_trader():
    """模拟交易者地址"""
    return "4C8Dk2x3G5E9Z9i7L4M8N3O2P6Q1R7S5T3U1V9W3X7Y5Z9"


@pytest.fixture
def mock_program_id():
    """模拟程序ID"""
    return "AIDeFiSol1234567890abcdefghijklmnopqrstuvwxyzABCDE"


@pytest.fixture
def mock_strategy_params():
    """模拟策略参数"""
    return {
        "risk_level": "medium",
        "timeframe": "7d",
        "max_position_size": "0.2"
    }


@pytest.fixture
def mock_market_params():
    """模拟市场参数"""
    return {
        "title": "Solana价格会突破200美元吗？",
        "description": "预测未来7天内Solana价格是否会突破200美元",
        "outcomes": ["是", "否"],
        "end_time": 1733942400  # 示例结束时间
    }
