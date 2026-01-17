from typing import Dict, List, Any, Optional
import pandas as pd
from loguru import logger

from .base_strategy import BaseStrategy, StrategyResult
from .registry import StrategyRegistry
from data.models import StockData

class StrategyManager:
    """策略管理器"""

    def __init__(self):
        self.registry = StrategyRegistry()
        self.strategies: Dict[str, BaseStrategy] = {}
        self.results: Dict[str, Dict[str, StrategyResult]] = {}

    def register_strategy(self, strategy: BaseStrategy):
        """注册策略"""
        self.strategies[strategy.name] = strategy
        self.registry.register(strategy)
        logger.info(f"注册策略: {strategy.name}")

    def load_strategies(self):
        """加载所有可用策略"""
        # 这里可以自动发现和加载策略
        from .moving_average import MovingAverageStrategy
        from .rsi_strategy import RSIStrategy
        # from .macd_strategy import MACDStrategy

        strategies = [
            MovingAverageStrategy(),
            RSIStrategy(),
            # MACDStrategy()
        ]

        for strategy in strategies:
            self.register_strategy(strategy)

    def analyze_stock(self, stock_data: StockData,
                      strategy_names: Optional[List[str]] = None,
                      params_dict: Optional[Dict[str, Dict[str, Any]]] = None) -> Dict[str, StrategyResult]:
        """分析单只股票（多策略并行）"""
        logger.info(f"开始分析股票: {stock_data.symbol}")

        if not self.strategies:
            self.load_strategies()

        # 确定要分析的策略
        if strategy_names is None:
            strategy_names = list(self.strategies.keys())

        results = {}

        for strategy_name in strategy_names:
            if strategy_name not in self.strategies:
                logger.warning(f"策略未找到: {strategy_name}")
                continue

            strategy = self.strategies[strategy_name]

            # 应用自定义参数
            if params_dict and strategy_name in params_dict:
                strategy.update_parameters(params_dict[strategy_name])

            # 执行分析
            try:
                result = strategy.analyze(stock_data)
                results[strategy_name] = result
                logger.info(f"策略 {strategy_name} 分析完成: {len(result.signals)} 个信号")
            except Exception as e:
                logger.error(f"策略 {strategy_name} 分析失败: {e}")

        # 保存结果
        if stock_data.symbol not in self.results:
            self.results[stock_data.symbol] = {}

        self.results[stock_data.symbol].update(results)

        return results

    def update_strategy_params(self, strategy_name: str,
                               new_params: Dict[str, Any]) -> bool:
        """更新策略参数"""
        if strategy_name not in self.strategies:
            logger.error(f"策略不存在: {strategy_name}")
            return False

        try:
            self.strategies[strategy_name].update_parameters(new_params)
            logger.info(f"已更新策略 {strategy_name} 的参数")
            return True
        except Exception as e:
            logger.error(f"更新参数失败: {e}")
            return False

    def compare_strategies(self, stock_symbol: str) -> pd.DataFrame:
        """对比不同策略的性能"""
        if stock_symbol not in self.results:
            logger.error(f"没有找到 {stock_symbol} 的分析结果")
            return pd.DataFrame()

        comparison_data = []

        for strategy_name, result in self.results[stock_symbol].items():
            comparison_data.append({
                'strategy': strategy_name,
                'signal_count': len(result.signals),
                'buy_count': sum(1 for s in result.signals if s.type == 'buy'),
                'sell_count': sum(1 for s in result.signals if s.type == 'sell'),
                **result.performance
            })

        return pd.DataFrame(comparison_data)