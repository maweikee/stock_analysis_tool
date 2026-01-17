#!/usr/bin/env python3
"""
测试akshare数据格式和修复数据收集器
"""
import sys
import os
import pandas as pd
import akshare as ak
from datetime import datetime, timedelta
import traceback

# 添加项目路径
sys.path.append('.')

def test_akshare_direct():
    """直接测试akshare"""
    print("="*70)
    print("直接测试 akshare.stock_zh_a_hist() 函数")
    print("="*70)

    # 测试不同的股票代码
    test_cases = [
        ("000001", "平安银行"),
        ("000002", "万科A"),
        ("603986", "测试股票"),
        ("600519", "贵州茅台")
    ]

    for code, name in test_cases:
        print(f"\n🔍 测试 {code} ({name})")
        print("-" * 50)

        try:
            # 获取数据
            df = ak.stock_zh_a_hist(
                symbol=code,
                period="daily",
                start_date="2024-01-01",
                end_date="2024-01-10",
                adjust="qfq"
            )

            # 显示信息
            print(f"✅ 获取成功")
            print(f"   数据形状: {df.shape}")
            print(f"   列名: {list(df.columns)}")
            print(f"   列数据类型:")
            for col in df.columns:
                print(f"     - {col}: {df[col].dtype}")

            print(f"   前3行数据:")
            print(df.head(3).to_string())

            # 检查是否有'date'或'日期'列
            date_cols = [col for col in df.columns if 'date' in str(col).lower() or '日期' in str(col)]
            if date_cols:
                print(f"   发现日期列: {date_cols}")
            else:
                print(f"   ⚠️ 未发现明显的日期列")

        except Exception as e:
            print(f"❌ 获取失败: {e}")
            print(traceback.format_exc())

def test_with_column_mapping():
    """测试列名映射"""
    print("\n" + "="*70)
    print("测试列名自动映射")
    print("="*70)

    # 获取一个样本数据
    try:
        df = ak.stock_zh_a_hist(
            symbol="000001",
            period="daily",
            start_date="2024-01-01",
            end_date="2024-01-05",
            adjust="qfq"
        )

        print("原始数据列名:")
        for i, col in enumerate(df.columns, 1):
            print(f"  {i:2}. '{col}' (类型: {type(col).__name__})")

        # 尝试自动映射
        print("\n尝试自动映射:")
        column_map = {}

        # 查找可能的日期列
        date_keywords = ['日期', 'date', '时间', 'time']
        for col in df.columns:
            col_str = str(col)
            for keyword in date_keywords:
                if keyword in col_str.lower():
                    column_map[col] = 'date'
                    print(f"  '{col}' → 'date'")
                    break

        # 查找价格列
        price_mappings = [
            ('开盘', 'open'),
            ('收盘', 'close'),
            ('最高', 'high'),
            ('最低', 'low'),
            ('成交量', 'volume'),
            ('成交额', 'amount'),
            ('涨跌幅', 'change_pct')
        ]

        for chinese, english in price_mappings:
            for col in df.columns:
                if chinese in str(col):
                    column_map[col] = english
                    print(f"  '{col}' → '{english}'")
                    break

        print(f"\n总共映射 {len(column_map)} 个列")

        if column_map:
            # 应用映射
            df_mapped = df.rename(columns=column_map)
            print("\n映射后的列名:", list(df_mapped.columns))

            # 尝试转换为标准格式
            if 'date' in df_mapped.columns:
                try:
                    df_mapped['date'] = pd.to_datetime(df_mapped['date'])
                    print("✅ 成功转换日期列")
                except:
                    print("❌ 转换日期列失败")

    except Exception as e:
        print(f"测试失败: {e}")

def test_akshare_version():
    """检查akshare版本"""
    print("\n" + "="*70)
    print("检查环境和版本")
    print("="*70)

    try:
        import pkg_resources
        version = pkg_resources.get_distribution("akshare").version
        print(f"akshare版本: {version}")
    except:
        print("无法获取akshare版本")

    print(f"pandas版本: {pd.__version__}")
    print(f"Python版本: {sys.version}")

