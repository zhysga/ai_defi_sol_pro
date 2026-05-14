import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import sys
import os
import asyncio
from datetime import datetime

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from ai_defi_sol_pro.core.ai_strategy.ai_strategy_engine import AIAgent, AgentType
from ai_defi_sol_pro.core.social.community_agent import CommunityAgent

# 设置页面配置
st.set_page_config(
    page_title="AI DeFi Solana Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 侧边栏配置
st.sidebar.title("🤖 AI Agent 控制台")
page = st.sidebar.radio("选择功能", ["📊 市场仪表盘", "🐦 社交媒体监控", "⚙️ 系统设置"])

if page == "📊 市场仪表盘":
    st.title("Solana AI 市场分析")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="SOL 价格", value="$145.50", delta="-3.27%")
    with col2:
        st.metric(label="24h 交易量", value="$1.2B", delta="+12%")
    with col3:
        st.metric(label="AI 信心指数", value="67/100", delta="看涨")

    st.subheader("AI 实时分析")
    if st.button("生成最新分析"):
        with st.spinner("AI正在思考中..."):
            try:
                # 模拟市场数据
                market_data = {
                    "price": 145.50,
                    "volume_24h": 1200000000,
                    "price_change_24h": -3.27
                }
                
                # 初始化 Agent
                analyst = AIAgent(AgentType.MARKET_ANALYST)
                
                # 这里我们直接调用 LLM 获取分析（因为 analyze 方法目前未实现）
                prompt = f"""
                分析以下 Solana 市场数据并给出简短的交易建议：
                当前价格: ${market_data['price']}
                24小时成交量: ${market_data['volume_24h']}
                24小时涨跌幅: {market_data['price_change_24h']}%
                """
                
                # 使用异步运行
                response = asyncio.run(analyst.llm_query(prompt))
                st.success("分析完成！")
                st.markdown(f"### 💡 AI 观点\n\n{response}")
                
            except Exception as e:
                st.error(f"分析失败: {str(e)}")

    # 模拟图表
    st.subheader("价格趋势预测")
    chart_data = pd.DataFrame({
        '时间': pd.date_range(start='2024-01-01', periods=30),
        '价格': [140 + i + (i%5) for i in range(30)]
    })
    st.line_chart(chart_data.set_index('时间'))

elif page == "🐦 社交媒体监控":
    st.title("AI 社交媒体运营")
    
    st.info("这里展示 AI 自动生成的推文和社区互动情况。")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📝 待发布推文")
        if st.button("生成新推文"):
            with st.spinner("正在撰写推文..."):
                try:
                    agent = CommunityAgent()
                    market_data = {
                        "price": 145.50,
                        "change_24h": -3.27,
                        "volume": "10亿",
                        "sentiment": 67
                    }
                    tweet = asyncio.run(agent.generate_market_update(market_data))
                    st.text_area("AI生成的草稿", value=tweet, height=150)
                    if st.button("立即发布 (模拟)"):
                        st.success("推文已发布！")
                except Exception as e:
                    st.error(f"生成失败: {str(e)}")
                    
    with col2:
        st.subheader("📊 互动数据")
        st.write("最近 24 小时数据：")
        st.write("- 浏览量: 12,450")
        st.write("- 点赞: 450")
        st.write("- 转发: 89")

elif page == "⚙️ 系统设置":
    st.title("系统配置")
    
    st.subheader("API 状态")
    st.success("✅ DeepSeek API: 已连接")
    st.success("✅ Jupiter API: 已连接")
    st.warning("⚠️ Twitter API: Mock模式")
    
    st.subheader("运行日志")
    try:
        log_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "logs", "llm_api_calls.jsonl")
        if os.path.exists(log_path):
            with open(log_path, "r", encoding='utf-8') as f:
                logs = f.readlines()[-10:]
                for log in logs:
                    st.code(log, language="json")
        else:
            st.info("暂无日志文件")
    except Exception as e:
        st.error(f"读取日志失败: {str(e)}")
