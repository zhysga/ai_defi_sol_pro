import pytest

from ai_defi_sol_pro.blockchain.solana.jupiter_swap_service import JupiterSwapService


class _FakeResponse:
    def __init__(self, status: int, json_data=None, text_data: str = ""):
        self.status = status
        self._json_data = json_data
        self._text_data = text_data

    async def json(self):
        return self._json_data

    async def text(self):
        return self._text_data

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False


class _FakeSession:
    def __init__(self, get_response: _FakeResponse, post_response: _FakeResponse):
        self._get_response = get_response
        self._post_response = post_response
        self.closed = False

    def get(self, url, params=None, headers=None):
        return self._get_response

    def post(self, url, json=None, headers=None):
        return self._post_response

    async def close(self):
        self.closed = True


class _FakeSolanaClient:
    def __init__(self):
        self.sent = []

    def get_public_key(self) -> str:
        return "11111111111111111111111111111111"

    async def send_versioned_transaction(self, encoded_transaction: str, signers=None):
        self.sent.append(encoded_transaction)
        return "FAKE_SIGNATURE"


@pytest.mark.asyncio
async def test_execute_swap_includes_fee_account_when_platform_fee_is_set():
    quote = {
        "inputMint": "So11111111111111111111111111111111111111112",
        "inAmount": "1000",
        "outputMint": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
        "outAmount": "990",
        "otherAmountThreshold": "980",
        "swapMode": "ExactIn",
        "slippageBps": 50,
        "priceImpactPct": "0",
        "routePlan": [],
        "platformFee": {"amount": "1", "feeBps": 20},
        "contextSlot": 1,
        "timeTaken": 1,
    }

    swap = {
        "swapTransaction": "dGVzdA==",  # base64('test')
        "lastValidBlockHeight": 1,
        "prioritizationFeeLamports": 0,
    }

    session = _FakeSession(
        get_response=_FakeResponse(status=200, json_data=quote),
        post_response=_FakeResponse(status=200, json_data=swap),
    )

    svc = JupiterSwapService(
        platform_fee_bps=20,
        fee_account="FeeAcc1111111111111111111111111111111111111",
        session=session,
    )
    solana = _FakeSolanaClient()

    sig = await svc.execute_swap(
        solana_client=solana,
        input_mint=quote["inputMint"],
        output_mint=quote["outputMint"],
        amount=1000,
        slippage_bps=50,
        platform_fee_bps=20,
    )

    assert sig == "FAKE_SIGNATURE"
    assert solana.sent == ["dGVzdA=="]


@pytest.mark.asyncio
async def test_get_swap_transaction_requires_fee_account_when_platform_fee_is_set_but_missing():
    quote = {"platformFee": {"feeBps": 10}}

    session = _FakeSession(
        get_response=_FakeResponse(status=200, json_data={}),
        post_response=_FakeResponse(status=200, json_data={}),
    )

    svc = JupiterSwapService(platform_fee_bps=10, fee_account="", session=session)

    with pytest.raises(ValueError):
        await svc.get_swap_transaction(
            quote_response=quote,
            user_public_key="11111111111111111111111111111111",
            fee_account=None,
        )
