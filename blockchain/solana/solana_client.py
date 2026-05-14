"""
Solana客户端 - 封装与Solana区块链的交互
"""

import asyncio
import base64
import logging
from typing import Dict, List, Any, Optional
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solana.rpc.async_api import AsyncClient
from solana.rpc.commitment import Commitment
from solders.system_program import TransferParams, transfer
from solders.transaction import Transaction, VersionedTransaction
from solana.rpc.types import TokenAccountOpts
from solders.compute_budget import set_compute_unit_price, set_compute_unit_limit
from solders.hash import Hash

TOKEN_PROGRAM_ID = Pubkey.from_string("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA")
ASSOCIATED_TOKEN_PROGRAM_ID = Pubkey.from_string("ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL")

# 导入配置
from ai_defi_sol_pro.config.config import config

# 配置日志
logging.basicConfig(level=getattr(logging, config.LOGGING["LEVEL"]), 
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class SolanaClient:
    """Solana客户端"""
    
    def __init__(self):
        """初始化Solana客户端"""
        self.rpc_url = config.SOLANA["RPC_URL"]
        self.private_key = config.SOLANA["PRIVATE_KEY"]
        self.network = config.SOLANA["NETWORK"]
        self.commitment = Commitment(config.SOLANA["CONFIRMATION_LEVEL"])
        _program_id = config.SOLANA.get("PROGRAM_ID") or ""
        try:
            self.program_id = Pubkey.from_string(_program_id) if _program_id else Pubkey.from_string(
                "11111111111111111111111111111111"
            )
        except Exception:
            self.program_id = Pubkey.from_string("11111111111111111111111111111111")
        
        # 初始化异步客户端
        self.client = AsyncClient(self.rpc_url, commitment=self.commitment)
        
        # 初始化密钥对
        self.keypair = self._load_keypair()
        
        logger.info(f"🔗 Solana客户端初始化完成 - 网络: {self.network}")

    async def is_connected(self) -> bool:
        """检查是否连接到RPC"""
        return await self.client.is_connected()

    async def get_block_height(self) -> int:
        """获取当前区块高度"""
        resp = await self.client.get_block_height()
        return resp.value

    async def close(self):
        """关闭客户端连接"""
        await self.client.close()
    
    def get_public_key(self) -> str:
        """获取公钥字符串"""
        return str(self.keypair.pubkey())

    def _load_keypair(self) -> Optional[Keypair]:
        """加载Solana密钥对
        
        Returns:
            Solana密钥对或None
        """
        if not self.private_key:
            logger.warning("未提供Solana私钥，将使用随机密钥对")
            return Keypair()
        
        try:
            # 从字符串加载私钥
            keypair = Keypair.from_base58_string(self.private_key)
            logger.info(f"✅ 成功加载Solana密钥对 - 地址: {keypair.pubkey()}")
            return keypair
        except Exception as e:
            logger.error(f"❌ 加载Solana密钥对失败: {e}")
            logger.warning("将使用随机密钥对")
            return Keypair()
    
    async def get_balance(self, address: Optional[str] = None) -> float:
        """获取Solana余额
        
        Args:
            address: 钱包地址，默认使用客户端的钱包地址
            
        Returns:
            SOL余额
        """
        try:
            pubkey = Pubkey.from_string(address) if address else self.keypair.pubkey()
            response = await self.client.get_balance(pubkey, commitment=self.commitment)
            balance = response.value / 10**9  # 转换为SOL
            logger.info(f"💰 获取余额成功 - 地址: {pubkey} - 余额: {balance} SOL")
            return balance
        except Exception as e:
            logger.error(f"❌ 获取余额失败: {e}")
            return 0.0
    
    async def get_token_accounts(self, address: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取代币账户
        
        Args:
            address: 钱包地址，默认使用客户端的钱包地址
            
        Returns:
            代币账户列表
        """
        try:
            pubkey = Pubkey.from_string(address) if address else self.keypair.pubkey()
            opts = TokenAccountOpts(program_id=TOKEN_PROGRAM_ID)
            response = await self.client.get_token_accounts_by_owner(pubkey, opts, commitment=self.commitment)
            
            token_accounts = []
            for account in response.value:
                token_accounts.append({
                    "pubkey": str(account.pubkey),
                    "amount": account.account.data.amount,
                    "mint": str(account.account.data.mint),
                    "delegate": str(account.account.data.delegate) if account.account.data.delegate else None,
                    "state": account.account.data.state.name,
                    "token_amount": account.account.data.amount
                })
            
            logger.info(f"📋 获取代币账户成功 - 地址: {pubkey} - 账户数量: {len(token_accounts)}")
            return token_accounts
        except Exception as e:
            logger.error(f"❌ 获取代币账户失败: {e}")
            return []
    
    async def transfer_sol(self, to_address: str, amount: float) -> Optional[str]:
        """转账SOL
        
        Args:
            to_address: 目标地址
            amount: 转账金额（SOL）
            
        Returns:
            交易签名或None
        """
        try:
            # 转换为lamports
            lamports = int(amount * 10**9)
            
            # 创建转账参数
            transfer_params = TransferParams(
                from_pubkey=self.keypair.pubkey(),
                to_pubkey=Pubkey.from_string(to_address),
                lamports=lamports
            )
            
            # 创建转账指令
            instruction = transfer(transfer_params)
            
            # 获取最近的区块哈希
            recent_blockhash = await self.client.get_latest_blockhash(commitment=self.commitment)
            
            # 创建交易
            txn = Transaction().add(instruction).sign(
                recent_blockhash.value.blockhash,
                self.keypair
            )
            
            # 发送交易
            response = await self.client.send_transaction(txn)
            
            # 确认交易
            await self.client.confirm_transaction(response.value, commitment=self.commitment)
            
            logger.info(f"✅ 转账成功 - 从: {self.keypair.pubkey()} - 到: {to_address} - 金额: {amount} SOL - 签名: {response.value}")
            return str(response.value)
        except Exception as e:
            logger.error(f"❌ 转账失败: {e}")
            return None
    
    async def get_account_info(self, address: str) -> Optional[Dict[str, Any]]:
        """获取账户信息
        
        Args:
            address: 账户地址
            
        Returns:
            账户信息或None
        """
        try:
            pubkey = Pubkey.from_string(address)
            response = await self.client.get_account_info(pubkey, commitment=self.commitment)
            
            if response.value:
                account_info = {
                    "pubkey": str(pubkey),
                    "lamports": response.value.lamports,
                    "owner": str(response.value.owner),
                    "executable": response.value.executable,
                    "rent_epoch": response.value.rent_epoch,
                    "data_len": len(response.value.data)
                }
                logger.info(f"📋 获取账户信息成功 - 地址: {pubkey}")
                return account_info
            else:
                logger.warning(f"⚠️ 账户不存在: {pubkey}")
                return None
        except Exception as e:
            logger.error(f"❌ 获取账户信息失败: {e}")
            return None
    
    async def get_program_accounts(self, program_id: str) -> List[Dict[str, Any]]:
        """获取程序账户
        
        Args:
            program_id: 程序ID
            
        Returns:
            程序账户列表
        """
        try:
            pubkey = Pubkey.from_string(program_id)
            response = await self.client.get_program_accounts(pubkey, commitment=self.commitment)
            
            program_accounts = []
            for account in response.value:
                program_accounts.append({
                    "pubkey": str(account.pubkey),
                    "lamports": account.account.lamports,
                    "owner": str(account.account.owner),
                    "executable": account.account.executable,
                    "rent_epoch": account.account.rent_epoch,
                    "data_len": len(account.account.data)
                })
            
            logger.info(f"📋 获取程序账户成功 - 程序ID: {pubkey} - 账户数量: {len(program_accounts)}")
            return program_accounts
        except Exception as e:
            logger.error(f"❌ 获取程序账户失败: {e}")
            return []
    
    async def send_transaction(self, instructions: List[Any], signers: Optional[List[Keypair]] = None) -> Optional[str]:
        """发送交易
        
        Args:
            instructions: 指令列表
            signers: 签名者列表，默认使用客户端的密钥对
            
        Returns:
            交易签名或None
        """
        try:
            # 获取最近的区块哈希
            recent_blockhash = await self.client.get_latest_blockhash(commitment=self.commitment)
            
            # 创建交易
            txn = Transaction()
            
            # 添加计算预算指令
            txn.add(set_compute_unit_price(1000000))  # 1 micro lamport per compute unit
            txn.add(set_compute_unit_limit(200000))  # 200k compute units
            
            # 添加指令
            for instruction in instructions:
                txn.add(instruction)
            
            # 添加签名者
            if not signers:
                signers = [self.keypair]
            
            # 签名交易
            txn = txn.sign(recent_blockhash.value.blockhash, *signers)
            
            # 发送交易
            response = await self.client.send_transaction(txn)
            
            # 确认交易
            await self.client.confirm_transaction(response.value, commitment=self.commitment)
            
            logger.info(f"✅ 发送交易成功 - 签名: {response.value}")
            return str(response.value)
        except Exception as e:
            logger.error(f"❌ 发送交易失败: {e}")
            return None

    def sign_versioned_transaction(self, encoded_transaction: str, signers: Optional[List[Keypair]] = None) -> VersionedTransaction:
        try:
            raw_tx = base64.b64decode(encoded_transaction)
            tx = VersionedTransaction.from_bytes(raw_tx)

            if signers is None:
                signers = [self.keypair]

            return VersionedTransaction(tx.message, signers)
        except Exception as e:
            logger.error(f"❌ VersionedTransaction 签名失败: {e}")
            raise

    async def send_versioned_transaction(self, encoded_transaction: str, signers: Optional[List[Keypair]] = None) -> Optional[str]:
        try:
            signed_tx = self.sign_versioned_transaction(encoded_transaction, signers)
            response = await self.client.send_raw_transaction(bytes(signed_tx))
            signature = getattr(response, "value", response)

            await self.client.confirm_transaction(signature, commitment=self.commitment)

            logger.info(f"✅ 发送 VersionedTransaction 成功 - 签名: {signature}")
            return str(signature)
        except Exception as e:
            logger.error(f"❌ 发送 VersionedTransaction 失败: {e}")
            return None
    
    async def get_token_metadata(self, mint_address: str) -> Optional[Dict[str, Any]]:
        """获取代币元数据
        
        Args:
            mint_address: 代币mint地址
            
        Returns:
            代币元数据或None
        """
        try:
            # 简化的代币元数据获取
            # 实际应用中应使用Metaplex SDK获取完整的代币元数据
            logger.info(f"📋 获取代币元数据 - 地址: {mint_address}")
            
            # 模拟返回代币元数据
            return {
                "mint": mint_address,
                "name": "Test Token",
                "symbol": "TEST",
                "decimals": 9,
                "uri": "https://example.com/token.json",
                "image": "https://example.com/token.png"
            }
        except Exception as e:
            logger.error(f"❌ 获取代币元数据失败: {e}")
            return None
    
    async def close(self) -> None:
        """关闭Solana客户端"""
        await self.client.close()
        logger.info("🔌 关闭Solana客户端")
    
    async def ping(self) -> bool:
        """测试Solana连接
        
        Returns:
            连接是否正常
        """
        try:
            # 获取最近的区块哈希
            await self.client.get_latest_blockhash(commitment=self.commitment)
            logger.info(f"✅ Solana连接正常 - 网络: {self.network}")
            return True
        except Exception as e:
            logger.error(f"❌ Solana连接失败: {e}")
            return False
    
    def get_public_key(self) -> str:
        """获取客户端的公钥
        
        Returns:
            公钥字符串
        """
        return str(self.keypair.pubkey())
    
    async def get_recent_transactions(self, address: Optional[str] = None, limit: int = 10) -> List[Dict[str, Any]]:
        """获取最近的交易记录
        
        Args:
            address: 钱包地址，默认使用客户端的钱包地址
            limit: 交易数量限制
            
        Returns:
            交易记录列表
        """
        try:
            pubkey = Pubkey.from_string(address) if address else self.keypair.pubkey()
            response = await self.client.get_signatures_for_address(pubkey, limit=limit, commitment=self.commitment)
            
            transactions = []
            for sig in response.value:
                # 获取交易详情
                txn_response = await self.client.get_transaction(sig.signature, commitment=self.commitment)
                if txn_response.value:
                    txn = txn_response.value
                    transactions.append({
                        "signature": str(sig.signature),
                        "slot": sig.slot,
                        "block_time": sig.block_time,
                        "status": "success" if sig.err is None else "failed",
                        "fee": txn.transaction.meta.fee / 10**9 if txn.transaction.meta else 0.0
                    })
            
            logger.info(f"📋 获取交易记录成功 - 地址: {pubkey} - 数量: {len(transactions)}")
            return transactions
        except Exception as e:
            logger.error(f"❌ 获取交易记录失败: {e}")
            return []


# 示例使用
async def main():
    """主程序示例"""
    
    print("🚀 Solana客户端示例")
    print("=" * 50)
    
    # 初始化Solana客户端
    solana_client = SolanaClient()
    
    # 测试连接
    print("\n🔗 测试Solana连接...")
    is_connected = await solana_client.ping()
    print(f"✅ 连接状态: {'正常' if is_connected else '失败'}")
    
    # 获取公钥
    print(f"\n🔑 客户端公钥: {solana_client.get_public_key()}")
    
    # 获取余额
    print("\n💰 获取Solana余额...")
    balance = await solana_client.get_balance()
    print(f"✅ 余额: {balance} SOL")
    
    # 获取代币账户
    print("\n📋 获取代币账户...")
    token_accounts = await solana_client.get_token_accounts()
    print(f"✅ 代币账户数量: {len(token_accounts)}")
    for account in token_accounts[:3]:  # 只显示前3个
        print(f"   - 代币: {account['mint']} - 数量: {account['token_amount']}")
    
    # 获取最近交易
    print("\n📋 获取最近交易记录...")
    transactions = await solana_client.get_recent_transactions(limit=5)
    print(f"✅ 交易记录数量: {len(transactions)}")
    for txn in transactions:
        print(f"   - 签名: {txn['signature'][:10]}... - 状态: {txn['status']} - 费用: {txn['fee']} SOL")
    
    # 关闭客户端
    await solana_client.close()
    print("\n🔌 Solana客户端已关闭")
    print("✅ 示例完成")


if __name__ == "__main__":
    # 运行示例
    asyncio.run(main())