def test_fix_solution():
    """测试修复方案"""
    print("\n" + "="*70)
    print("测试修复方案")
    print("="*70)

    # 获取数据
    try:
        df = ak.stock_zh_a_hist(
            symbol="000001",
            period="daily",
            start_date="2024-01-01",
            end_date="2024-01-05",
            adjust="qfq"
        )

        print("方法1: 直接查看数据结构")
        print(f"列: {[str(col) for col in df.columns]}")
        print(f"索引: {df.index}")
        print(f"数据类型: {type(df)}")

        print("\n方法2: 转换为字典查看")
        print(df.iloc[0].to_dict())

        print("\n方法3: 列名类型")
        for col in df.columns:
            print(f"  '{col}' - 类型: {type(col)}, 值类型: {type(df[col].iloc[0])}")

    except Exception as e:
        print(f"测试失败: {e}")

def create_fixed_collector():
    """根据测试结果创建修复的collector"""
    print("\n" + "="*70)
    print("创建修复的collector.py")
    print("="*70)

    # 先获取一个样本数据来确定列名
    try:
        df = ak.stock_zh_a_hist(
            symbol="000001",
            period="daily",
            start_date="20260101",
            end_date="20260116",
            adjust="qfq"
        )

        print("实际数据列名结构:")
        print(df.columns.tolist())

        # 生成修复代码
        fix_code = '''
# 修复方案:
# 在你的 data/collector.py 中，修改 _get_a_share_data 方法：

def _get_a_share_data_fixed(self, symbol: str, start_date: str, 
                           end_date: str, period: str) -> pd.DataFrame:
    """获取A股数据（修复版）"""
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
        
        # 打印调试信息
        print(f"原始列名: {df.columns.tolist()}")
        
        # 根据实际列名重命名
        column_rename = {}
        
        # 查找并重命名列（根据你的测试结果调整）
        for col in df.columns:
            col_str = str(col)
            if '日期' in col_str:
                column_rename[col] = 'date'
            elif '开盘' in col_str:
                column_rename[col] = 'open'
            elif '收盘' in col_str:
                column_rename[col] = 'close'
            elif '最高' in col_str:
                column_rename[col] = 'high'
            elif '最低' in col_str:
                column_rename[col] = 'low'
            elif '成交量' in col_str:
                column_rename[col] = 'volume'
        
        if column_rename:
            df = df.rename(columns=column_rename)
        
        # 确保date列存在
        if 'date' not in df.columns and len(df.columns) > 0:
            # 使用第一列作为日期
            df = df.rename(columns={df.columns[0]: 'date'})
        
        # 转换日期
        df['date'] = pd.to_datetime(df['date'])
        df.set_index('date', inplace=True)
        
        return df
        
    except Exception as e:
        logger.error(f"获取A股数据失败 {symbol}: {e}")
        raise
'''

        print(fix_code)

        # 根据实际列名生成具体映射
        actual_columns = df.columns.tolist()
        print("\n具体映射建议:")
        for i, col in enumerate(actual_columns):
            col_str = str(col)
            mapping = "?"

            if any(keyword in col_str for keyword in ['日期', 'date']):
                mapping = "'date'"
            elif any(keyword in col_str for keyword in ['开盘', 'open']):
                mapping = "'open'"
            elif any(keyword in col_str for keyword in ['收盘', 'close']):
                mapping = "'close'"
            elif any(keyword in col_str for keyword in ['最高', 'high']):
                mapping = "'high'"
            elif any(keyword in col_str for keyword in ['最低', 'low']):
                mapping = "'low'"
            elif any(keyword in col_str for keyword in ['成交量', 'volume']):
                mapping = "'volume'"
            elif any(keyword in col_str for keyword in ['成交额', 'amount']):
                mapping = "'amount'"
            elif any(keyword in col_str for keyword in ['涨跌幅', 'change']):
                mapping = "'change_pct'"

            print(f"    column_rename['{col}'] = {mapping}")

    except Exception as e:
        print(f"创建修复失败: {e}")

def main():
    """主函数"""
    print("\n" + "="*70)
    print("akshare数据格式测试工具")
    print("="*70)

    # 检查akshare是否可用
    try:
        import akshare
        print("✅ akshare 已安装")
    except ImportError:
        print("❌ akshare 未安装")
        print("请运行: pip install akshare")
        return

    # 运行测试
    test_akshare_version()
    test_akshare_direct()
    test_with_column_mapping()
    test_fix_solution()
    create_fixed_collector()

    print("\n" + "="*70)
    print("测试完成")
    print("="*70)
    print("\n📋 根据上面的测试结果：")
    print("1. 查看 '原始列名' 列表")
    print("2. 根据 '具体映射建议' 修改 data/collector.py")
    print("3. 或者告诉我测试结果，我帮你修复")

if __name__ == "__main__":
    main()