"""
辅助函数模块 - 提供通用工具函数
"""

import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from solders.pubkey import Pubkey


# Solana地址正则表达式
SOLANA_ADDRESS_PATTERN = r'^[1-9A-HJ-NP-Za-km-z]{32,44}$'


def validate_solana_address(address: str) -> bool:
    """验证Solana地址格式
    
    Args:
        address: Solana地址
        
    Returns:
        地址格式是否有效
    """
    if not isinstance(address, str):
        return False
    
    # 使用正则表达式验证地址格式
    if not re.match(SOLANA_ADDRESS_PATTERN, address):
        return False
    
    # 使用solders验证地址有效性
    try:
        Pubkey.from_string(address)
        return True
    except Exception:
        return False


def is_valid_private_key(private_key: str) -> bool:
    """验证Solana私钥格式
    
    Args:
        private_key: Solana私钥
        
    Returns:
        私钥格式是否有效
    """
    if not isinstance(private_key, str):
        return False
    
    # Solana私钥应为32字节的base58编码字符串
    try:
        from solders.keypair import Keypair
        Keypair.from_base58_string(private_key)
        return True
    except Exception:
        return False


def generate_trade_id() -> str:
    """生成唯一的交易ID
    
    Returns:
        交易ID
    """
    import uuid
    return f"trade_{uuid.uuid4().hex[:16]}_{int(datetime.now().timestamp())}"


def generate_strategy_id() -> str:
    """生成唯一的策略ID
    
    Returns:
        策略ID
    """
    import uuid
    return f"strategy_{uuid.uuid4().hex[:16]}"


def generate_market_id() -> str:
    """生成唯一的市场ID
    
    Returns:
        市场ID
    """
    import uuid
    return f"market_{uuid.uuid4().hex[:16]}_{int(datetime.now().timestamp())}"


def generate_portfolio_id() -> str:
    """生成唯一的投资组合ID
    
    Returns:
        投资组合ID
    """
    import uuid
    return f"portfolio_{uuid.uuid4().hex[:16]}"


def format_sol_amount(amount: float, precision: int = 9) -> str:
    """格式化SOL金额
    
    Args:
        amount: SOL金额
        precision: 精度（小数位数）
        
    Returns:
        格式化后的SOL金额字符串
    """
    return f"{amount:.{precision}f} SOL"


def format_lamports(lamports: int, precision: int = 9) -> str:
    """将lamports转换为SOL并格式化
    
    Args:
        lamports: lamports数量
        precision: 精度（小数位数）
        
    Returns:
        格式化后的SOL金额字符串
    """
    sol_amount = lamports / 10**9
    return format_sol_amount(sol_amount, precision)


def lamports_to_sol(lamports: int) -> float:
    """将lamports转换为SOL
    
    Args:
        lamports: lamports数量
        
    Returns:
        SOL金额
    """
    return lamports / 10**9


def sol_to_lamports(sol: float) -> int:
    """将SOL转换为lamports
    
    Args:
        sol: SOL金额
        
    Returns:
        lamports数量
    """
    return int(sol * 10**9)


def calculate_portfolio_value(positions: List[Dict[str, Any]]) -> float:
    """计算投资组合总价值
    
    Args:
        positions: 持仓列表
        
    Returns:
        投资组合总价值
    """
    return sum(position.get('value', 0.0) for position in positions)


