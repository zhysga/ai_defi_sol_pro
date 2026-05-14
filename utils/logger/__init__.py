"""
日志系统 - 提供统一的日志记录功能
"""

import logging
import os
from logging.handlers import RotatingFileHandler
from typing import Optional


class Logger:
    """日志系统类"""
    
    def __init__(self, name: str = "ai_defi_sol", level: str = "INFO"):
        """初始化日志系统
        
        Args:
            name: 日志名称
            level: 日志级别
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, level))
        
        # 确保日志目录存在
        self._ensure_log_directory()
        
        # 创建日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s' 
        )
        
        # 控制台日志处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # 文件日志处理器（使用RotatingFileHandler，支持日志滚动）
        file_handler = RotatingFileHandler(
            os.path.join(self._get_log_directory(), f"{name}.log"),
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5  # 保留5个备份
        )
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
    
    def _ensure_log_directory(self) -> None:
        """确保日志目录存在"""
        log_dir = self._get_log_directory()
        if not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
    
    def _get_log_directory(self) -> str:
        """获取日志目录
        
        Returns:
            日志目录路径
        """
        return os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "logs")
    
    def debug(self, message: str, *args, **kwargs) -> None:
        """记录调试日志
        
        Args:
            message: 日志消息
            *args: 位置参数
            **kwargs: 关键字参数
        """
        self.logger.debug(message, *args, **kwargs)
    
    def info(self, message: str, *args, **kwargs) -> None:
        """记录信息日志
        
        Args:
            message: 日志消息
            *args: 位置参数
            **kwargs: 关键字参数
        """
        self.logger.info(message, *args, **kwargs)
    
    def warning(self, message: str, *args, **kwargs) -> None:
        """记录警告日志
        
        Args:
            message: 日志消息
            *args: 位置参数
            **kwargs: 关键字参数
        """
        self.logger.warning(message, *args, **kwargs)
    
    def error(self, message: str, *args, **kwargs) -> None:
        """记录错误日志
        
        Args:
            message: 日志消息
            *args: 位置参数
            **kwargs: 关键字参数
        """
        self.logger.error(message, *args, **kwargs)
    
    def critical(self, message: str, *args, **kwargs) -> None:
        """记录严重错误日志
        
        Args:
            message: 日志消息
            *args: 位置参数
            **kwargs: 关键字参数
        """
        self.logger.critical(message, *args, **kwargs)
    
    def exception(self, message: str, *args, **kwargs) -> None:
        """记录异常日志
        
        Args:
            message: 日志消息
            *args: 位置参数
            **kwargs: 关键字参数
        """
        self.logger.exception(message, *args, **kwargs)
    
    def set_level(self, level: str) -> None:
        """设置日志级别
        
        Args:
            level: 日志级别
        """
        self.logger.setLevel(getattr(logging, level))
    
    def get_logger(self) -> logging.Logger:
        """获取底层logger对象
        
        Returns:
            logging.Logger对象
        """
        return self.logger


# 创建全局日志对象
logger = Logger()


# 导出日志函数
debug = logger.debug
info = logger.info
warning = logger.warning
error = logger.error
critical = logger.critical
exception = logger.exception
set_level = logger.set_level

def get_logger(name: Optional[str] = None) -> Logger:
    """获取日志对象
    
    Args:
        name: 日志名称
        
    Returns:
        Logger对象
    """
    if name:
        return Logger(name)
    return logger
   