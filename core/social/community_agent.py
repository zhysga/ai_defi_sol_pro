import logging
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime

from ai_defi_sol_pro.core.ai_strategy.ai_strategy_engine import AIAgent, AgentType
from ai_defi_sol_pro.core.social.twitter_client import TwitterClient

logger = logging.getLogger(__name__)

class CommunityAgent(AIAgent):
    """社区/社交媒体代理 - 负责市场分析发布与社区互动"""
    
    def __init__(self):
        super().__init__(AgentType.COMMUNITY_LIAISON)
        self.twitter_client = TwitterClient()
        self.persona = """
        你是一个专业的 Solana DeFi 市场分析师 AI。
        你的风格是：专业、简洁、有洞察力，偶尔带一点幽默。
        你需要根据提供的市场数据，写一条吸引人的 Twitter 推文。
        推文要求：
        1. 必须包含具体的数字（价格、涨跌幅、成交量等）。
        2. 包含 2-3 个相关的 Hashtag (例如 #Solana #DeFi $SOL)。
        3. 长度控制在 240 字符以内。
        4. 使用中文（主要）或中英双语。
        5. 结尾要有一个明确的观点（看涨/看跌/观望）。
        """

    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """分析市场数据并生成社交内容"""
        # 这里仅做分析记录，实际生成内容在 generate_content
        return {"status": "analyzed", "timestamp": datetime.now()}

    async def generate_market_tweet(self, market_snapshot: Dict[str, Any]) -> str:
        """根据市场快照生成推文内容"""
        
        # 构建 Prompt
        prompt = f"""
        当前市场数据快照：
        - SOL 价格: ${market_snapshot.get('price', 'N/A')}
        - 24h 涨跌幅: {market_snapshot.get('change_24h', 0)}%
        - 24h 成交量: ${market_snapshot.get('volume_24h', 'N/A')}
        - 市场情绪指数: {market_snapshot.get('sentiment', 50)} (0-100)
        - 关键趋势: {market_snapshot.get('trend', 'Unknown')}
        
        请基于以上数据生成一条推文。
        """
        
        try:
            # 调用 LLM 生成内容
            # 注意：这里假设父类的 llm_query 方法可用
            tweet_content = await self.llm_query(prompt, system_message=self.persona)
            
            # 清理内容（去掉引号等）
            tweet_content = tweet_content.strip('"').strip()
            
            return tweet_content
        except Exception as e:
            logger.error(f"生成推文内容失败: {str(e)}")
            return f"Market Update: SOL is at ${market_snapshot.get('price')} #Solana"

    async def post_market_update(self, market_snapshot: Dict[str, Any], dry_run: bool = False):
        """生成并发布市场更新"""
        logger.info("🤖 正在生成市场分析推文...")
        
        content = await self.generate_market_tweet(market_snapshot)
        
        if content:
            logger.info(f"📝 生成内容: {content}")
            result = self.twitter_client.post_tweet(content, dry_run=dry_run)
            return result
        return None