def calculate_position_weights(positions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """计算持仓权重
    
    Args:
        positions: 持仓列表
        
    Returns:
        带有权重的持仓列表
    """
    total_value = calculate_portfolio_value(positions)
    if total_value == 0:
        return positions
    
    for position in positions:
        position['weight'] = position.get('value', 0.0) / total_value
    
    return positions


def calculate_returns(current_value: float, initial_value: float) -> float:
    """计算回报率
    
    Args:
        current_value: 当前价值
        initial_value: 初始价值
        
    Returns:
        回报率（百分比）
    """
    if initial_value == 0:
        return 0.0
    
    return ((current_value - initial_value) / initial_value) * 100


def calculate_daily_return(current_value: float, previous_value: float) -> float:
    """计算日回报率
    
    Args:
        current_value: 当前价值
        previous_value: 前一日价值
        
    Returns:
        日回报率（百分比）
    """
    return calculate_returns(current_value, previous_value)


def format_datetime(dt: Optional[datetime] = None, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """格式化日期时间
    
    Args:
        dt: 日期时间对象，默认为当前时间
        format_str: 格式化字符串
        
    Returns:
        格式化后的日期时间字符串
    """
    if dt is None:
        dt = datetime.now()
    
    return dt.strftime(format_str)


def parse_datetime(datetime_str: str, format_str: str = "%Y-%m-%d %H:%M:%S") -> datetime:
    """解析日期时间字符串
    
    Args:
        datetime_str: 日期时间字符串
        format_str: 格式化字符串
        
    Returns:
        日期时间对象
    """
    return datetime.strptime(datetime_str, format_str)


def get_unix_timestamp(dt: Optional[datetime] = None) -> int:
    """获取Unix时间戳
    
    Args:
        dt: 日期时间对象，默认为当前时间
        
    Returns:
        Unix时间戳（秒）
    """
    if dt is None:
        dt = datetime.now()
    
    return int(dt.timestamp())


def from_unix_timestamp(timestamp: int) -> datetime:
    """从Unix时间戳创建日期时间对象
    
    Args:
        timestamp: Unix时间戳（秒）
        
    Returns:
        日期时间对象
    """
    return datetime.fromtimestamp(timestamp)


def calculate_volatility(prices: List[float]) -> float:
    """计算波动率
    
    Args:
        prices: 价格列表
        
    Returns:
        波动率（标准差）
    """
    if len(prices) < 2:
        return 0.0
    
    import numpy as np
    returns = []
    for i in range(1, len(prices)):
        ret = (prices[i] - prices[i-1]) / prices[i-1]
        returns.append(ret)
    
    return np.std(returns)


def calculate_max_drawdown(prices: List[float]) -> float:
    """计算最大回撤
    
    Args:
        prices: 价格列表
        
    Returns:
        最大回撤（百分比）
    """
    if len(prices) < 2:
        return 0.0
    
    peak = prices[0]
    max_drawdown = 0.0
    
    for price in prices:
        if price > peak:
            peak = price
        drawdown = (peak - price) / peak
        if drawdown > max_drawdown:
            max_drawdown = drawdown
    
    return max_drawdown * 100


def calculate_sharpe_ratio(returns: List[float], risk_free_rate: float = 0.0) -> float:
    """计算夏普比率
    
    Args:
        returns: 回报率列表
        risk_free_rate: 无风险利率，默认为0
        
    Returns:
        夏普比率
    """
    if len(returns) < 2:
        return 0.0
    
    import numpy as np
    returns_array = np.array(returns)
    excess_returns = returns_array - risk_free_rate
    
    # 计算年化平均超额回报率
    avg_excess_return = np.mean(excess_returns) * 365  # 假设日回报率
    
    # 计算年化波动率
    volatility = np.std(excess_returns) * np.sqrt(365)
    
    if volatility == 0:
        return 0.0
    
    return avg_excess_return / volatility


def create_python_venv(venv_path: str) -> bool:
    """创建Python虚拟环境
    
    Args:
        venv_path: 虚拟环境路径
        
    Returns:
        创建是否成功
    """
    import subprocess
    import sys
    
    try:
        # 使用subprocess创建虚拟环境
        result = subprocess.run(
            [sys.executable, "-m", "venv", venv_path],
            capture_output=True,
            text=True,
            check=True
        )
        return True
    except subprocess.CalledProcessError as e:
        print(f"创建虚拟环境失败: {e.stderr}")
        return False
    except Exception as e:
        print(f"创建虚拟环境失败: {str(e)}")
        return False


def install_python_packages(requirements_file: str, venv_path: str) -> bool:
    """安装Python包
    
    Args:
        requirements_file: requirements.txt文件路径
        venv_path: 虚拟环境路径
        
    Returns:
        安装是否成功
    """
    import subprocess
    import os
    
    try:
        # 构建pip路径
        if os.name == "nt":
            pip_path = os.path.join(venv_path, "Scripts", "pip.exe")
        else:
            pip_path = os.path.join(venv_path, "bin", "pip")
        
        # 使用pip安装包
        result = subprocess.run(
            [pip_path, "install", "-r", requirements_file],
            capture_output=True,
            text=True,
            check=True
        )
        return True
    except subprocess.CalledProcessError as e:
        print(f"安装包失败: {e.stderr}")
        return False
    except Exception as e:
        print(f"安装包失败: {str(e)}")
        return False


def run_python_script(script_path: str, venv_path: str, args: List[str] = None) -> bool:
    """运行Python脚本
    
    Args:
        script_path: 脚本路径
        venv_path: 虚拟环境路径
        args: 脚本参数
        
    Returns:
        运行是否成功
    """
    import subprocess
    import os
    
    try:
        # 构建python路径
        if os.name == "nt":
            python_path = os.path.join(venv_path, "Scripts", "python.exe")
        else:
            python_path = os.path.join(venv_path, "bin", "python")
        
        # 构建命令
        cmd = [python_path, script_path]
        if args:
            cmd.extend(args)
        
        # 运行脚本
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )
        return True
    except subprocess.CalledProcessError as e:
        print(f"运行脚本失败: {e.stderr}")
        return False
    except Exception as e:
        print(f"运行脚本失败: {str(e)}")
        return False


def read_json_file(file_path: str) -> Optional[Dict[str, Any]]:
    """读取JSON文件
    
    Args:
        file_path: 文件路径
        
    Returns:
        JSON数据或None
    """
    import json
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"文件未找到: {file_path}")
        return None
    except json.JSONDecodeError as e:
        print(f"JSON解析错误: {e}")
        return None
    except Exception as e:
        print(f"读取文件失败: {str(e)}")
        return None


