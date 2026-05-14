"""
配置文件 - 集中管理AI DeFi Solana平台的所有配置项
"""

import os
from typing import Dict, Any
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()


class Config:
    """配置类"""
    
    def __init__(self):
        """初始化配置"""
        # 环境设置
        self.ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
        
        # Solana配置
        self.SOLANA = {
            "RPC_URL": os.getenv("SOLANA_RPC_URL", "https://api.testnet.solana.com"),
            "PRIVATE_KEY": os.getenv("SOLANA_PRIVATE_KEY", ""),
            "NETWORK": os.getenv("SOLANA_NETWORK", "testnet"),
            "CONFIRMATION_LEVEL": os.getenv("SOLANA_CONFIRMATION_LEVEL", "confirmed"),
            "PROGRAM_ID": os.getenv("SOLANA_PROGRAM_ID", ""),
            "TOKEN_PROGRAM_ID": "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA",
            "ASSOCIATED_TOKEN_PROGRAM_ID": "ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL",
        }
        
        # AI配置
        self.AI = {
            "DEEPSEEK_API_KEY": os.getenv("DEEPSEEK_API_KEY", ""),
            "DEEPSEEK_BASE_URL": os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
            "DEFAULT_MODEL": os.getenv("AI_DEFAULT_MODEL", "deepseek-chat"),
            "MAX_TOKENS": int(os.getenv("AI_MAX_TOKENS", "500")),
            "TEMPERATURE": float(os.getenv("AI_TEMPERATURE", "0.7")),
        }
        
        # 风险配置
        self.RISK = {
            "MAX_PORTFOLIO_RISK": float(os.getenv("RISK_MAX_PORTFOLIO_RISK", "0.5")),
            "MAX_SINGLE_ASSET_RISK": float(os.getenv("RISK_MAX_SINGLE_ASSET_RISK", "0.2")),
            "VOLATILITY_THRESHOLD": float(os.getenv("RISK_VOLATILITY_THRESHOLD", "0.15")),
            "STOP_LOSS_PERCENTAGE": float(os.getenv("RISK_STOP_LOSS_PERCENTAGE", "0.1")),
            "TAKE_PROFIT_PERCENTAGE": float(os.getenv("RISK_TAKE_PROFIT_PERCENTAGE", "0.2")),
        }
        
        # 市场配置
        self.MARKET = {
            "UPDATE_INTERVAL": int(os.getenv("MARKET_UPDATE_INTERVAL", "60")),
            "DATA_SOURCES": ["pyth", "coingecko", "binance"],
            "BASE_ASSETS": ["SOL", "USDC", "BTC", "ETH"],
        }
        
        # Web界面配置
        self.WEB = {
            "HOST": os.getenv("WEB_HOST", "0.0.0.0"),
            "PORT": int(os.getenv("WEB_PORT", "7860")),
            "DEBUG": os.getenv("WEB_DEBUG", "true").lower() == "true",
        }
        
        # 日志配置
        self.LOGGING = {
            "LEVEL": os.getenv("LOG_LEVEL", "INFO"),
            "FILE_PATH": os.getenv("LOG_FILE_PATH", "logs/ai_defi_sol.log"),
            "MAX_FILE_SIZE": int(os.getenv("LOG_MAX_FILE_SIZE", "10485760")),  # 10MB
            "BACKUP_COUNT": int(os.getenv("LOG_BACKUP_COUNT", "5")),
        }
        
        # 数据库配置
        self.DATABASE = {
            "TYPE": os.getenv("DATABASE_TYPE", "sqlite"),
            "PATH": os.getenv("DATABASE_PATH", "data/ai_defi_sol.db"),
        }

        self.JUPITER = {
            "BASE_URL": os.getenv("JUPITER_BASE_URL", "https://quote-api.jup.ag"),
            "API_KEY": os.getenv("JUPITER_API_KEY", ""),
            "PLATFORM_FEE_BPS": int(os.getenv("JUPITER_PLATFORM_FEE_BPS", "0")),
            "FEE_ACCOUNT": os.getenv("JUPITER_FEE_ACCOUNT", ""),
        }

        # 社交媒体配置
        self.SOCIAL = {
            "TWITTER_API_KEY": os.getenv("TWITTER_API_KEY", ""),
            "TWITTER_API_SECRET": os.getenv("TWITTER_API_SECRET", ""),
            "TWITTER_ACCESS_TOKEN": os.getenv("TWITTER_ACCESS_TOKEN", ""),
            "TWITTER_ACCESS_TOKEN_SECRET": os.getenv("TWITTER_ACCESS_TOKEN_SECRET", ""),
            "TWITTER_BEARER_TOKEN": os.getenv("TWITTER_BEARER_TOKEN", ""),
        }
    
    def get(self, section: str, key: str = None) -> Any:
        """获取配置项
        
        Args:
            section: 配置部分
            key: 配置键名，可选
            
        Returns:
            配置值
        """
        section_config = getattr(self, section.upper(), {})
        if key:
            return section_config.get(key)
        return section_config
    
    def update(self, section: str, key: str, value: Any) -> None:
        """更新配置项
        
        Args:
            section: 配置部分
            key: 配置键名
            value: 配置值
        """
        section_config = getattr(self, section.upper(), {})
        section_config[key] = value
    
    def to_dict(self) -> Dict[str, Any]:
        """将配置转换为字典
        
        Returns:
            配置字典
        """
        return {
            "environment": self.ENVIRONMENT,
            "solana": self.SOLANA,
            "jupiter": self.JUPITER,
            "ai": self.AI,
            "risk": self.RISK,
            "market": self.MARKET,
            "web": self.WEB,
            "logging": self.LOGGING,
            "database": self.DATABASE,
        }


# 创建全局配置实例
config = Config()