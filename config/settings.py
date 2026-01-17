import os
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

# 数据存储路径
DATA_DIR = BASE_DIR / "data_storage"
DATA_DIR.mkdir(exist_ok=True)

# 缓存路径
CACHE_DIR = DATA_DIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)

# 策略配置路径
STRATEGY_DIR = DATA_DIR / "strategies"
STRATEGY_DIR.mkdir(exist_ok=True)

# 日志配置
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

# 数据源配置
DATA_SOURCES = {
    "akshare": {
        "enabled": True,
        "timeout": 10,
        "retry_times": 3
    },
    "yfinance": {
        "enabled": True,
        "timeout": 10
    }
}

# 默认分析参数
DEFAULT_ANALYSIS = {
    "start_date": "2020-01-01",
    "end_date": "2023-12-31",
    "period": "daily"
}

# 策略默认配置
STRATEGY_CONFIG = {
    "moving_average": {
        "fast_period": 5,
        "slow_period": 20,
        "signal_type": "crossover"
    },
    "rsi": {
        "period": 14,
        "overbought": 70,
        "oversold": 30
    }
}