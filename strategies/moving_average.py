import pandas as pd
import numpy as np
from typing import Dict, List, Any
from loguru import logger

from .base_strategy import BaseStrategy, StrategyResult, Signal


class MovingAverageStrategy(BaseStrategy):
    """移动平均线策略"""

    def __init__(self):
        super().__init__(
            name="moving_average",
            description="基于快速和慢速移动平均线的交叉策略"
        )

    def get_default_parameters(self) -> Dict[str, Any]:
        return {
            'fast_period': 5,
            'slow_period': 20,
            'threshold': 0.01,  # 交叉阈值
            'min_trend_length': 3  # 最小趋势长度
        }

    def calculate_indicators(self, data: pd.DataFrame) -> Dict[str, pd.Series]:
        """计算移动平均线"""
        fast_period = self.parameters['fast_period']
        slow_period = self.parameters['slow_period']

        fast_ma = data['close'].rolling(window=fast_period).mean()
        slow_ma = data['close'].rolling(window=slow_period).mean()

        # 计算距离百分比
        distance_pct = (fast_ma - slow_ma) / slow_ma * 100

        return {
            'fast_ma': fast_ma,
            'slow_ma': slow_ma,
            'ma_distance': distance_pct
        }

    def generate_signals(self, data: pd.DataFrame,
                         indicators: Dict[str, pd.Series]) -> List[Signal]:
        """生成交易信号"""
        signals = []
        fast_ma = indicators['fast_ma']
        slow_ma = indicators['slow_ma']
        threshold = self.parameters['threshold']

        for i in range(1, len(data)):
            date = data.index[i]
            current_close = data['close'].iloc[i]

            # 检查数据是否有效
            if pd.isna(fast_ma.iloc[i-1]) or pd.isna(slow_ma.iloc[i-1]):
                continue

            # 金叉信号：快线上穿慢线
            if (fast_ma.iloc[i-1] <= slow_ma.iloc[i-1] * (1 + threshold) and
                    fast_ma.iloc[i] > slow_ma.iloc[i] * (1 + threshold)):

                # 计算信号强度（基于距离）
                strength = min(1.0, (fast_ma.iloc[i] - slow_ma.iloc[i]) / slow_ma.iloc[i] / 0.1)

                signal = Signal(
                    type='buy',
                    date=date.strftime('%Y-%m-%d'),
                    price=current_close,
                    strength=strength,
                    description=f"MA金叉: {self.parameters['fast_period']}/{self.parameters['slow_period']}"
                )
                signals.append(signal)

            # 死叉信号：快线下穿慢线
            elif (fast_ma.iloc[i-1] >= slow_ma.iloc[i-1] * (1 - threshold) and
                  fast_ma.iloc[i] < slow_ma.iloc[i] * (1 - threshold)):

                strength = min(1.0, (slow_ma.iloc[i] - fast_ma.iloc[i]) / slow_ma.iloc[i] / 0.1)

                signal = Signal(
                    type='sell',
                    date=date.strftime('%Y-%m-%d'),
                    price=current_close,
                    strength=strength,
                    description=f"MA死叉: {self.parameters['fast_period']}/{self.parameters['slow_period']}"
                )
                signals.append(signal)

        logger.info(f"生成 {len(signals)} 个交易信号")
        return signals