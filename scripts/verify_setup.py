import sys
import os
import asyncio
import logging
from pathlib import Path

# 添加项目根目录的父目录到 sys.path，以便可以解析 ai_defi_sol_pro 包
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root.parent))

from ai_defi_sol_pro.config.config import config
from ai_defi_sol_pro.blockchain.solana.solana_client import SolanaClient
from ai_defi_sol_pro.blockchain.solana.jupiter_swap_service import JupiterSwapService

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def verify_environment():
    logger.info("🔍 开始环境验证...")
    
    # 1. 检查环境变量加载
    env_file = Path(project_root) / ".env"
    if env_file.exists():
        logger.info(f"✅ 发现 .env 文件: {env_file}")
    else:
        logger.warning(f"⚠️ 未找到 .env 文件，将使用默认配置或系统环境变量。请复制 .env.example 并重命名为 .env 进行配置。")

    # 2. 验证 Solana 连接
    rpc_url = config.SOLANA["RPC_URL"]
    logger.info(f"📡 正在连接 Solana RPC: {rpc_url}")
    
    solana_client = SolanaClient()
    try:
        is_connected = await solana_client.is_connected()
        if is_connected:
            logger.info("✅ Solana RPC 连接成功!")
            # 获取当前区块高度作为进一步验证
            block_height = await solana_client.get_block_height()
            logger.info(f"🧱 当前区块高度: {block_height}")
        else:
            logger.error("❌ Solana RPC 连接失败! 请检查 RPC URL。")
    except Exception as e:
        logger.error(f"❌ Solana RPC 连接异常: {e}")

    # 3. 验证 Jupiter API
    logger.info("🪐 正在验证 Jupiter API 连接...")
    jupiter_service = JupiterSwapService()
    try:
        # 尝试获取 SOL -> USDC 的报价 (1 SOL)
        # SOL Mint: So11111111111111111111111111111111111111112
        # USDC Mint: EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v
        quote = await jupiter_service.get_quote(
            input_mint="So11111111111111111111111111111111111111112",
            output_mint="EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
            amount=1000000000  # 1 SOL
        )
        
        if quote:
            logger.info("✅ Jupiter Quote API 连接成功!")
            out_amount = int(quote.get("outAmount", 0)) / 1000000
            logger.info(f"💰 当前 1 SOL ≈ {out_amount} USDC")
        else:
            logger.warning("⚠️ Jupiter Quote API 返回空，可能因网络或参数问题。")
    except Exception as e:
        logger.error(f"❌ Jupiter API 连接异常: {e}")
    finally:
        await jupiter_service.close()
        await solana_client.close()

    # 4. 检查关键配置
    private_key = config.SOLANA.get("PRIVATE_KEY")
    if private_key:
        logger.info("✅ 已配置 Solana 私钥 (安全起见不显示)")
    else:
        logger.warning("⚠️ 未配置 Solana 私钥，将无法执行交易 (只读模式可用)")

    deepseek_key = config.AI.get("DEEPSEEK_API_KEY")
    if deepseek_key:
        logger.info("✅ 已配置 DeepSeek API Key")
    else:
        logger.warning("⚠️ 未配置 DeepSeek API Key，AI 功能将受限")

    logger.info("🏁 环境验证完成")

if __name__ == "__main__":
    asyncio.run(verify_environment())
