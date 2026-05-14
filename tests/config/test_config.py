"""配置模块测试"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from ai_defi_sol_pro.config.config import config


def test_config_loading():
    """测试配置加载"""
    assert config is not None
    assert hasattr(config, 'SOLANA')
    assert hasattr(config, 'AI')
    assert hasattr(config, 'RISK')
    assert hasattr(config, 'LOGGING')


def test_solana_config():
    """测试Solana配置"""
    assert config.SOLANA is not None
    assert isinstance(config.SOLANA, dict)
    assert 'RPC_URL' in config.SOLANA
    assert 'NETWORK' in config.SOLANA
    assert 'CONFIRMATION_LEVEL' in config.SOLANA
    assert 'PROGRAM_ID' in config.SOLANA
    assert 'TOKEN_PROGRAM_ID' in config.SOLANA
    assert 'ASSOCIATED_TOKEN_PROGRAM_ID' in config.SOLANA


def test_ai_config():
    """测试AI配置"""
    assert config.AI is not None
    assert isinstance(config.AI, dict)
    assert 'DEFAULT_MODEL' in config.AI
    assert 'TEMPERATURE' in config.AI
    assert 'MAX_TOKENS' in config.AI
    assert 'DEEPSEEK_API_KEY' in config.AI
    assert 'DEEPSEEK_BASE_URL' in config.AI


def test_risk_config():
    """测试风险配置"""
    assert config.RISK is not None
    assert isinstance(config.RISK, dict)
    assert 'MAX_PORTFOLIO_RISK' in config.RISK
    assert 'MAX_SINGLE_ASSET_RISK' in config.RISK
    assert 'VOLATILITY_THRESHOLD' in config.RISK
    assert 'STOP_LOSS_PERCENTAGE' in config.RISK
    assert 'TAKE_PROFIT_PERCENTAGE' in config.RISK


def test_logging_config():
    """测试日志配置"""
    assert config.LOGGING is not None
    assert isinstance(config.LOGGING, dict)
    assert 'LEVEL' in config.LOGGING
    assert 'FILE_PATH' in config.LOGGING
    assert 'MAX_FILE_SIZE' in config.LOGGING
    assert 'BACKUP_COUNT' in config.LOGGING
