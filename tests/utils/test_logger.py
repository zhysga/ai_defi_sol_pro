"""日志模块测试"""

import sys
import os
import logging

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from ai_defi_sol_pro.utils.logger import (
    Logger,
    logger as global_logger,
    debug, info, warning, error, critical, exception, set_level, get_logger
)


def test_logger_initialization():
    """测试日志初始化"""
    # 测试全局日志对象
    assert global_logger is not None
    assert isinstance(global_logger, Logger)
    
    # 测试创建新的日志对象
    custom_logger = Logger(name="test_logger", level="DEBUG")
    assert custom_logger is not None
    assert isinstance(custom_logger, Logger)
    assert custom_logger.logger.name == "test_logger"


def test_logger_levels():
    """测试日志级别"""
    test_logger = Logger(name="test_levels", level="INFO")
    
    # 测试设置日志级别
    test_logger.set_level("DEBUG")
    assert test_logger.logger.level == logging.DEBUG
    
    test_logger.set_level("WARNING")
    assert test_logger.logger.level == logging.WARNING
    
    test_logger.set_level("ERROR")
    assert test_logger.logger.level == logging.ERROR


def test_logger_functions():
    """测试日志函数"""
    # 测试全局日志函数
    assert callable(debug)
    assert callable(info)
    assert callable(warning)
    assert callable(error)
    assert callable(critical)
    assert callable(exception)
    assert callable(set_level)
    
    # 测试日志函数不会抛出异常
    debug("This is a debug message")
    info("This is an info message")
    warning("This is a warning message")
    error("This is an error message")
    critical("This is a critical message")
    try:
        raise ValueError("Test exception")
    except ValueError:
        exception("This is an exception message")


def test_get_logger():
    """测试获取日志对象"""
    # 测试获取全局日志对象
    logger1 = get_logger()
    assert logger1 is global_logger
    
    # 测试获取自定义日志对象
    logger2 = get_logger(name="test_get_logger")
    assert logger2 is not global_logger
    assert logger2.logger.name == "test_get_logger"
    assert isinstance(logger2, Logger)
