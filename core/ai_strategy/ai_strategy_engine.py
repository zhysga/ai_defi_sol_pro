"""
AI策略引擎 - 参考AI16Z核心理念的多代理投资决策系统
"""

import asyncio
import json
import logging
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
import pandas as pd

# 安装必要的包
# pip install openai requests pandas numpy aiohttp

# OpenAI API v1.0+ 客户端（用于访问兼容的 DeepSeek 接口）
try:
    from openai import AsyncOpenAI
except ImportError:
    AsyncOpenAI = None
    logging.warning("未安装openai包或版本不兼容，请运行: pip install openai>=1.0.0")

import requests
import aiohttp

# 导入配置
from ai_defi_sol_pro.config.config import config
# 导入 MultiLLMClient
from ai_defi_sol_pro.core.multi_llm_client import MultiLLMClient

# 配置日志
logging.basicConfig(level=getattr(logging, config.LOGGING["LEVEL"]), 
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 全局初始化 LLM 客户端（单例模式）
_llm_client_instance = None

def get_llm_client() -> MultiLLMClient:
    global _llm_client_instance
    if _llm_client_instance is None:
        # 假设项目根目录在当前文件的父目录的父目录
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        _llm_client_instance = MultiLLMClient(project_dir=project_root)
    return _llm_client_instance


class AgentType(Enum):
    """代理类型枚举"""
    MARKET_ANALYST = "market_analyst"      # 市场分析师
    RISK_ASSESSOR = "risk_assessor"        # 风险评估师  
    STRATEGY_GENERATOR = "strategy_generator"  # 策略生成器
    EXECUTION_MONITOR = "execution_monitor"    # 执行监控器
    COMMUNITY_LIAISON = "community_liaison"    # 社区联络员


@dataclass
class MarketData:
    """市场数据结构"""
    timestamp: datetime
    price: float
    volume: float
    market_cap: float
    sentiment_score: float  # 情感分析得分 -1 到 1
    volatility: float
    trend_direction: str    # "bullish", "bearish", "neutral"
    

@dataclass
class TradingSignal:
    """交易信号结构"""
    action: str  # "buy", "sell", "hold"
    confidence: float  # 置信度 0-1
    target_allocation: float  # 目标配置比例
    stop_loss: float  # 止损价格
    take_profit: float  # 止盈价格
    reasoning: str  # 决策理由
    risk_score: float  # 风险评分


@dataclass
class CommunityProposal:
    """社区提案结构"""
    proposal_id: str
    proposer: str
    strategy_description: str
    expected_return: float
    risk_level: str
    community_support: float  # 社区支持度 0-1
    trust_score: float  # 提案者信任分数


class AIAgent:
    """AI代理基类 - 参考AI16Z的代理架构"""
    
    def __init__(self, agent_type: AgentType, llm_model: str = None):
        self.agent_type = agent_type
        self.llm_model = llm_model or config.AI["DEFAULT_MODEL"]
        self.memory = []  # 代理记忆
        self.trust_score = 0.5  # 初始信任分数
        self.performance_history = []
        
    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """分析数据并提供见解"""
        raise NotImplementedError("子类必须实现analyze方法")
    
    async def llm_query(self, prompt: str, system_message: str = None) -> str:
        """查询LLM获取响应"""
        try:
            client = get_llm_client()
            
            full_prompt = prompt
            if system_message:
                # 简单拼接 system_message 和 prompt，因为 MultiLLMClient 的 complete 接口只接受 prompt
                # 或者使用 chat 接口如果需要更好的角色分离，但 MultiLLMClient._generate_single 似乎主要处理 prompt
                # 查看 MultiLLMClient.chat 实现，它会将 messages 转换为 prompt
                # 为了充分利用 MultiLLMClient 的回退机制，我们构建一个包含 system prompt 的文本
                full_prompt = f"System: {system_message}\n\nUser: {prompt}"
            
            # 使用 acomplete 异步获取结果
            response = await client.acomplete(
                prompt=full_prompt,
                max_tokens=config.AI["MAX_TOKENS"],
                temperature=config.AI["TEMPERATURE"]
            )
            
            return response.text
            
        except Exception as e:
            logger.error(f"LLM查询失败: {e}")
            # 返回默认响应
            return "基于当前市场数据，建议保持观望态度，等待更明确的信号。"


class MarketAnalystAgent(AIAgent):
    """市场分析师代理 - 负责市场数据分析和趋势预测"""
    
    def __init__(self):
        super().__init__(AgentType.MARKET_ANALYST)
        
    async def analyze(self, market_data: MarketData) -> Dict[str, Any]:
        """分析市场数据"""
        
        # 系统提示词 - 参考AI16Z的市场分析方法
        system_message = """你是一位资深的加密货币市场分析师，类似于AI16Z中的Marc AIndreesen代理。
        你需要分析市场数据并提供专业见解，包括：
        1. 技术分析指标解读
        2. 市场情绪和趋势判断  
        3. 短期和中期价格预测
        4. 关键支撑阻力位识别
        
        请以专业、客观的方式进行分析，避免过度乐观或悲观。"""
        
        prompt = f"""
        当前市场数据分析请求：
        - 当前价格: {market_data.price}
        - 交易量: {market_data.volume}
        - 市值: {market_data.market_cap}
        - 情感分数: {market_data.sentiment_score}
        - 波动率: {market_data.volatility}
        - 趋势方向: {market_data.trend_direction}
        
        请提供详细的市场分析和建议。
        """
        
        analysis = await self.llm_query(prompt, system_message)
        
        # 计算技术指标
        technical_indicators = self._calculate_technical_indicators(market_data)
        
        return {
            "agent_type": "market_analyst",
            "analysis": analysis,
            "technical_indicators": technical_indicators,
            "confidence": self._calculate_confidence(market_data),
            "timestamp": datetime.now()
        }
    
    def _calculate_technical_indicators(self, data: MarketData) -> Dict[str, float]:
        """计算技术指标"""
        return {
            "rsi": np.random.uniform(30, 70),  # 实际应用中需要历史数据计算
            "macd_signal": np.random.choice(["buy", "sell", "neutral"]),
            "bollinger_position": np.random.uniform(-1, 1),  # -1 lower band, 1 upper band
            "volume_indicator": data.volume / (data.market_cap * 0.001)  # 简化的成交量指标
        }
    
    def _calculate_confidence(self, data: MarketData) -> float:
        """计算分析置信度"""
        confidence = 0.5
        
        # 基于数据质量调整置信度
        if abs(data.sentiment_score) > 0.7:  # 强烈情感信号
            confidence += 0.2
        if data.volatility < 0.05:  # 低波动率
            confidence += 0.1
        if data.volume > data.market_cap * 0.01:  # 高成交量
            confidence += 0.1
            
        return min(confidence, 1.0)


class RiskAssessorAgent(AIAgent):
    """风险评估代理"""
    
    def __init__(self):
        super().__init__(AgentType.RISK_ASSESSOR)
        
    async def analyze(self, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """评估投资组合风险"""
        
        system_message = """你是一位专业的风险管理专家，负责评估投资组合的各类风险。
        你需要考虑：
        1. 市场风险 - 价格波动风险
        2. 流动性风险 - 资产变现能力
        3. 集中度风险 - 投资分散程度
        4. 对手方风险 - 交易对手信用风险
        
        请提供具体的风险评分和建议。"""
        
        # 创建不包含MarketData对象的安全数据副本
        safe_portfolio_data = {
            "positions": portfolio_data.get("positions", {}),
            "market_data": {
                "price": getattr(portfolio_data.get("market_data"), "price", 0),
                "volume": getattr(portfolio_data.get("market_data"), "volume", 0),
                "market_cap": getattr(portfolio_data.get("market_data"), "market_cap", 0),
                "sentiment_score": getattr(portfolio_data.get("market_data"), "sentiment_score", 0),
                "volatility": getattr(portfolio_data.get("market_data"), "volatility", 0),
                "trend_direction": getattr(portfolio_data.get("market_data"), "trend_direction", "")
            } if hasattr(portfolio_data.get("market_data"), "__dict__") else {}
        }
        
        prompt = f"""
        请评估以下投资组合风险：
        {json.dumps(safe_portfolio_data, indent=2)}
        
        提供风险评分(0-10)和具体建议。
        """
        
        risk_analysis = await self.llm_query(prompt, system_message)
        
        # 计算风险指标
        risk_metrics = self._calculate_risk_metrics(safe_portfolio_data)
        
        return {
            "agent_type": "risk_assessor", 
            "risk_analysis": risk_analysis,
            "risk_metrics": risk_metrics,
            "overall_risk_score": risk_metrics["overall_risk"],
            "recommendations": self._generate_risk_recommendations(risk_metrics),
            "timestamp": datetime.now()
        }
    
    def _calculate_risk_metrics(self, portfolio_data: Dict[str, Any]) -> Dict[str, float]:
        """计算风险指标"""
        positions = portfolio_data.get("positions", {})
        market_data = portfolio_data.get("market_data", {})
        
        # 市场风险 - 基于波动率
        volatility = market_data.get("volatility", 0)
        market_risk = min(volatility * 10, 10)  # 标准化到0-10
        
        # 流动性风险 - 基于市场容量
        market_cap = market_data.get("market_cap", 0)
        liquidity_risk = max(10 - (market_cap / 1000000), 0) if market_cap > 0 else 10
        
        # 集中度风险 - 基于持仓分布
        total_value = sum(positions.values())
        concentration_risk = 0
        if total_value > 0 and positions:
            max_position = max(positions.values())
            concentration_risk = (max_position / total_value) * 10
            
        # 对手方风险 - 基于情感分数
        sentiment = market_data.get("sentiment_score", 0)
        counterparty_risk = max(5 - (sentiment * 5), 0)  # 负面情感增加风险
        
        # 综合风险评分
        overall_risk = (market_risk * 0.4 + liquidity_risk * 0.2 + 
                       concentration_risk * 0.2 + counterparty_risk * 0.2)
        
        return {
            "market_risk": round(market_risk, 2),
            "liquidity_risk": round(liquidity_risk, 2),
            "concentration_risk": round(concentration_risk, 2),
            "counterparty_risk": round(counterparty_risk, 2),
            "overall_risk": round(overall_risk, 2)
        }
    
    def _generate_risk_recommendations(self, risk_metrics: Dict[str, float]) -> List[str]:
        """生成风险建议"""
        recommendations = []
        overall_risk = risk_metrics.get("overall_risk", 0)
        
        if overall_risk > 8:
            recommendations.append("高风险投资组合，建议立即减少仓位")
        elif overall_risk > 6:
            recommendations.append("中高风险投资组合，建议谨慎操作")
        elif overall_risk > 4:
            recommendations.append("中等风险投资组合，可适当调整")
        else:
            recommendations.append("低风险投资组合，可考虑增加仓位")
            
        # 根据具体风险类型提供详细建议
        if risk_metrics.get("market_risk", 0) > 7:
            recommendations.append("市场波动性极高，建议使用止损策略")
            
        if risk_metrics.get("concentration_risk", 0) > 6:
            recommendations.append("持仓过于集中，建议分散投资")
            
        if risk_metrics.get("liquidity_risk", 0) > 6:
            recommendations.append("流动性风险较高，注意资产变现能力")
            
        return recommendations


class StrategyGeneratorAgent(AIAgent):
    """策略生成代理 - 核心决策制定者"""
    
    def __init__(self):
        super().__init__(AgentType.STRATEGY_GENERATOR)
        
    async def analyze(self, agent_inputs: Dict[str, Any]) -> TradingSignal:
        """基于多代理输入生成交易策略"""
        
        market_analysis = agent_inputs.get("market_analysis", {})
        risk_assessment = agent_inputs.get("risk_assessment", {})
        community_proposals = agent_inputs.get("community_proposals", [])
        
        system_message = """你是AI16Z风格的策略生成AI，类似Marc AIndreesen，负责制定投资决策。
        你需要综合考虑：
        1. 市场分析师的技术分析
        2. 风险评估师的风险建议
        3. 社区成员的提案和建议
        4. 历史策略表现
        
        生成具体的交易信号，包括操作方向、配置比例、止盈止损等。"""
        
        prompt = f"""
        基于以下信息生成交易策略：
        
        市场分析: {market_analysis}
        风险评估: {risk_assessment}
        社区提案: {community_proposals}
        
        请生成具体的交易信号。
        """
        
        strategy_reasoning = await self.llm_query(prompt, system_message)
        
        # 生成具体交易信号
        signal = self._generate_trading_signal(agent_inputs, strategy_reasoning)
        
        return signal
    
    def _generate_trading_signal(self, inputs: Dict[str, Any], reasoning: str) -> TradingSignal:
        """生成具体交易信号"""
        
        market_data = inputs.get("market_analysis", {})
        risk_data = inputs.get("risk_assessment", {})
        
        # 简化的信号生成逻辑
        confidence = market_data.get("confidence", 0.5)
        risk_score = risk_data.get("overall_risk_score", 5)
        
        # 基于置信度和风险调整操作
        if confidence > 0.7 and risk_score < 5:
            action = "buy"
            target_allocation = 0.7
        elif confidence < 0.3 or risk_score > 7:
            action = "sell"  
            target_allocation = 0.3
        else:
            action = "hold"
            target_allocation = 0.5
            
        return TradingSignal(
            action=action,
            confidence=confidence,
            target_allocation=target_allocation,
            stop_loss=0.9,  # 10% 止损
            take_profit=1.2,  # 20% 止盈
            reasoning=reasoning,
            risk_score=risk_score
        )


class CommunityLiaisonAgent(AIAgent):
    """社区联络代理 - 处理社区提案和反馈"""
    
    def __init__(self):
        super().__init__(AgentType.COMMUNITY_LIAISON)
        
    async def analyze(self, community_data: Dict[str, Any]) -> Dict[str, Any]:
        """分析社区提案和情感"""
        
        proposals = community_data.get("proposals", [])
        community_sentiment = community_data.get("sentiment", {})
        market_data = community_data.get("market_data")
        
        # 评估提案质量
        evaluated_proposals = []
        for proposal in proposals:
            evaluation = await self._evaluate_proposal(proposal)
            evaluated_proposals.append(evaluation)
        
        # 如果有市场数据，创建安全的表示形式
        safe_market_data = {}
        if market_data:
            safe_market_data = {
                "price": getattr(market_data, "price", 0),
                "volume": getattr(market_data, "volume", 0),
                "market_cap": getattr(market_data, "market_cap", 0),
                "sentiment_score": getattr(market_data, "sentiment_score", 0),
                "volatility": getattr(market_data, "volatility", 0),
                "trend_direction": getattr(market_data, "trend_direction", "")
            }
        
        return {
            "agent_type": "community_liaison",
            "evaluated_proposals": evaluated_proposals,
            "community_sentiment": community_sentiment,
            "trust_network": self._analyze_trust_network(community_data),
            "market_context": safe_market_data,
            "timestamp": datetime.now()
        }
    
    async def _evaluate_proposal(self, proposal: Any) -> Dict[str, Any]:
        """评估单个社区提案"""
        
        system_message = """你负责评估社区投资提案的质量和可行性。
        考虑因素包括：
        1. 策略逻辑性和合理性
        2. 风险收益比
        3. 提案者历史表现
        4. 市场时机
        
        给出评分和建议。"""
        
        if isinstance(proposal, dict):
            proposer = proposal.get("proposer", "Unknown")
            strategy_description = proposal.get("strategy_description", "")
            expected_return = proposal.get("expected_return", 0)
            risk_level = proposal.get("risk_level", "Unknown")
            proposal_id = proposal.get("proposal_id")
        else:
            proposer = getattr(proposal, "proposer", "Unknown")
            strategy_description = getattr(proposal, "strategy_description", "")
            expected_return = getattr(proposal, "expected_return", 0)
            risk_level = getattr(proposal, "risk_level", "Unknown")
            proposal_id = getattr(proposal, "proposal_id", None)

        prompt = f"""
        评估以下投资提案：
        提案者: {proposer}
        策略描述: {strategy_description}
        预期收益: {expected_return}
        风险等级: {risk_level}
        
        请提供评估意见。
        """
        
        evaluation = await self.llm_query(prompt, system_message)
        
        return {
            "proposal_id": proposal_id,
            "evaluation": evaluation,
            "quality_score": np.random.uniform(0.3, 0.9),  # 简化评分
            "recommended": np.random.choice([True, False])
        }
    
    def _analyze_trust_network(self, community_data: Dict[str, Any]) -> Dict[str, float]:
        """分析社区信任网络"""
        # 简化的信任网络分析
        return {
            "average_trust": 0.65,
            "trust_variance": 0.2,
            "active_contributors": 156,
            "proposal_acceptance_rate": 0.34
        }


class AIStrategyEngine:
    """AI策略引擎主控制器 - 统筹所有代理协作"""
    
    def __init__(self):
        self.agents = {
            AgentType.MARKET_ANALYST: MarketAnalystAgent(),
            AgentType.RISK_ASSESSOR: RiskAssessorAgent(), 
            AgentType.STRATEGY_GENERATOR: StrategyGeneratorAgent(),
            AgentType.COMMUNITY_LIAISON: CommunityLiaisonAgent()
        }
        
        self.portfolio = {"CFX": 1000, "ETH": 0.5, "BTC": 0.01}  # 示例投资组合
        self.strategy_history = []
        
    async def generate_strategy(self, market_data: MarketData, 
                              community_proposals: List[CommunityProposal] = None) -> TradingSignal:
        """生成综合投资策略"""
        
        logger.info("🤖 启动AI策略生成流程...")
        
        # 1. 市场分析
        logger.info("📊 执行市场分析...")
        market_analysis = await self.agents[AgentType.MARKET_ANALYST].analyze(market_data)
        
        # 2. 风险评估  
        logger.info("⚠️ 执行风险评估...")
        portfolio_data = {"positions": self.portfolio, "market_data": market_data}
        risk_assessment = await self.agents[AgentType.RISK_ASSESSOR].analyze(portfolio_data)
        
        # 3. 社区提案分析
        logger.info("👥 分析社区提案...")
        community_data = {
            "proposals": community_proposals or [],
            "sentiment": {"overall": 0.6, "confidence": 0.7}
        }
        community_analysis = await self.agents[AgentType.COMMUNITY_LIAISON].analyze(community_data)
        
        # 4. 策略生成
        logger.info("🎯 生成投资策略...")
        agent_inputs = {
            "market_analysis": market_analysis,
            "risk_assessment": risk_assessment, 
            "community_analysis": community_analysis
        }
        
        strategy = await self.agents[AgentType.STRATEGY_GENERATOR].analyze(agent_inputs)
        
        # 5. 记录策略历史
        self.strategy_history.append({
            "timestamp": datetime.now(),
            "strategy": strategy,
            "inputs": agent_inputs
        })
        
        logger.info(f"✅ 策略生成完成: {strategy.action} | 置信度: {strategy.confidence:.2f}")
        
        return strategy
    
    def get_portfolio_status(self) -> Dict[str, Any]:
        """获取投资组合状态"""
        total_value = sum(self.portfolio.values())
        
        return {
            "portfolio": self.portfolio,
            "total_value": total_value,
            "last_strategy": self.strategy_history[-1] if self.strategy_history else None,
            "performance": self._calculate_performance()
        }
    
    def _calculate_performance(self) -> Dict[str, float]:
        """计算策略表现"""
        # 简化的业绩计算
        return {
            "total_return": 0.15,  # 15% 总回报
            "sharpe_ratio": 1.2,
            "max_drawdown": -0.08,  # 8% 最大回撤
            "win_rate": 0.65
        }


# 示例使用
async def main():
    """主程序示例"""
    
    print("🚀 AI策略引擎启动 - 基于AI16Z理念")
    print("=" * 50)
    
    # 初始化引擎
    engine = AIStrategyEngine()
    
    # 模拟市场数据
    market_data = MarketData(
        timestamp=datetime.now(),
        price=1850.0,
        volume=1000000,
        market_cap=185000000,
        sentiment_score=0.3,  # 略微看涨
        volatility=0.15,
        trend_direction="bullish"
    )
    
    # 模拟社区提案
    community_proposals = [
        CommunityProposal(
            proposal_id="PROP_001",
            proposer="CommunityMember1",
            strategy_description="增加DeFi代币配置，特别是DEX代币",
            expected_return=0.25,
            risk_level="medium",
            community_support=0.75,
            trust_score=0.8
        )
    ]
    
    # 生成策略
    strategy = await engine.generate_strategy(market_data, community_proposals)
    
    # 输出结果
    print("\n🎯 生成的投资策略:")
    print(f"操作方向: {strategy.action}")
    print(f"置信度: {strategy.confidence:.2f}")
    print(f"目标配置: {strategy.target_allocation:.2f}")
    print(f"止损位: {strategy.stop_loss:.2f}")
    print(f"止盈位: {strategy.take_profit:.2f}")
    print(f"决策理由: {strategy.reasoning}")
    
    # 显示投资组合状态
    portfolio_status = engine.get_portfolio_status()
    print(f"\n💼 当前投资组合:")
    for asset, amount in portfolio_status["portfolio"].items():
        print(f"{asset}: {amount}")
    
    print(f"\n📈 策略表现:")
    for metric, value in portfolio_status["performance"].items():
        print(f"{metric}: {value}")


if __name__ == "__main__":
    # 运行示例
    asyncio.run(main())