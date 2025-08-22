#!/usr/bin/env python3
"""
股价数据获取诊断和修复脚本
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from datetime import datetime, timedelta
from yahooquery import Ticker
import sqlite3

from app.database.connection import StockRepository, StockPriceRepository, DatabaseManager
from app.services.data_service import DataService
from config import DATA_DIR, SMA_PERIOD

def diagnose_database():
    """诊断数据库状态"""
    print("🔍 诊断数据库状态...")
    
    db_path = DATA_DIR / "market_data.db"
    print(f"📁 数据库路径: {db_path}")
    print(f"📁 数据库存在: {'是' if db_path.exists() else '否'}")
    
    if db_path.exists():
        print(f"📁 数据库大小: {db_path.stat().st_size / 1024:.2f} KB")
    
    # 检查表结构
    db_manager = DatabaseManager()
    
    try:
        # 检查stocks表
        stocks = db_manager.execute_query("SELECT COUNT(*) as count FROM stocks")
        print(f"📊 stocks表记录数: {stocks[0]['count']}")
        
        # 检查stock_prices表
        prices = db_manager.execute_query("SELECT COUNT(*) as count FROM stock_prices")
        print(f"📈 stock_prices表记录数: {prices[0]['count']}")
        
        # 检查是否有price数据的股票
        stocks_with_prices = db_manager.execute_query("""
            SELECT s.symbol, COUNT(sp.id) as price_count, MAX(sp.date) as latest_date
            FROM stocks s
            LEFT JOIN stock_prices sp ON s.symbol = sp.symbol
            GROUP BY s.symbol
            ORDER BY price_count DESC
            LIMIT 10
        """)
        
        print("📋 前10只股票的价格数据状态:")
        for stock in stocks_with_prices:
            print(f"   {stock['symbol']}: {stock['price_count']} 条记录, 最新日期: {stock['latest_date']}")
            
    except Exception as e:
        print(f"❌ 数据库查询失败: {e}")

def test_yahoo_finance():
    """测试Yahoo Finance数据获取"""
    print("\n🧪 测试Yahoo Finance数据获取...")
    
    test_symbols = ["AAPL", "MSFT", "GOOGL", "TSLA", "AMZN"]
    
    for symbol in test_symbols:
        print(f"📈 测试 {symbol}...", end="", flush=True)
        try:
            ticker = Ticker(symbol)
            hist_data = ticker.history(period="5d")  # 测试获取5天数据
            
            if symbol in hist_data and not hist_data[symbol].empty:
                df = hist_data[symbol]
                print(f" ✅ 成功 ({len(df)} 条记录)")
                print(f"    列名: {list(df.columns)}")
                print(f"    最新日期: {df.index[-1].strftime('%Y-%m-%d')}")
                print(f"    最新收盘价: ${df['close'].iloc[-1]:.2f}")
            else:
                print(f" ❌ 数据为空")
                
        except Exception as e:
            print(f" ❌ 错误: {e}")

def fix_data_service():
    """修复数据服务中的问题"""
    print("\n🔧 修复数据获取问题...")
    
    # 测试单个股票数据获取和存储
    data_service = DataService()
    test_symbol = "AAPL"
    
    print(f"🔧 测试修复 {test_symbol} 数据获取...")
    
    try:
        # 强制更新该股票数据
        data_service.update_stock_prices(test_symbol, force_update=True)
        
        # 验证数据是否正确存储
        price_repo = StockPriceRepository()
        latest_date = price_repo.get_latest_price_date(test_symbol)
        
        if latest_date:
            print(f"✅ {test_symbol} 数据修复成功，最新日期: {latest_date}")
        else:
            print(f"❌ {test_symbol} 数据修复失败")
            
    except Exception as e:
        print(f"❌ 修复过程中出错: {e}")

def improved_yahoo_fetch(symbol: str, period: str = "1y"):
    """改进的Yahoo Finance数据获取方法"""
    print(f"🚀 使用改进方法获取 {symbol} 数据...")
    
    try:
        # 方法1: 使用yahooquery
        ticker = Ticker(symbol)
        hist_data = ticker.history(period=period)
        
        if symbol in hist_data and not hist_data[symbol].empty:
            df = hist_data[symbol].reset_index()
            print(f"   ✅ yahooquery 成功: {len(df)} 条记录")
            
            # 重命名列以匹配预期格式
            if 'date' not in df.columns and df.index.name == 'date':
                df = df.reset_index()
            
            # 确保列名正确
            column_mapping = {
                'Open': 'open',
                'High': 'high', 
                'Low': 'low',
                'Close': 'close',
                'Volume': 'volume'
            }
            df = df.rename(columns=column_mapping)
            
            # 确保日期列格式正确
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'])
            
            return df
        else:
            print(f"   ❌ yahooquery 返回空数据")
            return None
            
    except Exception as e:
        print(f"   ❌ yahooquery 失败: {e}")
        
        # 方法2: 尝试yfinance作为备用
        try:
            import yfinance as yf
            print(f"   🔄 尝试备用方法 yfinance...")
            
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period)
            
            if not df.empty:
                df = df.reset_index()
                df['date'] = pd.to_datetime(df['Date'])
                df = df.rename(columns={
                    'Open': 'open',
                    'High': 'high',
                    'Low': 'low', 
                    'Close': 'close',
                    'Volume': 'volume'
                })
                print(f"   ✅ yfinance 成功: {len(df)} 条记录")
                return df
            else:
                print(f"   ❌ yfinance 也返回空数据")
                return None
                
        except ImportError:
            print(f"   ⚠️ yfinance 未安装，无法使用备用方法")
            return None
        except Exception as e:
            print(f"   ❌ yfinance 也失败: {e}")
            return None

def batch_fix_stock_prices():
    """批量修复股票价格数据"""
    print("\n🔧 批量修复股票价格数据...")
    
    stock_repo = StockRepository()
    price_repo = StockPriceRepository()
    
    stocks = stock_repo.get_all_stocks()[:10]  # 先修复前10只股票
    print(f"📊 准备修复 {len(stocks)} 只股票的价格数据")
    
    success_count = 0
    error_count = 0
    
    for i, stock in enumerate(stocks, 1):
        symbol = stock['symbol']
        print(f"\n[{i:2d}/{len(stocks)}] 修复 {symbol}...")
        
        try:
            # 使用改进的数据获取方法
            df = improved_yahoo_fetch(symbol, period="6m")  # 获取6个月数据
            
            if df is not None and not df.empty:
                # 计算20日移动平均线
                df['sma_20'] = df['close'].rolling(window=20, min_periods=20).mean()
                
                # 准备批量插入数据
                price_data = []
                for _, row in df.iterrows():
                    price_data.append((
                        symbol,
                        row['date'].strftime('%Y-%m-%d'),
                        float(row['open']),
                        float(row['high']),
                        float(row['low']),
                        float(row['close']),
                        int(row['volume']),
                        float(row['sma_20']) if pd.notna(row['sma_20']) else None
                    ))
                
                # 批量插入数据库
                inserted = price_repo.insert_stock_prices(price_data)
                print(f"   ✅ 成功插入 {len(price_data)} 条记录")
                success_count += 1
            else:
                print(f"   ❌ 无法获取有效数据")
                error_count += 1
                
        except Exception as e:
            print(f"   ❌ 处理 {symbol} 时出错: {e}")
            error_count += 1
    
    print(f"\n📊 批量修复完成:")
    print(f"   ✅ 成功: {success_count}")
    print(f"   ❌ 失败: {error_count}")

def main():
    """主函数"""
    print("🚀 股价数据诊断和修复工具")
    print("=" * 50)
    
    # 步骤1: 诊断数据库状态
    diagnose_database()
    
    # 步骤2: 测试Yahoo Finance连接
    test_yahoo_finance()
    
    # 步骤3: 测试数据服务
    fix_data_service()
    
    # 步骤4: 批量修复
    print("\n" + "=" * 50)
    choice = input("是否执行批量修复? (y/N): ").lower().strip()
    
    if choice == 'y':
        batch_fix_stock_prices()
        
        # 重新诊断
        print("\n" + "=" * 50)
        print("🔍 修复后状态:")
        diagnose_database()
    else:
        print("跳过批量修复")

if __name__ == "__main__":
    main()