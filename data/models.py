from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Dict, Any
import pandas as pd

@dataclass
class StockData:
    """股票数据模型"""
    symbol: str
    data: pd.DataFrame
    period: str = "daily"
    start_date: Optional[str] = None
    end_date: Optional[str] = None

    @property
    def latest_price(self) -> float:
        """最新价格"""
        if self.data.empty:
            return 0.0
        return float(self.data['close'].iloc[-1])

    @property
    def dates(self) -> List[str]:
        """日期列表"""
        return self.data.index.tolist()

    def get_slice(self, start: str, end: str) -> 'StockData':
        """获取数据切片"""
        mask = (self.data.index >= start) & (self.data.index <= end)
        sliced_data = self.data[mask].copy()
        return StockData(
            symbol=self.symbol,
            data=sliced_data,
            period=self.period,
            start_date=start,
            end_date=end
        )

@dataclass
class Signal:
    """交易信号"""
    type: str  # 'buy' or 'sell'
    date: str
    price: float
    strength: float = 1.0  # 信号强度 0-1
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            'type': self.type,
            'date': self.date,
            'price': self.price,
            'strength': self.strength,
            'description': self.description
        }