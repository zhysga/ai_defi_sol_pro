import asyncio
import logging
import sys
import os
from datetime import datetime
import random

# 添加项目根目录的父级目录到 python path，以便可以作为 ai_defi_sol_pro 包导入
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from ai_defi_sol_pro.core.social.community_agent import CommunityAgent
from ai_defi_sol_pro.blockchain.solana.jupiter_swap_service import JupiterSwapService
from ai_defi_sol_pro.config.config import config

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def get_real_market_data():
    """获取真实市场数据（目前主要获取价格）"""
    jupiter = JupiterSwapService()
    
    # SOL mint address
    SOL_MINT = "So11111111111111111111111111111111111111112"
    # USDC mint address
    USDC_MINT = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
    
    price = 0
    try:
        # 获取 1 SOL 的 USDC 报价
        quote = await jupiter.get_quote(
            input_mint=SOL_MINT,
            output_mint=USDC_MINT,
            amount=1000000000 # 1 SOL (lamports)
        )
        if quote:
            price = int(quote.get("outAmount", 0)) / 1000000
            logger.info(f"✅ 获取到当前 SOL 价格: ${price}")
        else:
            logger.warning("⚠️ 无法获取 Jupiter 报价，使用模拟价格")
            price = 145.50 # fallback
            
    except Exception as e:
        logger.error(f"获取价格失败: {e}")
        price = 145.50
    finally:
        await jupiter.close()

    # 模拟其他数据 (在没有接入 CoinGecko API 之前)
    return {
        "price": price,
        "change_24h": round(random.uniform(-5.0, 5.0), 2),
        "volume_24h": f"{random.randint(1, 3)}B",
        "sentiment": random.randint(40, 80),
        "trend": "Bullish" if random.random() > 0.4 else "Neutral"
    }

async def main():
    logger.info("🚀 启动 AI 社交营销 Agent...")
    
    agent = CommunityAgent()
    
    # 1. 获取数据
    market_data = await get_real_market_data()
    
    # 2. 生成并发布 (默认 Dry Run 模式，防止误发)
    # 用户可以在 .env 中配置好 Key 之后，将 dry_run 改为 False
    logger.info("📊 市场数据准备就绪，请求 AI 生成内容...")
    
    # 强制 Dry Run，除非用户明确想发
    # 我们可以通过命令行参数控制，这里默认 True 以展示效果
    await agent.post_market_update(market_data, dry_run=True)
    
    logger.info("✅ 任务完成")

if __name__ == "__main__":
    asyncio.run(main())
