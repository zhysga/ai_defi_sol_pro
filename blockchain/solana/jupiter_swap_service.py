import logging
from typing import Any, Dict, Optional

import aiohttp

from ai_defi_sol_pro.config.config import config

logger = logging.getLogger(__name__)


class JupiterSwapService:
    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        platform_fee_bps: Optional[int] = None,
        fee_account: Optional[str] = None,
        session: Optional[aiohttp.ClientSession] = None,
        timeout_s: int = 30,
        trust_env: bool = True,
    ):
        self.base_url = (base_url or config.JUPITER["BASE_URL"]).rstrip("/")
        self.api_key = api_key if api_key is not None else config.JUPITER.get("API_KEY", "")
        self.platform_fee_bps = (
            platform_fee_bps
            if platform_fee_bps is not None
            else int(config.JUPITER.get("PLATFORM_FEE_BPS", 0) or 0)
        )
        self.fee_account = fee_account if fee_account is not None else config.JUPITER.get("FEE_ACCOUNT", "")

        # 使用 V6 API
        self.quote_url = f"{self.base_url}/v6/quote"
        self.swap_url = f"{self.base_url}/v6/swap"

        self._owns_session = session is None
        self.trust_env = bool(trust_env)
        if session is None:
            timeout = aiohttp.ClientTimeout(total=timeout_s)
            self.session = aiohttp.ClientSession(timeout=timeout, trust_env=self.trust_env)
        else:
            self.session = session

    async def close(self) -> None:
        if self._owns_session and not self.session.closed:
            await self.session.close()

    def _headers(self) -> Dict[str, str]:
        headers: Dict[str, str] = {
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        if self.api_key:
            headers["x-api-key"] = self.api_key
        return headers

    async def get_quote(
        self,
        input_mint: str,
        output_mint: str,
        amount: int,
        slippage_bps: int = 50,
        swap_mode: str = "ExactIn",
        platform_fee_bps: Optional[int] = None,
        as_legacy_transaction: bool = False,
        only_direct_routes: bool = False,
        restrict_intermediate_tokens: bool = True,
        max_accounts: int = 64,
    ) -> Optional[Dict[str, Any]]:
        try:
            fee_bps = self.platform_fee_bps if platform_fee_bps is None else int(platform_fee_bps)

            params: Dict[str, Any] = {
                "inputMint": input_mint,
                "outputMint": output_mint,
                "amount": int(amount),
                "slippageBps": int(slippage_bps),
                "swapMode": swap_mode,
                "asLegacyTransaction": str(as_legacy_transaction).lower(),
                "onlyDirectRoutes": str(only_direct_routes).lower(),
                "restrictIntermediateTokens": str(restrict_intermediate_tokens).lower(),
                "maxAccounts": int(max_accounts),
            }
            if fee_bps and fee_bps > 0:
                params["platformFeeBps"] = int(fee_bps)

            async with self.session.get(self.quote_url, params=params, headers=self._headers()) as resp:
                if resp.status != 200:
                    body = await resp.text()
                    logger.error(f"❌ Jupiter quote 失败: {resp.status} - {body}")
                    return None
                return await resp.json()
        except Exception as e:
            logger.error(f"❌ Jupiter quote 异常: {e}")
            import os
            if not os.getenv("HTTP_PROXY") and not os.getenv("HTTPS_PROXY"):
                logger.warning("💡 提示: 如果您在中国大陆，请在 .env 中配置 HTTP_PROXY/HTTPS_PROXY (例如: http://127.0.0.1:7890)")
            return None

    async def get_swap_transaction(
        self,
        quote_response: Dict[str, Any],
        user_public_key: str,
        fee_account: Optional[str] = None,
        wrap_and_unwrap_sol: bool = True,
        use_shared_accounts: bool = True,
        as_legacy_transaction: bool = False,
    ) -> Optional[Dict[str, Any]]:
        try:
            fee_bps = 0
            try:
                fee_bps = int(quote_response.get("platformFee", {}).get("feeBps", 0) or 0)
            except Exception:
                fee_bps = 0

            payload: Dict[str, Any] = {
                "userPublicKey": user_public_key,
                "quoteResponse": quote_response,
                "wrapAndUnwrapSol": bool(wrap_and_unwrap_sol),
                "useSharedAccounts": bool(use_shared_accounts),
                "asLegacyTransaction": bool(as_legacy_transaction),
            }

            if fee_bps > 0:
                fee_account_to_use = fee_account if fee_account is not None else self.fee_account
                if not fee_account_to_use:
                    raise ValueError("feeAccount is required when platformFeeBps is set")
                payload["feeAccount"] = fee_account_to_use

            async with self.session.post(self.swap_url, json=payload, headers=self._headers()) as resp:
                if resp.status != 200:
                    body = await resp.text()
                    logger.error(f"❌ Jupiter swap 失败: {resp.status} - {body}")
                    return None
                return await resp.json()
        except Exception as e:
            logger.error(f"❌ Jupiter swap 异常: {e}")
            raise

    async def execute_swap(
        self,
        solana_client: Any,
        input_mint: str,
        output_mint: str,
        amount: int,
        slippage_bps: int = 50,
        swap_mode: str = "ExactIn",
        user_public_key: Optional[str] = None,
        platform_fee_bps: Optional[int] = None,
        fee_account: Optional[str] = None,
        wrap_and_unwrap_sol: bool = True,
        use_shared_accounts: bool = True,
        as_legacy_transaction: bool = False,
    ) -> Optional[str]:
        if user_public_key is None:
            user_public_key = solana_client.get_public_key()

        quote = await self.get_quote(
            input_mint=input_mint,
            output_mint=output_mint,
            amount=amount,
            slippage_bps=slippage_bps,
            swap_mode=swap_mode,
            platform_fee_bps=platform_fee_bps,
            as_legacy_transaction=as_legacy_transaction,
        )
        if not quote:
            return None

        swap_resp = await self.get_swap_transaction(
            quote_response=quote,
            user_public_key=user_public_key,
            fee_account=fee_account,
            wrap_and_unwrap_sol=wrap_and_unwrap_sol,
            use_shared_accounts=use_shared_accounts,
            as_legacy_transaction=as_legacy_transaction,
        )
        if not swap_resp:
            return None

        swap_tx = swap_resp.get("swapTransaction")
        if not swap_tx:
            logger.error("❌ Jupiter swap 响应缺少 swapTransaction")
            return None

        return await solana_client.send_versioned_transaction(swap_tx)
