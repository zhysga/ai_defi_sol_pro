"""
风险管理系统 - 实时监控投资组合风险
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np

# 导入配置
from ai_defi_sol_pro.config.config import config

# 配置日志
logging.basicConfig(level=getattr(logging, config.LOGGING["LEVEL"]), 
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class RiskLevel(Enum):
    """风险等级枚举"""
    LOW = "low"  # 低风险
    MEDIUM = "medium"  # 中风险
    HIGH = "high"  # 高风险
    CRITICAL = "critical"  # 临界风险


class RiskMetric(Enum):
    """风险指标枚举"""
    VOLATILITY = "volatility"  # 波动率
    MAX_DRAWDOWN = "max_drawdown"  # 最大回撤
    SHARPE_RATIO = "sharpe_ratio"  # 夏普比率
    CONCENTRATION_RISK = "concentration_risk"  # 集中度风险
    LIQUIDITY_RISK = "liquidity_risk"  # 流动性风险
    MARKET_RISK = "market_risk"  # 市场风险
    COUNTERPARTY_RISK = "counterparty_risk"  # 对手方风险


@dataclass
class RiskAlert:
    """风险警报数据结构"""
    alert_id: str
    risk_type: RiskMetric
    risk_level: RiskLevel
    message: str
    timestamp: datetime
    asset: Optional[str] = None
    portfolio_id: Optional[str] = None
    resolved: bool = False
    resolution_time: Optional[datetime] = None


@dataclass
class RiskScore:
    """风险评分数据结构"""
    timestamp: datetime
    total_risk_score: float  # 总风险评分（0-100）
    risk_breakdown: Dict[RiskMetric, float]  # 各风险指标的评分
    risk_level: RiskLevel


@dataclass
class PortfolioPosition:
    """投资组合持仓数据结构"""
    asset: str
    amount: float
    price: float
    value: float
    weight: float
    risk_score: float


@dataclass
class PortfolioMetrics:
    """投资组合指标数据结构"""
    timestamp: datetime
    total_value: float
    daily_return: float
    total_return: float
    volatility: float
    max_drawdown: float
    sharpe_ratio: float
    sortino_ratio: float


class RiskManager:
    """风险管理系统"""
    
    def __init__(self, portfolio_id: str):
        """初始化风险管理系统
        
        Args:
            portfolio_id: 投资组合ID
        """
        self.portfolio_id = portfolio_id
        self.risk_alerts: List[RiskAlert] = []
        self.risk_history: List[RiskScore] = []
        self.portfolio_positions: Dict[str, PortfolioPosition] = {}  # {asset: position}
        self.portfolio_metrics: Optional[PortfolioMetrics] = None
        self.risk_thresholds = self._load_risk_thresholds()
        self.auto_stop_enabled = True
    
    def _load_risk_thresholds(self) -> Dict[RiskMetric, Dict[RiskLevel, float]]:
        """加载风险阈值
        
        Returns:
            风险阈值字典
        """
        # 从配置中加载风险阈值
        return {
            RiskMetric.VOLATILITY: {
                RiskLevel.LOW: 0.1,
                RiskLevel.MEDIUM: 0.2,
                RiskLevel.HIGH: 0.3,
                RiskLevel.CRITICAL: 0.4
            },
            RiskMetric.MAX_DRAWDOWN: {
                RiskLevel.LOW: 0.05,
                RiskLevel.MEDIUM: 0.10,
                RiskLevel.HIGH: 0.15,
                RiskLevel.CRITICAL: 0.20
            },
            RiskMetric.CONCENTRATION_RISK: {
                RiskLevel.LOW: 0.3,
                RiskLevel.MEDIUM: 0.5,
                RiskLevel.HIGH: 0.7,
                RiskLevel.CRITICAL: 0.9
            },
            RiskMetric.LIQUIDITY_RISK: {
                RiskLevel.LOW: 0.1,
                RiskLevel.MEDIUM: 0.3,
                RiskLevel.HIGH: 0.5,
                RiskLevel.CRITICAL: 0.7
            },
            RiskMetric.MARKET_RISK: {
                RiskLevel.LOW: 0.2,
                RiskLevel.MEDIUM: 0.4,
                RiskLevel.HIGH: 0.6,
                RiskLevel.CRITICAL: 0.8
            }
        }
    
    def update_portfolio_positions(self, positions: List[Dict[str, Any]]) -> None:
        """更新投资组合持仓
        
        Args:
            positions: 持仓列表
        """
        total_value = sum(pos["value"] for pos in positions)
        
        for pos in positions:
            weight = pos["value"] / total_value if total_value > 0 else 0.0
            
            self.portfolio_positions[pos["asset"]] = PortfolioPosition(
                asset=pos["asset"],
                amount=pos["amount"],
                price=pos["price"],
                value=pos["value"],
                weight=weight,
                risk_score=pos.get("risk_score", 0.0)
            )
        
        # 移除不再存在的持仓
        existing_assets = {pos["asset"] for pos in positions}
        assets_to_remove = [asset for asset in self.portfolio_positions if asset not in existing_assets]
        for asset in assets_to_remove:
            del self.portfolio_positions[asset]
        
        logger.info(f"📊 更新投资组合持仓: {self.portfolio_id} - 持仓数量: {len(self.portfolio_positions)}")
    
    def calculate_risk_score(self) -> RiskScore:
        """计算风险评分
        
        Returns:
            风险评分
        """
        # 计算各风险指标
        volatility = self._calculate_volatility()
        max_drawdown = self._calculate_max_drawdown()
        concentration_risk = self._calculate_concentration_risk()
        liquidity_risk = self._calculate_liquidity_risk()
        market_risk = self._calculate_market_risk()
        
        # 计算各风险指标的评分（0-100）
        risk_breakdown = {
            RiskMetric.VOLATILITY: self._score_risk(RiskMetric.VOLATILITY, volatility),
            RiskMetric.MAX_DRAWDOWN: self._score_risk(RiskMetric.MAX_DRAWDOWN, max_drawdown),
            RiskMetric.CONCENTRATION_RISK: self._score_risk(RiskMetric.CONCENTRATION_RISK, concentration_risk),
            RiskMetric.LIQUIDITY_RISK: self._score_risk(RiskMetric.LIQUIDITY_RISK, liquidity_risk),
            RiskMetric.MARKET_RISK: self._score_risk(RiskMetric.MARKET_RISK, market_risk)
        }
        
        # 计算总风险评分（加权平均）
        weights = {
            RiskMetric.VOLATILITY: 0.2,
            RiskMetric.MAX_DRAWDOWN: 0.2,
            RiskMetric.CONCENTRATION_RISK: 0.2,
            RiskMetric.LIQUIDITY_RISK: 0.2,
            RiskMetric.MARKET_RISK: 0.2
        }
        
        total_risk_score = sum(risk_breakdown[metric] * weights[metric] for metric in risk_breakdown)
        
        # 确定风险等级
        risk_level = self._determine_risk_level(total_risk_score)
        
        # 创建风险评分对象
        risk_score = RiskScore(
            timestamp=datetime.now(),
            total_risk_score=total_risk_score,
            risk_breakdown=risk_breakdown,
            risk_level=risk_level
        )
        
        # 记录风险历史
        self.risk_history.append(risk_score)
        
        # 检查风险阈值，生成警报
        self._check_risk_thresholds(risk_score, risk_breakdown)
        
        logger.info(f"⚠️ 计算风险评分: {self.portfolio_id} - 总风险: {total_risk_score:.2f} - 风险等级: {risk_level.value}")
        
        return risk_score
    
    def _calculate_volatility(self) -> float:
        """计算波动率
        
        Returns:
            波动率（0-1）
        """
        # 简化的波动率计算
        # 实际应用中应基于历史价格数据计算
        return np.random.uniform(0.05, 0.35)
    
    def _calculate_max_drawdown(self) -> float:
        """计算最大回撤
        
        Returns:
            最大回撤（0-1）
        """
        # 简化的最大回撤计算
        # 实际应用中应基于历史价值数据计算
        return np.random.uniform(0.02, 0.15)
    
    def _calculate_concentration_risk(self) -> float:
        """计算集中度风险
        
        Returns:
            集中度风险（0-1）
        """
        if not self.portfolio_positions:
            return 0.0
        
        # 计算赫芬达尔-赫希曼指数 (HHI)
        hhi = sum(pos.weight ** 2 for pos in self.portfolio_positions.values())
        return hhi
    
    def _calculate_liquidity_risk(self) -> float:
        """计算流动性风险
        
        Returns:
            流动性风险（0-1）
        """
        # 简化的流动性风险计算
        # 实际应用中应基于市场深度和交易量计算
        return np.random.uniform(0.05, 0.25)
    
    def _calculate_market_risk(self) -> float:
        """计算市场风险
        
        Returns:
            市场风险（0-1）
        """
        # 简化的市场风险计算
        # 实际应用中应基于贝塔系数和市场波动率计算
        return np.random.uniform(0.1, 0.5)
    
    def _score_risk(self, risk_metric: RiskMetric, value: float) -> float:
        """根据风险值计算评分（0-100）
        
        Args:
            risk_metric: 风险指标
            value: 风险值
            
        Returns:
            风险评分（0-100）
        """
        thresholds = self.risk_thresholds[risk_metric]
        
        if value <= thresholds[RiskLevel.LOW]:
            return 0.0
        elif value <= thresholds[RiskLevel.MEDIUM]:
            # 0-25分
            return (value - thresholds[RiskLevel.LOW]) / (thresholds[RiskLevel.MEDIUM] - thresholds[RiskLevel.LOW]) * 25
        elif value <= thresholds[RiskLevel.HIGH]:
            # 25-75分
            return 25 + (value - thresholds[RiskLevel.MEDIUM]) / (thresholds[RiskLevel.HIGH] - thresholds[RiskLevel.MEDIUM]) * 50
        elif value <= thresholds[RiskLevel.CRITICAL]:
            # 75-100分
            return 75 + (value - thresholds[RiskLevel.HIGH]) / (thresholds[RiskLevel.CRITICAL] - thresholds[RiskLevel.HIGH]) * 25
        else:
            # 超过临界值，返回100分
            return 100.0
    
    def _determine_risk_level(self, score: float) -> RiskLevel:
        """根据风险评分确定风险等级
        
        Args:
            score: 风险评分
            
        Returns:
            风险等级
        """
        if score < 25:
            return RiskLevel.LOW
        elif score < 50:
            return RiskLevel.MEDIUM
        elif score < 75:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
    
    def _check_risk_thresholds(self, risk_score: RiskScore, risk_breakdown: Dict[RiskMetric, float]) -> None:
        """检查风险阈值，生成警报
        
        Args:
            risk_score: 风险评分
            risk_breakdown: 各风险指标的评分
        """
        # 检查总风险
        if risk_score.total_risk_score >= 75 and self.auto_stop_enabled:
            self._create_alert(
                risk_type=RiskMetric.MARKET_RISK,
                risk_level=RiskLevel.CRITICAL,
                message=f"投资组合总风险超过临界值: {risk_score.total_risk_score:.2f}",
                asset=None
            )
        
        # 检查各风险指标
        for metric, score in risk_breakdown.items():
            if score >= 75:
                self._create_alert(
                    risk_type=metric,
                    risk_level=RiskLevel.CRITICAL,
                    message=f"{metric.value}超过临界值: {score:.2f}",
                    asset=None
                )
            elif score >= 50:
                self._create_alert(
                    risk_type=metric,
                    risk_level=RiskLevel.HIGH,
                    message=f"{metric.value}超过高风险阈值: {score:.2f}",
                    asset=None
                )
    
    def _create_alert(self, risk_type: RiskMetric, risk_level: RiskLevel, message: str, asset: Optional[str]) -> None:
        """创建风险警报
        
        Args:
            risk_type: 风险类型
            risk_level: 风险等级
            message: 警报消息
            asset: 相关资产（可选）
        """
        alert_id = f"alert_{len(self.risk_alerts) + 1}_{int(datetime.now().timestamp())}"
        
        alert = RiskAlert(
            alert_id=alert_id,
            risk_type=risk_type,
            risk_level=risk_level,
            message=message,
            timestamp=datetime.now(),
            asset=asset,
            portfolio_id=self.portfolio_id,
            resolved=False
        )
        
        self.risk_alerts.append(alert)
        logger.warning(f"🚨 生成风险警报: {alert_id} - {risk_level.value} - {message}")
    
    def get_alerts(self, risk_level: Optional[RiskLevel] = None, resolved: Optional[bool] = None) -> List[RiskAlert]:
        """获取风险警报
        
        Args:
            risk_level: 风险等级（可选）
            resolved: 是否已解决（可选）
            
        Returns:
            风险警报列表
        """
        alerts = self.risk_alerts
        
        if risk_level:
            alerts = [alert for alert in alerts if alert.risk_level == risk_level]
        
        if resolved is not None:
            alerts = [alert for alert in alerts if alert.resolved == resolved]
        
        return alerts
    
    def resolve_alert(self, alert_id: str) -> Optional[RiskAlert]:
        """解决风险警报
        
        Args:
            alert_id: 警报ID
            
        Returns:
            已解决的警报或None
        """
        for alert in self.risk_alerts:
            if alert.alert_id == alert_id and not alert.resolved:
                alert.resolved = True
                alert.resolution_time = datetime.now()
                logger.info(f"✅ 解决风险警报: {alert_id} - {alert.message}")
                return alert
        
        return None
    
    def emergency_stop(self) -> Dict[str, Any]:
        """紧急停止所有操作
        
        Returns:
            紧急停止结果
        """
        # 简化的紧急停止逻辑
        # 实际应用中应调用链上合约停止所有操作
        logger.critical(f"🔴 执行紧急停止: {self.portfolio_id}")
        
        return {
            "success": True,
            "status": "success",
            "message": "紧急停止已执行",
            "timestamp": datetime.now(),
            "portfolio_id": self.portfolio_id
        }
    
    def get_portfolio_metrics(self) -> PortfolioMetrics:
        """获取投资组合指标
        
        Returns:
            投资组合指标
        """
        if not self.portfolio_metrics:
            # 初始化投资组合指标
            self.portfolio_metrics = PortfolioMetrics(
                timestamp=datetime.now(),
                total_value=sum(pos.value for pos in self.portfolio_positions.values()),
                daily_return=np.random.uniform(-0.02, 0.02),
                total_return=np.random.uniform(0.05, 0.35),
                volatility=self._calculate_volatility(),
                max_drawdown=self._calculate_max_drawdown(),
                sharpe_ratio=np.random.uniform(0.8, 2.0),
                sortino_ratio=np.random.uniform(1.0, 2.5)
            )
        
        return self.portfolio_metrics
    
    def generate_risk_report(self) -> Dict[str, Any]:
        """生成风险报告
        
        Returns:
            风险报告
        """
        risk_score = self.calculate_risk_score()
        portfolio_metrics = self.get_portfolio_metrics()
        active_alerts = self.get_alerts(resolved=False)
        
        report = {
            "portfolio_id": self.portfolio_id,
            "timestamp": datetime.now(),
            "risk_score": {
                "total_risk": risk_score.total_risk_score,
                "risk_level": risk_score.risk_level.value,
                "risk_breakdown": {metric.value: score for metric, score in risk_score.risk_breakdown.items()}
            },
            "portfolio_metrics": {
                "total_value": portfolio_metrics.total_value,
                "daily_return": portfolio_metrics.daily_return,
                "total_return": portfolio_metrics.total_return,
                "volatility": portfolio_metrics.volatility,
                "max_drawdown": portfolio_metrics.max_drawdown,
                "sharpe_ratio": portfolio_metrics.sharpe_ratio,
                "sortino_ratio": portfolio_metrics.sortino_ratio
            },
            "portfolio_composition": [
                {
                    "asset": pos.asset,
                    "amount": pos.amount,
                    "price": pos.price,
                    "value": pos.value,
                    "weight": pos.weight,
                    "risk_score": pos.risk_score
                }
                for pos in self.portfolio_positions.values()
            ],
            "active_alerts": [
                {
                    "alert_id": alert.alert_id,
                    "risk_type": alert.risk_type.value,
                    "risk_level": alert.risk_level.value,
                    "message": alert.message,
                    "timestamp": alert.timestamp,
                    "asset": alert.asset
                }
                for alert in active_alerts
            ],
            "risk_thresholds": {
                metric.value: {
                    level.value: threshold
                    for level, threshold in thresholds.items()
                }
                for metric, thresholds in self.risk_thresholds.items()
            }
        }
        
        logger.info(f"📋 生成风险报告: {self.portfolio_id} - 活跃警报: {len(active_alerts)}")
        
        return report


# 示例使用
async def main():
    """主程序示例"""
    
    print("🚨 风险管理系统启动")
    print("=" * 50)
    
    # 初始化风险管理系统
    risk_manager = RiskManager(portfolio_id="portfolio_123")
    
    # 更新投资组合持仓
    print("\n📊 更新投资组合持仓...")
    positions = [
        {
            "asset": "SOL",
            "amount": 50,
            "price": 150.0,
            "value": 7500.0,
            "risk_score": 45.0
        },
        {
            "asset": "USDC",
            "amount": 1000,
            "price": 1.0,
            "value": 1000.0,
            "risk_score": 10.0
        },
        {
            "asset": "BTC",
            "amount": 0.5,
            "price": 30000.0,
            "value": 15000.0,
            "risk_score": 55.0
        },
        {
            "asset": "ETH",
            "amount": 5,
            "price": 2000.0,
            "value": 10000.0,
            "risk_score": 50.0
        }
    ]
    
    risk_manager.update_portfolio_positions(positions)
    
    # 计算风险评分
    print("\n⚠️ 计算风险评分...")
    risk_score = risk_manager.calculate_risk_score()
    print(f"✅ 风险评分计算完成")
    print(f"📊 总风险评分: {risk_score.total_risk_score:.2f}")
    print(f"🎯 风险等级: {risk_score.risk_level.value}")
    print(f"🔍 风险细分:")
    for metric, score in risk_score.risk_breakdown.items():
        print(f"   - {metric.value}: {score:.2f}")
    
    # 生成风险报告
    print("\n📋 生成风险报告...")
    risk_report = risk_manager.generate_risk_report()
    print(f"✅ 风险报告生成完成")
    print(f"📊 投资组合总价值: {risk_report['portfolio_metrics']['total_value']}")
    print(f"📈 总回报率: {risk_report['portfolio_metrics']['total_return']:.2%}")
    print(f"📉 最大回撤: {risk_report['portfolio_metrics']['max_drawdown']:.2%}")
    print(f"📈 夏普比率: {risk_report['portfolio_metrics']['sharpe_ratio']:.2f}")
    print(f"🚨 活跃警报数量: {len(risk_report['active_alerts'])}")
    
    # 查看警报
    print("\n📋 查看风险警报...")
    alerts = risk_manager.get_alerts()
    for alert in alerts:
        print(f"- {alert.alert_id} [{alert.risk_level.value}]: {alert.message} (已解决: {alert.resolved})")
    
    # 解决警报
    if alerts:
        print("\n✅ 解决风险警报...")
        resolved_alert = risk_manager.resolve_alert(alerts[0].alert_id)
        if resolved_alert:
            print(f"✅ 警报已解决: {resolved_alert.alert_id}")
    
    print("\n🚨 风险管理系统示例完成")


if __name__ == "__main__":
    # 运行示例
    asyncio.run(main())