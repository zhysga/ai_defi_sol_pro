import os
import time
import subprocess
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/scheduler.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def run_social_agent():
    """运行社交媒体代理"""
    logger.info("⏰ 开始执行定时任务: 社交营销 Agent")
    try:
        # 使用当前 Python 环境执行脚本
        result = subprocess.run(
            ["python", "scripts/run_social_agent.py"],
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        
        if result.returncode == 0:
            logger.info("✅ 任务执行成功")
            logger.info(result.stdout)
        else:
            logger.error("❌ 任务执行失败")
            logger.error(result.stderr)
            
    except Exception as e:
        logger.error(f"执行异常: {e}")

def main():
    logger.info("🚀 自动化调度器已启动")
    logger.info("计划: 每 1 小时执行一次")
    
    while True:
        current_time = datetime.now()
        
        # 执行任务
        run_social_agent()
        
        # 等待 1 小时 (3600 秒)
        # 为了演示/测试，可以改为 60 秒
        wait_seconds = 3600 
        logger.info(f"😴 休眠 {wait_seconds} 秒...")
        time.sleep(wait_seconds)

if __name__ == "__main__":
    # 确保存放日志的目录存在
    if not os.path.exists("logs"):
        os.makedirs("logs")
        
    try:
        main()
    except KeyboardInterrupt:
        logger.info("🛑 调度器已停止")