def write_json_file(file_path: str, data: Dict[str, Any], indent: int = 2) -> bool:
    """写入JSON文件
    
    Args:
        file_path: 文件路径
        data: 要写入的数据
        indent: 缩进空格数
        
    Returns:
        写入是否成功
    """
    import json
    import os
    
    try:
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=indent, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"写入文件失败: {str(e)}")
        return False


def validate_ip_address(ip_address: str) -> bool:
    """验证IP地址格式
    
    Args:
        ip_address: IP地址
        
    Returns:
        IP地址格式是否有效
    """
    import socket
    
    try:
        socket.inet_aton(ip_address)
        return True
    except socket.error:
        return False


def validate_port(port: int) -> bool:
    """验证端口号
    
    Args:
        port: 端口号
        
    Returns:
        端口号是否有效
    """
    return isinstance(port, int) and 0 <= port <= 65535


def calculate_time_remaining(end_time: datetime) -> timedelta:
    """计算剩余时间
    
    Args:
        end_time: 结束时间
        
    Returns:
        剩余时间
    """
    now = datetime.now()
    if end_time <= now:
        return timedelta(0)
    return end_time - now


def format_time_remaining(time_remaining: timedelta) -> str:
    """格式化剩余时间
    
    Args:
        time_remaining: 剩余时间
        
    Returns:
        格式化后的剩余时间字符串
    """
    days = time_remaining.days
    hours, remainder = divmod(time_remaining.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    
    if days > 0:
        return f"{days}天 {hours:02d}:{minutes:02d}:{seconds:02d}"
    else:
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def is_numeric(value: Any) -> bool:
    """检查值是否为数字
    
    Args:
        value: 要检查的值
        
    Returns:
        值是否为数字
    """
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


def safe_divide(a: float, b: float, default: float = 0.0) -> float:
    """安全除法，避免除以零
    
    Args:
        a: 被除数
        b: 除数
        default: 除数为零时的默认值
        
    Returns:
        除法结果
    """
    if b == 0:
        return default
    return a / b


def clamp(value: float, min_value: float, max_value: float) -> float:
    """限制值在指定范围内
    
    Args:
        value: 要限制的值
        min_value: 最小值
        max_value: 最大值
        
    Returns:
        限制后的值
    """
    return max(min(value, max_value), min_value)


def calculate_percentage(part: float, whole: float) -> float:
    """计算百分比
    
    Args:
        part: 部分值
        whole: 整体值
        
    Returns:
        百分比
    """
    if whole == 0:
        return 0.0
    return (part / whole) * 100


def generate_random_string(length: int = 16) -> str:
    """生成随机字符串
    
    Args:
        length: 字符串长度
        
    Returns:
        随机字符串
    """
    import secrets
    import string
    
    characters = string.ascii_letters + string.digits
    return ''.join(secrets.choice(characters) for _ in range(length))


def get_file_size(file_path: str) -> int:
    """获取文件大小
    
    Args:
        file_path: 文件路径
        
    Returns:
        文件大小（字节）
    """
    import os
    
    try:
        return os.path.getsize(file_path)
    except FileNotFoundError:
        return 0
    except Exception:
        return 0


def format_file_size(size_bytes: int) -> str:
    """格式化文件大小
    
    Args:
        size_bytes: 文件大小（字节）
        
    Returns:
        格式化后的文件大小字符串
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024
        i += 1
    
    return f"{size_bytes:.2f} {size_names[i]}"