import asyncio
import os
import json
import logging
import base58
from dotenv import load_dotenv

from solana.rpc.async_api import AsyncClient
from solana.rpc.types import TxOpts

from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.transaction import Transaction
from solders.system_program import CreateAccountParams, create_account
from solders.instruction import Instruction

# SPL Token imports
from spl.token.constants import TOKEN_PROGRAM_ID
from spl.token.instructions import (
    initialize_mint, InitializeMintParams,
    create_associated_token_account,
    mint_to, MintToParams,
    get_associated_token_address
)

import httpx
import solana.exceptions

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 强制使用 Devnet 进行测试
RPC_URL = "https://api.devnet.solana.com"

async def request_airdrop(client, pubkey, amount_sol=1.0):
    """请求空投测试币"""
    logger.info(f"正在为 {pubkey} 请求空投 {amount_sol} SOL...")
    try:
        # 1 SOL = 1,000,000,000 lamports
        lamports = int(amount_sol * 1_000_000_000)
        resp = await client.request_airdrop(pubkey, lamports)
        await client.confirm_transaction(resp.value)
        logger.info("✅ 空投成功！")
        return True
    except Exception as e:
        logger.error(f"❌ 空投失败 (可能是由于频繁请求): {e}")
        return False

async def create_spl_token():
    logger.info(f"🔗 连接到 Solana Devnet: {RPC_URL}")
    client = AsyncClient(RPC_URL)
    
    try:
        # 1. 准备钱包 (Payer)
        # 为了测试方便，我们直接生成一个新的临时钱包
        payer = Keypair()
        logger.info(f"🔑 生成临时测试钱包: {payer.pubkey()}")
        
        # 2. 获取测试币
        balance_resp = await client.get_balance(payer.pubkey())
        balance = balance_resp.value
        
        if balance < 10000000: # 少于 0.01 SOL
            success = await request_airdrop(client, payer.pubkey(), 1.0)
            if not success:
                logger.warning("无法获取空投，测试可能因余额不足而失败。")
        
        # 再次检查余额
        balance_resp = await client.get_balance(payer.pubkey())
        logger.info(f"💰 当前余额: {balance_resp.value / 1e9:.4f} SOL")

        # 3. 创建 Mint Account (代币定义)
        mint = Keypair()
        mint_pubkey = mint.pubkey()
        logger.info(f"🪙 准备铸造新代币，Mint地址: {mint_pubkey}")

        # 计算创建账户所需的最低租金
        mint_len = 82
        lamports = (await client.get_minimum_balance_for_rent_exemption(mint_len)).value

        # 构建交易：创建账户 + 初始化代币
        txn = Transaction()
        
        # 指令1: 创建账户
        create_account_ix = create_account(
            CreateAccountParams(
                from_pubkey=payer.pubkey(),
                to_pubkey=mint_pubkey,
                lamports=lamports,
                space=mint_len,
                owner=TOKEN_PROGRAM_ID
            )
        )
        
        # 指令2: 初始化 Mint (设置小数位数和权限)
        # decimals=9 (标准Solana代币精度), mint_authority=payer, freeze_authority=None
        init_mint_ix = initialize_mint(
            InitializeMintParams(
                program_id=TOKEN_PROGRAM_ID,
                mint=mint_pubkey,
                decimals=9,
                mint_authority=payer.pubkey(),
                freeze_authority=None 
            )
        )
        
        txn.add(create_account_ix)
        txn.add(init_mint_ix)

        logger.info("📡 发送创建代币交易...")
        resp = await client.send_transaction(txn, payer, mint)
        await client.confirm_transaction(resp.value)
        logger.info(f"✅ 代币创建成功! 交易哈希: {resp.value}")

        # 4. 创建关联代币账户 (ATA) 以接收代币
        # 用户的代币余额存储在 ATA 中，而不是直接在用户地址下
        logger.info("📦 创建关联代币账户(ATA)...")
        ata = get_associated_token_address(payer.pubkey(), mint_pubkey)
        
        txn_ata = Transaction()
        create_ata_ix = create_associated_token_account(
            payer=payer.pubkey(),
            owner=payer.pubkey(),
            mint=mint_pubkey
        )
        txn_ata.add(create_ata_ix)
        
        resp_ata = await client.send_transaction(txn_ata, payer)
        await client.confirm_transaction(resp_ata.value)
        logger.info(f"✅ ATA账户创建成功: {ata}")

        # 5. 铸造代币 (Mint To)
        # 发行 1,000,000 个代币
        amount_to_mint = 1_000_000 * (10 ** 9)
        logger.info(f"🖨️ 正在铸造 1,000,000 枚代币...")
        
        txn_mint = Transaction()
        mint_to_ix = mint_to(
            MintToParams(
                program_id=TOKEN_PROGRAM_ID,
                mint=mint_pubkey,
                dest=ata,
                mint_authority=payer.pubkey(),
                amount=amount_to_mint
            )
        )
        txn_mint.add(mint_to_ix)
        
        resp_mint = await client.send_transaction(txn_mint, payer)
        await client.confirm_transaction(resp_mint.value)
        
        logger.info("🎉 恭喜！代币发行全流程测试通过！")
        logger.info(f"--------------------------------------------------")
        logger.info(f"代币地址 (Mint): {mint_pubkey}")
        logger.info(f"持有者地址 (Owner): {payer.pubkey()}")
        logger.info(f"查看链接: https://explorer.solana.com/address/{mint_pubkey}?cluster=devnet")
        logger.info(f"--------------------------------------------------")
        
        # 保存私钥以便用户查看 (仅测试用)
        with open("temp_wallet.json", "w") as f:
            json.dump({
                "pubkey": str(payer.pubkey()),
                "secret_key": list(payer.secret())
            }, f)
        logger.info("临时钱包私钥已保存至 temp_wallet.json (测试结束后请删除)")

    except (httpx.ConnectError, solana.exceptions.SolanaRpcException) as e:
        logger.error("❌ 网络连接失败。请检查您的网络设置或代理配置。")
        logger.error(f"详细错误: {e}")
        logger.warning("提示: 如果您在中国大陆，请确保 VPN/代理软件已开启，并且端口设置正确 (默认检查 7890 端口)。")
        return
    except Exception as e:
        logger.error(f"❌ 发生未知错误: {e}")
        import traceback
        logger.error(traceback.format_exc())
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(create_spl_token())
