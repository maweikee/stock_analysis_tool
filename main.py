#!/usr/bin/env python3
"""
股票分析工具 - 完整本地版
支持：数据获取、多策略分析、参数调整、可视化图表
"""
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from loguru import logger
import matplotlib.pyplot as plt
import matplotlib

matplotlib.use('TkAgg')  # 使用交互式后端

# 添加项目路径
sys.path.append('.')

from config.settings import DEFAULT_ANALYSIS
from data.collector import DataCollector
from strategies.manager import StrategyManager
from strategies.moving_average import MovingAverageStrategy
from strategies.rsi_strategy import RSIStrategy


class StockAnalysisApp:
    """股票分析应用主类"""

    def __init__(self):
        self.setup_logger()
        self.data_collector = DataCollector()
        self.strategy_manager = StrategyManager()
        self.current_stock_data = None
        self.current_results = {}

    def setup_logger(self):
        """配置日志"""
        logger.remove()  # 移除默认配置
        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level="INFO",
            colorize=True
        )
        logger.add(
            "logs/app.log",
            rotation="1 day",
            retention="30 days",
            level="DEBUG",
            encoding="utf-8"
        )

    def get_user_input(self) -> Dict[str, Any]:
        """获取用户输入"""
        print("\n" + "=" * 60)
        print("📈 股票策略分析工具")
        print("=" * 60)

        # 股票代码
        symbol = input("\n请输入股票代码 (默认: 000001 平安银行): ").strip()
        if not symbol:
            symbol = "000001"

        # 时间范围
        print("\n选择分析时间范围:")
        print("1. 最近一年")
        print("2. 最近三年")
        print("3. 自定义时间")

        time_choice = input("请选择 (默认: 1): ").strip()

        end_date = datetime.now().strftime("%Y%m%d")

        if time_choice == "2":
            start_date = (datetime.now() - timedelta(days=365 * 3)).strftime("%Y%m%d")
        elif time_choice == "3":
            start_date = input("请输入开始日期 (YYYYMMDD): ").strip()
            if not start_date:
                start_date = (datetime.now() - timedelta(days=365)).strftime("%Y%m%d")
        else:
            start_date = (datetime.now() - timedelta(days=365)).strftime("%Y%m%d")

        # 策略选择
        print("\n请选择要使用的策略 (可多选，用逗号分隔):")
        print("1. 移动平均线策略 (MA)")
        print("2. RSI策略")
        print("3. 全部策略")

        strategy_choice = input("请选择 (默认: 3): ").strip()

        if strategy_choice == "1":
            strategy_names = ["moving_average"]
        elif strategy_choice == "2":
            strategy_names = ["rsi"]
        else:
            strategy_names = ["moving_average", "rsi"]

        return {
            "symbol": symbol,
            "start_date": start_date,
            "end_date": end_date,
            "strategy_names": strategy_names
        }

    def collect_data(self, symbol: str, start_date: str, end_date: str) -> bool:
        """收集股票数据"""
        try:
            logger.info(f"获取股票数据: {symbol} [{start_date} 到 {end_date}]")

            self.current_stock_data = self.data_collector.get_stock_data(
                symbol=symbol,
                start_date=start_date,
                end_date=end_date,
                period="daily"
            )

            if self.current_stock_data.data.empty:
                logger.error(f"未获取到 {symbol} 的数据")
                return False

            logger.info(f"成功获取 {symbol} 数据")
            logger.info(f"数据量: {len(self.current_stock_data.data)} 条")
            logger.info(
                f"时间范围: {self.current_stock_data.data.index[0]} 到 {self.current_stock_data.data.index[-1]}")
            logger.info(
                f"价格范围: {self.current_stock_data.data['close'].min():.2f} - {self.current_stock_data.data['close'].max():.2f}")

            return True

        except Exception as e:
            logger.error(f"获取数据失败: {e}")
            return False

    def run_analysis(self, strategy_names: List[str]) -> bool:
        """运行策略分析"""
        try:
            logger.info(f"开始策略分析: {', '.join(strategy_names)}")

            self.current_results = self.strategy_manager.analyze_stock(
                stock_data=self.current_stock_data,
                strategy_names=strategy_names
            )

            if not self.current_results:
                logger.error("没有生成分析结果")
                return False

            logger.info("策略分析完成")
            return True

        except Exception as e:
            logger.error(f"策略分析失败: {e}")
            return False

    def display_results(self):
        """显示分析结果"""
        print("\n" + "=" * 60)
        print("📊 分析结果汇总")
        print("=" * 60)

        for strategy_name, result in self.current_results.items():
            signals = result.signals
            buy_signals = [s for s in signals if s.type == 'buy']
            sell_signals = [s for s in signals if s.type == 'sell']

            print(f"\n🔹 策略: {strategy_name.upper()}")
            print(f"   描述: {self._get_strategy_description(strategy_name)}")
            print(f"   参数: {result.parameters}")
            print(f"   总信号数: {len(signals)}")
            print(f"   买入信号: {len(buy_signals)}")
            print(f"   卖出信号: {len(sell_signals)}")

            if buy_signals:
                print(f"   📈 最近买入信号:")
                for signal in buy_signals[-3:]:
                    strength_bar = "█" * int(signal.strength * 10)
                    print(f"      {signal.date}: ¥{signal.price:.2f} | 强度: {strength_bar} {signal.strength:.2f}")

            if sell_signals:
                print(f"   📉 最近卖出信号:")
                for signal in sell_signals[-3:]:
                    strength_bar = "█" * int(signal.strength * 10)
                    print(f"      {signal.date}: ¥{signal.price:.2f} | 强度: {strength_bar} {signal.strength:.2f}")

    def _get_strategy_description(self, strategy_name: str) -> str:
        """获取策略描述"""
        descriptions = {
            "moving_average": "基于快速和慢速移动平均线的交叉策略",
            "rsi": "基于RSI超买超卖水平的反转策略"
        }
        return descriptions.get(strategy_name, "未知策略")

    def show_strategy_comparison(self):
        """显示策略对比"""
        if not self.current_results:
            return

        print("\n" + "=" * 60)
        print("📈 策略性能对比")
        print("=" * 60)

        comparison_data = []

        for strategy_name, result in self.current_results.items():
            signals = result.signals
            buy_signals = [s for s in signals if s.type == 'buy']
            sell_signals = [s for s in signals if s.type == 'sell']

            # 简单的绩效评估
            if len(signals) >= 2:
                # 计算假设收益率（简单版）
                returns = []
                for i in range(0, len(signals) - 1, 2):
                    if i + 1 < len(signals):
                        buy_signal = signals[i]
                        sell_signal = signals[i + 1]
                        if buy_signal.type == 'buy' and sell_signal.type == 'sell':
                            returns.append((sell_signal.price - buy_signal.price) / buy_signal.price)

                avg_return = np.mean(returns) * 100 if returns else 0
            else:
                avg_return = 0

            comparison_data.append({
                "策略名称": strategy_name,
                "总信号": len(signals),
                "买入": len(buy_signals),
                "卖出": len(sell_signals),
                "平均收益%": f"{avg_return:.2f}%",
                "信号频率": f"{len(signals) / len(self.current_stock_data.data) * 100:.1f}%"
            })

        # 打印对比表格
        df = pd.DataFrame(comparison_data)
        print("\n" + df.to_string(index=False))

    def plot_analysis_results(self):
        """绘制分析图表"""
        try:
            print("\n" + "=" * 60)
            print("📊 生成分析图表")
            print("=" * 60)

            if not self.current_stock_data or not self.current_results:
                print("没有数据可绘制")
                return

            data = self.current_stock_data.data
            symbol = self.current_stock_data.symbol

            # 创建图表
            fig, axes = plt.subplots(3, 1, figsize=(14, 12), height_ratios=[3, 2, 2])

            # 1. 价格和移动平均线
            ax1 = axes[0]
            ax1.plot(data.index, data['close'], label='收盘价', color='black', alpha=0.7, linewidth=1.5)

            # 计算并绘制移动平均线
            ma5 = data['close'].rolling(window=5).mean()
            ma20 = data['close'].rolling(window=20).mean()
            ax1.plot(data.index, ma5, label='MA5', color='blue', alpha=0.7, linewidth=1)
            ax1.plot(data.index, ma20, label='MA20', color='red', alpha=0.7, linewidth=1)

            # 标记交易信号
            colors = {'buy': 'green', 'sell': 'red'}
            markers = {'buy': '^', 'sell': 'v'}

            for strategy_name, result in self.current_results.items():
                signals = result.signals
                for signal in signals:
                    if signal.date in data.index:
                        price_idx = data.index.get_loc(signal.date)
                        ax1.scatter(
                            data.index[price_idx],
                            data['close'].iloc[price_idx],
                            color=colors[signal.type],
                            marker=markers[signal.type],
                            s=100,
                            alpha=0.7,
                            label=f'{strategy_name}_{signal.type}'
                        )

            ax1.set_title(f'{symbol} 价格走势与交易信号', fontsize=14, fontweight='bold')
            ax1.set_ylabel('价格 (元)', fontsize=12)
            ax1.legend(loc='upper left')
            ax1.grid(True, alpha=0.3)

            # 2. 成交量
            ax2 = axes[1]
            ax2.bar(data.index, data['volume'], color='gray', alpha=0.7)
            ax2.set_ylabel('成交量', fontsize=12)
            ax2.set_title('成交量', fontsize=12)
            ax2.grid(True, alpha=0.3)

            # 3. 技术指标
            ax3 = axes[2]

            # 绘制RSI（如果使用RSI策略）
            if 'rsi' in self.current_results:
                rsi_result = self.current_results['rsi']
                if 'rsi' in rsi_result.indicators:
                    rsi_values = rsi_result.indicators['rsi']
                    ax3.plot(data.index, rsi_values, label='RSI', color='purple', linewidth=1.5)
                    ax3.axhline(y=70, color='red', linestyle='--', alpha=0.5, label='超买线(70)')
                    ax3.axhline(y=30, color='green', linestyle='--', alpha=0.5, label='超卖线(30)')
                    ax3.fill_between(data.index, 30, 70, color='gray', alpha=0.1)
                    ax3.set_ylabel('RSI', fontsize=12)
                    ax3.set_title('RSI指标', fontsize=12)
                    ax3.set_ylim(0, 100)

            ax3.legend(loc='upper left')
            ax3.grid(True, alpha=0.3)

            # 调整布局
            plt.tight_layout()
            plt.show()

            # 保存图表
            save_choice = input("\n是否保存图表？(y/n): ").lower()
            if save_choice == 'y':
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"charts/{symbol}_{timestamp}.png"
                import os
                os.makedirs("charts", exist_ok=True)
                plt.savefig(filename, dpi=300, bbox_inches='tight')
                print(f"图表已保存: {filename}")

        except Exception as e:
            logger.error(f"绘制图表失败: {e}")
            print("图表显示失败，请确保已安装matplotlib且支持图形界面")

    def parameter_adjustment_menu(self):
        """参数调整菜单"""
        if not self.current_results:
            print("请先运行分析")
            return

        print("\n" + "=" * 60)
        print("⚙️ 策略参数调整")
        print("=" * 60)

        while True:
            print("\n选择要调整的策略:")
            strategies = list(self.current_results.keys())
            for i, strategy_name in enumerate(strategies, 1):
                print(f"{i}. {strategy_name}")
            print(f"{len(strategies) + 1}. 返回主菜单")

            try:
                choice = int(input("\n请选择: ").strip())

                if choice == len(strategies) + 1:
                    break

                if 1 <= choice <= len(strategies):
                    strategy_name = strategies[choice - 1]
                    self.adjust_strategy_parameters(strategy_name)
                else:
                    print("无效选择")

            except ValueError:
                print("请输入数字")

    def adjust_strategy_parameters(self, strategy_name: str):
        """调整特定策略的参数"""
        result = self.current_results.get(strategy_name)
        if not result:
            print(f"未找到策略: {strategy_name}")
            return

        current_params = result.parameters
        print(f"\n当前 {strategy_name} 参数:")
        for key, value in current_params.items():
            print(f"  {key}: {value}")

        print("\n输入要调整的参数 (格式: 参数名=新值, 多个用逗号分隔)")
        print("例如: fast_period=10, slow_period=30")
        print("输入 'back' 返回")

        while True:
            user_input = input("\n输入参数调整: ").strip()

            if user_input.lower() == 'back':
                break

            try:
                # 解析参数
                param_updates = {}
                for item in user_input.split(','):
                    item = item.strip()
                    if '=' in item:
                        key, value = item.split('=', 1)
                        key = key.strip()
                        value = value.strip()

                        # 尝试转换为适当类型
                        if '.' in value:
                            value = float(value)
                        else:
                            value = int(value)

                        param_updates[key] = value

                if not param_updates:
                    print("未提供有效参数")
                    continue

                # 更新参数并重新分析
                print(f"更新参数: {param_updates}")

                # 重新分析
                new_results = self.strategy_manager.analyze_stock(
                    stock_data=self.current_stock_data,
                    strategy_names=[strategy_name],
                    params_dict={strategy_name: param_updates}
                )

                if strategy_name in new_results:
                    # 更新结果
                    self.current_results[strategy_name] = new_results[strategy_name]

                    # 显示新旧对比
                    print("\n✅ 参数更新成功!")
                    print(f"新参数: {new_results[strategy_name].parameters}")
                    print(f"新信号数: {len(new_results[strategy_name].signals)}")

                    # 询问是否继续调整
                    continue_choice = input("\n继续调整此策略的参数？(y/n): ").lower()
                    if continue_choice != 'y':
                        break

            except Exception as e:
                print(f"参数调整失败: {e}")
                print("请检查参数格式和类型")

    def main_menu(self):
        """主菜单"""
        while True:
            print("\n" + "=" * 60)
            print("🎯 股票策略分析工具 - 主菜单")
            print("=" * 60)
            print("1. 📊 分析新股票")
            print("2. ⚙️ 调整当前策略参数")
            print("3. 📈 查看策略对比")
            print("4. 🖼️ 显示分析图表")
            print("5. 💾 保存分析结果")
            print("6. 📋 查看历史信号")
            print("7. 🚪 退出")

            choice = input("\n请选择操作 (1-7): ").strip()

            if choice == "1":
                self.run_analysis_flow()
            elif choice == "2":
                self.parameter_adjustment_menu()
            elif choice == "3":
                self.show_strategy_comparison()
            elif choice == "4":
                self.plot_analysis_results()
            elif choice == "5":
                self.save_results()
            elif choice == "6":
                self.view_signal_history()
            elif choice == "7":
                print("感谢使用！")
                break
            else:
                print("无效选择，请重新输入")

    def run_analysis_flow(self):
        """完整的分析流程"""
        try:
            # 获取用户输入
            user_input = self.get_user_input()

            # 收集数据
            if not self.collect_data(
                    symbol=user_input["symbol"],
                    start_date=user_input["start_date"],
                    end_date=user_input["end_date"]
            ):
                return

            # 运行分析
            if not self.run_analysis(user_input["strategy_names"]):
                return

            # 显示结果
            self.display_results()

            # 显示对比
            self.show_strategy_comparison()

            # 询问是否显示图表
            chart_choice = input("\n是否显示分析图表？(y/n): ").lower()
            if chart_choice == 'y':
                self.plot_analysis_results()

        except KeyboardInterrupt:
            print("\n操作已取消")
        except Exception as e:
            logger.error(f"分析流程出错: {e}")

    def save_results(self):
        """保存分析结果"""
        if not self.current_results or not self.current_stock_data:
            print("没有可保存的结果")
            return

        try:
            import json
            import os

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            symbol = self.current_stock_data.symbol

            # 创建保存目录
            os.makedirs("results", exist_ok=True)

            # 保存数据
            filename = f"results/{symbol}_{timestamp}.json"

            results_dict = {
                "symbol": symbol,
                "analysis_date": timestamp,
                "data_info": {
                    "start_date": str(self.current_stock_data.data.index[0]),
                    "end_date": str(self.current_stock_data.data.index[-1]),
                    "data_points": len(self.current_stock_data.data)
                },
                "strategies": {}
            }

            for strategy_name, result in self.current_results.items():
                results_dict["strategies"][strategy_name] = {
                    "parameters": result.parameters,
                    "performance": result.performance,
                    "signals": [s.to_dict() for s in result.signals]
                }

            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(results_dict, f, ensure_ascii=False, indent=2)

            print(f"✅ 分析结果已保存到: {filename}")

        except Exception as e:
            print(f"保存失败: {e}")

    def view_signal_history(self):
        """查看历史信号详情"""
        if not self.current_results:
            print("没有可查看的结果")
            return

        print("\n" + "=" * 60)
        print("📋 详细信号历史")
        print("=" * 60)

        for strategy_name, result in self.current_results.items():
            signals = result.signals

            if not signals:
                print(f"\n{strategy_name}: 无信号")
                continue

            print(f"\n🔹 {strategy_name} - 共 {len(signals)} 个信号:")
            print("-" * 80)
            print(f"{'日期':<12} {'类型':<6} {'价格':<10} {'强度':<8} {'描述'}")
            print("-" * 80)

            for signal in signals[-20:]:  # 显示最近20个信号
                strength_bar = "█" * int(signal.strength * 5)
                print(
                    f"{signal.date:<12} {signal.type:<6} {signal.price:<10.2f} {strength_bar:<8} {signal.description}")

        input("\n按Enter键继续...")


def main():
    """主函数"""
    try:
        app = StockAnalysisApp()
        app.main_menu()

    except KeyboardInterrupt:
        print("\n\n程序已终止")
    except Exception as e:
        logger.error(f"程序运行出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    # 创建必要的目录
    import os

    os.makedirs("logs", exist_ok=True)
    os.makedirs("charts", exist_ok=True)
    os.makedirs("results", exist_ok=True)

    main()
