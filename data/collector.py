import pandas as pd
import akshare as ak
import yfinance as yf
from datetime import datetime, timedelta
import time
from typing import Optional, Dict, Any
import cachetools
from loguru import logger

from .models import StockData


class DataCollector:
    """数据收集器"""

    def __init__(self, cache_ttl: int = 3600):
        self.cache = cachetools.TTLCache(maxsize=100, ttl=cache_ttl)

    def get_stock_data(self, symbol: str, start_date: str,
                       end_date: str, period: str = "daily") -> StockData:
        """获取股票数据（支持A股和美股）"""
        cache_key = f"{symbol}_{start_date}_{end_date}_{period}"

        if cache_key in self.cache:
            logger.info(f"从缓存获取数据: {symbol}")
            return self.cache[cache_key]

        # 判断是A股还是美股
        if self._is_a_share(symbol):
            data = self._get_a_share_data(symbol, start_date, end_date, period)
        else:
            data = self._get_yfinance_data(symbol, start_date, end_date, period)

        stock_data = StockData(
            symbol=symbol,
            data=data,
            period=period,
            start_date=start_date,
            end_date=end_date
        )

        self.cache[cache_key] = stock_data
        return stock_data

    def _is_a_share(self, symbol: str) -> bool:
        """判断是否为A股"""
        # 强制只使用A股，避免yfinance问题
        return True  # 临时修改，只处理A股


    def _get_a_share_data(self, symbol: str, start_date: str,
                          end_date: str, period: str) -> pd.DataFrame:
        """获取A股数据（使用akshare）"""
        try:
            # 处理代码格式
            if symbol.startswith(('SH', 'SZ')):
                code = symbol[2:]  # 去掉前缀
            else:
                code = symbol

            # 获取数据
            df = ak.stock_zh_a_hist(
                symbol=code,
                period=period,
                start_date=start_date,
                end_date=end_date,
                adjust="qfq"  # 前复权
            )

            # 调试：打印列名查看实际结构
            print(f"数据列名: {df.columns.tolist()}")
            print(f"数据形状: {df.shape}")
            print(f"前几行数据:\n{df.head()}")

            # 尝试不同的列名映射
            column_mappings = [
                # 新版本可能的列名
                {
                    '日期': 'date',
                    '开盘': 'open',
                    '收盘': 'close',
                    '最高': 'high',
                    '最低': 'low',
                    '成交量': 'volume',
                    '成交额': 'amount',
                    '振幅': 'amplitude',
                    '涨跌幅': 'change_pct',
                    '涨跌额': 'change',
                    '换手率': 'turnover'
                },
                # 英文列名可能
                {
                    'date': 'date',
                    'open': 'open',
                    'close': 'close',
                    'high': 'high',
                    'low': 'low',
                    'volume': 'volume',
                    'amount': 'amount',
                    'amplitude': 'amplitude',
                    'change_pct': 'change_pct',
                    'change': 'change',
                    'turnover': 'turnover'
                }
            ]

            # 尝试重命名列
            for mapping in column_mappings:
                rename_dict = {}
                for old_col, new_col in mapping.items():
                    if old_col in df.columns:
                        rename_dict[old_col] = new_col

                if rename_dict:
                    df = df.rename(columns=rename_dict)
                    break

            # 确保date列存在
            if 'date' not in df.columns:
                # 尝试找到日期列
                date_columns = [col for col in df.columns if 'date' in col.lower() or '日期' in col]
                if date_columns:
                    df = df.rename(columns={date_columns[0]: 'date'})
                else:
                    # 如果没有date列，使用索引
                    df['date'] = pd.date_range(start=start_date, periods=len(df), freq='D')

            # 转换日期格式
            df['date'] = pd.to_datetime(df['date'])
            df.set_index('date', inplace=True)

            # 确保必要的列存在
            required_columns = ['open', 'high', 'low', 'close', 'volume']
            for col in required_columns:
                if col not in df.columns:
                    # 尝试找到对应的列
                    possible_names = {
                        'open': ['open', '开盘', 'Open'],
                        'high': ['high', '最高', 'High'],
                        'low': ['low', '最低', 'Low'],
                        'close': ['close', '收盘', 'Close'],
                        'volume': ['volume', '成交量', 'Volume', '成交额']
                    }

                    for possible in possible_names[col]:
                        if possible in df.columns:
                            df = df.rename(columns={possible: col})
                            break

            return df

        except Exception as e:
            logger.error(f"获取A股数据失败 {symbol}: {e}")
            import traceback
            logger.error(traceback.format_exc())
            raise


    def _get_yfinance_data(self, symbol: str, start_date: str,
                           end_date: str, period: str) -> pd.DataFrame:
        """获取美股数据（使用yfinance）"""
        # 暂时返回空数据或抛出异常
        raise NotImplementedError("美股数据功能暂时不可用，请使用A股")


    def get_multi_stock_data(self, symbols: list, **kwargs) -> Dict[str, StockData]:
        """获取多只股票数据"""
        results = {}
        for symbol in symbols:
            try:
                results[symbol] = self.get_stock_data(symbol, **kwargs)
                logger.info(f"已获取 {symbol} 数据")
            except Exception as e:
                logger.error(f"获取 {symbol} 数据失败: {e}")
        return results
