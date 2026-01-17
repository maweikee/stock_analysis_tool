"""
策略注册表
"""
from typing import Dict, Type
from .base_strategy import BaseStrategy

class StrategyRegistry:
    """策略注册表"""

    def __init__(self):
        self._strategies: Dict[str, Type[BaseStrategy]] = {}

    def register(self, strategy_class: Type[BaseStrategy]):
        """注册策略类"""
        self._strategies[strategy_class.name] = strategy_class

    def get_strategy_class(self, name: str):
        """获取策略类"""
        return self._strategies.get(name)

    def list_strategies(self):
        """列出所有策略"""
        return list(self._strategies.keys())