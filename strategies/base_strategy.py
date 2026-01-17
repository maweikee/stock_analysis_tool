from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Any, Optional
import pandas as pd
from loguru import logger

from data.models import StockData, Signal

@dataclass
class StrategyResult:
    """策略分析结果"""
    signals: List[Signal]  # 交易信号
    indicators: Dict[str, pd.Series]  # 技术指标
    parameters: Dict[str, Any]  # 使用的参数
    performance: Dict[str, float]  # 性能指标

    def to_dict(self) -> Dict[str, Any]:
        return {
            'signals': [s.to_dict() for s in self.signals],
            'indicators': {
                name: series.to_dict()
                for name, series in self.indicators.items()
            },
            'parameters': self.parameters,
            'performance': self.performance
        }

class BaseStrategy(ABC):
    """策略基类"""

    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.parameters = self.get_default_parameters()

    @abstractmethod
    def get_default_parameters(self) -> Dict[str, Any]:
        """获取默认参数"""
        pass

    @abstractmethod
    def calculate_indicators(self, data: pd.DataFrame) -> Dict[str, pd.Series]:
        """计算技术指标"""
        pass

    @abstractmethod
    def generate_signals(self, data: pd.DataFrame,
                         indicators: Dict[str, pd.Series]) -> List[Signal]:
        """生成交易信号"""
        pass

    def analyze(self, stock_data: StockData) -> StrategyResult:
        """分析股票数据"""
        logger.info(f"执行策略分析: {self.name} - {stock_data.symbol}")

        # 计算指标
        indicators = self.calculate_indicators(stock_data.data)

        # 生成信号
        signals = self.generate_signals(stock_data.data, indicators)

        # 评估性能
        performance = self.evaluate_performance(
            stock_data.data, signals, indicators
        )

        return StrategyResult(
            signals=signals,
            indicators=indicators,
            parameters=self.parameters.copy(),
            performance=performance
        )

    def update_parameters(self, new_params: Dict[str, Any]):
        """更新策略参数"""
        for key, value in new_params.items():
            if key in self.parameters:
                old_value = self.parameters[key]
                self.parameters[key] = value
                logger.info(f"更新参数 {key}: {old_value} -> {value}")
            else:
                logger.warning(f"忽略未知参数: {key}")

    def evaluate_performance(self, data: pd.DataFrame, signals: List[Signal],
                             indicators: Dict[str, pd.Series]) -> Dict[str, float]:
        """评估策略性能"""
        if not signals:
            return {
                'signal_count': 0,
                'buy_count': 0,
                'sell_count': 0,
                'win_rate': 0.0
            }

        buy_signals = [s for s in signals if s.type == 'buy']
        sell_signals = [s for s in signals if s.type == 'sell']

        return {
            'signal_count': len(signals),
            'buy_count': len(buy_signals),
            'sell_count': len(sell_signals),
            'buy_ratio': len(buy_signals) / len(signals) if signals else 0.0
        }