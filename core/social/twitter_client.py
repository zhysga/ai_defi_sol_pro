import tweepy
import logging
from typing import Optional, Dict, Any
from ai_defi_sol_pro.config.config import config

logger = logging.getLogger(__name__)

class TwitterClient:
    """Twitter/X 客户端封装"""
    
    def __init__(self):
        self.config = config.SOCIAL
        self.api_key = self.config.get("TWITTER_API_KEY")
        self.api_secret = self.config.get("TWITTER_API_SECRET")
        self.access_token = self.config.get("TWITTER_ACCESS_TOKEN")
        self.access_token_secret = self.config.get("TWITTER_ACCESS_TOKEN_SECRET")
        self.bearer_token = self.config.get("TWITTER_BEARER_TOKEN")
        
        self.client = None
        self.api = None
        self.is_authenticated = False
        
        self._authenticate()
        
    def _authenticate(self):
        """认证 Twitter API"""
        if not all([self.api_key, self.api_secret, self.access_token, self.access_token_secret]):
            logger.warning("⚠️ Twitter API 凭证未完全配置，将在 Mock 模式下运行")
            return

        try:
            # v2 API Client (用于发推)
            self.client = tweepy.Client(
                consumer_key=self.api_key,
                consumer_secret=self.api_secret,
                access_token=self.access_token,
                access_token_secret=self.access_token_secret,
                bearer_token=self.bearer_token
            )
            
            # v1.1 API (用于上传媒体等旧功能)
            auth = tweepy.OAuth1UserHandler(
                self.api_key, self.api_secret, self.access_token, self.access_token_secret
            )
            self.api = tweepy.API(auth)
            
            # 验证凭证
            self.api.verify_credentials()
            self.is_authenticated = True
            logger.info("✅ Twitter API 认证成功")
            
        except Exception as e:
            logger.error(f"❌ Twitter 认证失败: {str(e)}")
            self.is_authenticated = False

    def post_tweet(self, text: str, dry_run: bool = False) -> Optional[str]:
        """发布推文
        
        Args:
            text: 推文内容
            dry_run: 是否为试运行（只打印不发送）
            
        Returns:
            Tweet ID if successful, None otherwise
        """
        if dry_run or not self.is_authenticated:
            logger.info(f"🐦 [Dry Run/Mock] 推文内容:\n{'-'*20}\n{text}\n{'-'*20}")
            return "mock_tweet_id_12345"
            
        try:
            response = self.client.create_tweet(text=text)
            tweet_id = response.data['id']
            logger.info(f"✅ 推文发布成功! ID: {tweet_id}")
            return tweet_id
        except Exception as e:
            logger.error(f"❌ 发布推文失败: {str(e)}")
            return None
