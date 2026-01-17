"""
策略默认参数配置
"""

# 策略参数范围定义（用于参数调整）
STRATEGY_PARAM_RANGES = {
    "moving_average": {
        "fast_period": {"min": 3, "max": 50, "step": 1, "default": 5},
        "slow_period": {"min": 10, "max": 200, "step": 1, "default": 20},
        "threshold": {"min": 0.0, "max": 0.1, "step": 0.001, "default": 0.01}
    },
    "rsi": {
        "period": {"min": 5, "max": 30, "step": 1, "default": 14},
        "overbought": {"min": 60, "max": 90, "step": 1, "default": 70},
        "oversold": {"min": 10, "max": 40, "step": 1, "default": 30}
    },
    "macd": {
        "fast_period": {"min": 5, "max": 20, "step": 1, "default": 12},
        "slow_period": {"min": 15, "max": 40, "step": 1, "default": 26},
        "signal_period": {"min": 5, "max": 15, "step": 1, "default": 9}
    }
}

# 策略描述
STRATEGY_DESCRIPTIONS = {
    "moving_average": {
        "name": "移动平均线策略",
        "description": "基于快速和慢速移动平均线的交叉产生交易信号",
        "category": "趋势跟踪"
    },
    "rsi": {
        "name": "RSI相对强弱指数策略",
        "description": "基于RSI超买超卖水平的反转策略",
        "category": "动量反转"
    },
    "macd": {
        "name": "MACD策略",
        "description": "基于MACD指标的金叉死叉信号",
        "category": "趋势动量"
    }
}