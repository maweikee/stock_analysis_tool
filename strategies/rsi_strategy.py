import pandas as pd
import numpy as np
from typing import Dict, List, Any
from loguru import logger

from .base_strategy import BaseStrategy, StrategyResult, Signal

class RSIStrategy(BaseStrategy):
    """RSI策略"""

    def __init__(self):
        super().__init__(
            name="rsi",
            description="基于RSI超买超卖的反转策略"
        )

    def get_default_parameters(self) -> Dict[str, Any]:
        return {
            'period': 14,
            'overbought': 70,
            'oversold': 30,
            'exit_level': 50
        }

    def calculate_indicators(self, data: pd.DataFrame) -> Dict[str, pd.Series]:
        """计算RSI指标"""
        period = self.parameters['period']

        # 计算价格变化
        delta = data['close'].diff()

        # 分离上涨和下跌
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)

        # 计算平均增益和平均损失
        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()

        # 计算RS和RSI
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

        return {
            'rsi': rsi,
            'overbought_line': pd.Series([self.parameters['overbought']] * len(data), index=data.index),
            'oversold_line': pd.Series([self.parameters['oversold']] * len(data), index=data.index),
            'exit_line': pd.Series([self.parameters['exit_level']] * len(data), index=data.index)
        }

    def generate_signals(self, data: pd.DataFrame,
                         indicators: Dict[str, pd.Series]) -> List[Signal]:
        """生成交易信号"""
        signals = []
        rsi = indicators['rsi']
        overbought = self.parameters['overbought']
        oversold = self.parameters['oversold']

        # 状态追踪
        in_position = False
        entry_price = 0

        for i in range(1, len(data)):
            date = data.index[i]
            current_close = data['close'].iloc[i]
            current_rsi = rsi.iloc[i]

            if pd.isna(current_rsi):
                continue

            # 超卖区域：买入信号
            if not in_position and current_rsi <= oversold:
                # RSI开始回升
                if i > 0 and rsi.iloc[i-1] <= current_rsi:
                    strength = (oversold - current_rsi) / oversold
                    signal = Signal(
                        type='buy',
                        date=date.strftime('%Y-%m-%d'),
                        price=current_close,
                        strength=min(1.0, strength),
                        description=f"RSI超卖: {current_rsi:.1f}"
                    )
                    signals.append(signal)
                    in_position = True
                    entry_price = current_close

            # 超买区域：卖出信号
            elif in_position and current_rsi >= overbought:
                # RSI开始回落
                if i > 0 and rsi.iloc[i-1] >= current_rsi:
                    strength = (current_rsi - overbought) / (100 - overbought)
                    signal = Signal(
                        type='sell',
                        date=date.strftime('%Y-%m-%d'),
                        price=current_close,
                        strength=min(1.0, strength),
                        description=f"RSI超买: {current_rsi:.1f}"
                    )
                    signals.append(signal)
                    in_position = False

        logger.info(f"生成 {len(signals)} 个交易信号")
        return signals