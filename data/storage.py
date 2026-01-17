import pandas as pd
import json
import pickle
from pathlib import Path
from typing import Any, Dict, Optional
from loguru import logger

from config.settings import DATA_DIR

class DataStorage:
    """数据存储管理器"""

    def __init__(self, base_dir: Path = DATA_DIR):
        self.base_dir = base_dir

    def save_stock_data(self, stock_data, filename: str = None):
        """保存股票数据"""
        if filename is None:
            filename = f"{stock_data.symbol}_{stock_data.start_date}_{stock_data.end_date}.pkl"

        filepath = self.base_dir / "stock_data" / filename
        filepath.parent.mkdir(exist_ok=True)

        with open(filepath, 'wb') as f:
            pickle.dump(stock_data, f)

        logger.info(f"数据已保存: {filepath}")

    def load_stock_data(self, filename: str):
        """加载股票数据"""
        filepath = self.base_dir / "stock_data" / filename

        if not filepath.exists():
            logger.error(f"文件不存在: {filepath}")
            return None

        with open(filepath, 'rb') as f:
            return pickle.load(f)

    def save_strategy_results(self, results: Dict[str, Any], strategy_name: str):
        """保存策略结果"""
        timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{strategy_name}_{timestamp}.json"

        filepath = self.base_dir / "strategy_results" / filename
        filepath.parent.mkdir(exist_ok=True)

        # 转换数据为可序列化格式
        serializable_results = self._make_serializable(results)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(serializable_results, f, ensure_ascii=False, indent=2)

        logger.info(f"策略结果已保存: {filepath}")
        return filepath

    def _make_serializable(self, obj: Any) -> Any:
        """将对象转换为可JSON序列化的格式"""
        if isinstance(obj, pd.DataFrame):
            return {
                '__type__': 'DataFrame',
                'data': obj.to_dict(orient='records'),
                'index': obj.index.tolist()
            }
        elif isinstance(obj, pd.Series):
            return {
                '__type__': 'Series',
                'data': obj.to_dict(),
                'index': obj.index.tolist()
            }
        elif isinstance(obj, dict):
            return {k: self._make_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._make_serializable(item) for item in obj]
        else:
            return obj