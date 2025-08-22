import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from yahooquery import Ticker
import numpy as np

from app.database.connection import StockRepository, StockPriceRepository
from config import SMA_PERIOD


# S&P 500 成分股列表（这里是示例，实际应该动态获取）
SP500_SYMBOLS = [
    # Technology
    "AAPL", "MSFT", "GOOGL", "GOOG", "AMZN", "TSLA", "META", "NVDA", "NFLX", "ADBE",
    "CRM", "ORCL", "INTC", "CSCO", "IBM", "QCOM", "AMD", "NOW", "INTU", "TXN",
    
    # Healthcare
    "JNJ", "PFE", "UNH", "ABT", "TMO", "MRK", "LLY", "CVS", "MDT", "BMY",
    
    # Financial Services
    "JPM", "BAC", "WFC", "GS", "MS", "C", "AXP", "COF", "SCHW", "BK",
    
    # Consumer Cyclical
    "AMZN", "TSLA", "HD", "MCD", "NKE", "SBUX", "LOW", "TJX", "BKNG", "MAR",
    
    # Communication Services
    "META", "GOOGL", "GOOG", "NFLX", "DIS", "CMCSA", "VZ", "T", "TMUS", "CHTR",
    
    # Industrials
    "BA", "CAT", "HON", "UPS", "RTX", "LMT", "DE", "UNP", "GE", "MMM",
    
    # Consumer Defensive
    "PG", "KO", "PEP", "WMT", "COST", "MO", "CL", "KMB", "GIS", "K",
    
    # Energy
    "XOM", "CVX", "COP", "EOG", "SLB", "PXD", "VLO", "MPC", "PSX", "KMI",
    
    # Utilities
    "NEE", "DUK", "SO", "AEP", "EXC", "XEL", "PEG", "SRE", "D", "PCG",
    
    # Real Estate
    "AMT", "PLD", "CCI", "EQIX", "SPG", "DLR", "O", "SBAC", "WELL", "EXR",
    
    # Basic Materials
    "LIN", "APD", "ECL", "FCX", "NEM", "DOW", "DD", "PPG", "SHW", "NUE"
]

# 行业映射
SECTOR_MAPPING = {
    "AAPL": "Information Technology", "MSFT": "Information Technology", "GOOGL": "Communication Services", "GOOG": "Communication Services",
    "AMZN": "Consumer Discretionary", "TSLA": "Consumer Discretionary", "META": "Communication Services", "NVDA": "Information Technology",
    "NFLX": "Communication Services", "ADBE": "Information Technology", "CRM": "Information Technology", "ORCL": "Information Technology",
    "INTC": "Information Technology", "CSCO": "Information Technology", "IBM": "Information Technology", "QCOM": "Information Technology",
    "AMD": "Information Technology", "NOW": "Information Technology", "INTU": "Information Technology", "TXN": "Information Technology",
    
    "JNJ": "Health Care", "PFE": "Health Care", "UNH": "Health Care", "ABT": "Health Care", "TMO": "Health Care",
    "MRK": "Health Care", "LLY": "Health Care", "CVS": "Health Care", "MDT": "Health Care", "BMY": "Health Care",
    
    "JPM": "Financials", "BAC": "Financials", "WFC": "Financials", "GS": "Financials", "MS": "Financials",
    "C": "Financials", "AXP": "Financials", "COF": "Financials", "SCHW": "Financials", "BK": "Financials",
    
    "HD": "Consumer Discretionary", "MCD": "Consumer Discretionary", "NKE": "Consumer Discretionary", 
    "SBUX": "Consumer Discretionary", "LOW": "Consumer Discretionary", "TJX": "Consumer Discretionary",
    "BKNG": "Consumer Discretionary", "MAR": "Consumer Discretionary",
    
    "DIS": "Communication Services", "CMCSA": "Communication Services", "VZ": "Communication Services",
    "T": "Communication Services", "TMUS": "Communication Services", "CHTR": "Communication Services",
    
    "BA": "Industrials", "CAT": "Industrials", "HON": "Industrials", "UPS": "Industrials", "RTX": "Industrials",
    "LMT": "Industrials", "DE": "Industrials", "UNP": "Industrials", "GE": "Industrials", "MMM": "Industrials",
    
    "PG": "Consumer Staples", "KO": "Consumer Staples", "PEP": "Consumer Staples", "WMT": "Consumer Staples",
    "COST": "Consumer Staples", "MO": "Consumer Staples", "CL": "Consumer Staples", "KMB": "Consumer Staples",
    "GIS": "Consumer Staples", "K": "Consumer Staples",
    
    "XOM": "Energy", "CVX": "Energy", "COP": "Energy", "EOG": "Energy", "SLB": "Energy",
    "PXD": "Energy", "VLO": "Energy", "MPC": "Energy", "PSX": "Energy", "KMI": "Energy",
    
    "NEE": "Utilities", "DUK": "Utilities", "SO": "Utilities", "AEP": "Utilities", "EXC": "Utilities",
    "XEL": "Utilities", "PEG": "Utilities", "SRE": "Utilities", "D": "Utilities", "PCG": "Utilities",
    
    "AMT": "Real Estate", "PLD": "Real Estate", "CCI": "Real Estate", "EQIX": "Real Estate", "SPG": "Real Estate",
    "DLR": "Real Estate", "O": "Real Estate", "SBAC": "Real Estate", "WELL": "Real Estate", "EXR": "Real Estate",
    
    "LIN": "Materials", "APD": "Materials", "ECL": "Materials", "FCX": "Materials", "NEM": "Materials",
    "DOW": "Materials", "DD": "Materials", "PPG": "Materials", "SHW": "Materials", "NUE": "Materials"
}


class DataService:
    def __init__(self):
        self.stock_repo = StockRepository()
        self.price_repo = StockPriceRepository()
    
    def update_sp500_stocks(self):
        """更新S&P 500成分股基本信息"""
        print("=" * 60)
        print("🔄 开始更新S&P 500成分股信息...")
        print(f"📊 总计需要处理 {len(SP500_SYMBOLS)} 只股票")
        print("=" * 60)
        
        success_count = 0
        error_count = 0
        
        for i, symbol in enumerate(SP500_SYMBOLS, 1):
            try:
                print(f"[{i:2d}/{len(SP500_SYMBOLS)}] 正在处理 {symbol}...", end="", flush=True)
                
                ticker = Ticker(symbol)
                info = ticker.summary_detail
                
                if symbol in info and info[symbol] is not None:
                    stock_info = info[symbol]
                    
                    # 获取基本信息
                    market_cap = stock_info.get('marketCap', None)
                    sector = SECTOR_MAPPING.get(symbol, "Unknown")
                    
                    # 获取公司名称
                    profile = ticker.summary_profile
                    company_name = symbol  # 默认使用symbol
                    if symbol in profile and profile[symbol] is not None:
                        company_name = profile[symbol].get('longBusinessSummary', symbol)[:100]  # 截取前100字符
                    
                    # 插入或更新股票信息
                    self.stock_repo.insert_or_update_stock(
                        symbol=symbol,
                        company_name=company_name,
                        industry=sector,  # 简化处理，industry和sector相同
                        sector=sector,
                        market_cap=market_cap
                    )
                    print(f" ✅ 成功")
                    success_count += 1
                    
            except Exception as e:
                print(f" ❌ 失败: {str(e)[:50]}...")
                error_count += 1
                # 如果获取失败，仍然插入基本信息
                try:
                    self.stock_repo.insert_or_update_stock(
                        symbol=symbol,
                        company_name=symbol,
                        industry=SECTOR_MAPPING.get(symbol, "Unknown"),
                        sector=SECTOR_MAPPING.get(symbol, "Unknown")
                    )
                    print(f"    📝 已保存基本信息")
                except Exception as insert_error:
                    print(f"    💥 保存失败: {str(insert_error)[:30]}")
            
            # 每处理10只股票显示一次进度
            if i % 10 == 0:
                progress = (i / len(SP500_SYMBOLS)) * 100
                print(f"📈 进度: {progress:.1f}% ({i}/{len(SP500_SYMBOLS)})")
        
        print("=" * 60)
        print("✅ S&P 500成分股信息更新完成")
        print(f"📊 成功: {success_count}, 失败: {error_count}, 总计: {len(SP500_SYMBOLS)}")
        print("=" * 60)
    
    def get_stock_data_from_yahoo(self, symbol: str, period: str = "1y") -> Optional[pd.DataFrame]:
        """从Yahoo Finance获取股票数据（简化改进版）"""
        print(f"🔄 获取 {symbol} 数据...", end="", flush=True)
        
        # 方法1: 使用yahooquery（主要方法）
        try:
            ticker = Ticker(symbol)
            hist_data = ticker.history(period=period)
            
            if isinstance(hist_data, dict) and symbol in hist_data:
                df = hist_data[symbol]
                if not df.empty:
                    df = df.reset_index()
                    
                    # 确保有date列
                    if 'date' not in df.columns:
                        df['date'] = df.index
                    
                    # 确保日期格式正确
                    df['date'] = pd.to_datetime(df['date'])
                    
                    # 标准化列名（yahooquery通常返回小写列名）
                    column_mapping = {
                        'Open': 'open', 'open': 'open',
                        'High': 'high', 'high': 'high',
                        'Low': 'low', 'low': 'low', 
                        'Close': 'close', 'close': 'close',
                        'Volume': 'volume', 'volume': 'volume'
                    }
                    df = df.rename(columns=column_mapping)
                    
                    # 检查必需列
                    required_columns = ['date', 'open', 'high', 'low', 'close', 'volume']
                    if all(col in df.columns for col in required_columns):
                        # 确保数值类型
                        for col in ['open', 'high', 'low', 'close', 'volume']:
                            df[col] = pd.to_numeric(df[col], errors='coerce')
                        
                        # 删除无效数据
                        df = df.dropna(subset=['open', 'high', 'low', 'close', 'volume'])
                        
                        if not df.empty:
                            print(f" ✅ yahooquery成功({len(df)}条)")
                            return df
                        else:
                            print(f" ❌ yahooquery数据清理后为空")
                    else:
                        missing = [col for col in required_columns if col not in df.columns]
                        print(f" ❌ yahooquery缺少列: {missing}")
                else:
                    print(f" ❌ yahooquery返回空DataFrame")
            else:
                print(f" ❌ yahooquery无效响应格式")
                
        except Exception as e:
            print(f" ❌ yahooquery错误: {str(e)[:40]}")
        
        # 方法2: 尝试yfinance作为备用
        try:
            import yfinance as yf
            print(f"\n   🔄 {symbol} 尝试yfinance备用...", end="", flush=True)
            
            ticker_yf = yf.Ticker(symbol)
            df = ticker_yf.history(period=period)
            
            if not df.empty:
                df = df.reset_index()
                
                # yfinance通常返回大写列名
                column_mapping = {
                    'Date': 'date',
                    'Open': 'open',
                    'High': 'high',
                    'Low': 'low', 
                    'Close': 'close',
                    'Volume': 'volume'
                }
                df = df.rename(columns=column_mapping)
                
                # 确保日期格式
                df['date'] = pd.to_datetime(df['date'])
                
                # 确保数值类型
                for col in ['open', 'high', 'low', 'close', 'volume']:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                
                df = df.dropna(subset=['open', 'high', 'low', 'close', 'volume'])
                
                if not df.empty:
                    print(f" ✅ yfinance成功({len(df)}条)")
                    return df
                else:
                    print(f" ❌ yfinance数据清理后为空")
            else:
                print(f" ❌ yfinance返回空DataFrame")
                
        except ImportError:
            print(f"\n   ⚠️ yfinance未安装，跳过备用方法")
        except Exception as e:
            print(f"\n   ❌ yfinance错误: {str(e)[:40]}")
        
        return None
    
    def calculate_sma(self, prices: pd.Series, period: int = SMA_PERIOD) -> pd.Series:
        """计算简单移动平均线"""
        return prices.rolling(window=period, min_periods=period).mean()
    
    def update_stock_prices(self, symbol: str, force_update: bool = False):
        """更新单个股票的价格数据（改进版）"""
        # 检查是否需要更新
        if not force_update:
            latest_date = self.price_repo.get_latest_price_date(symbol)
            if latest_date:
                latest_dt = datetime.strptime(latest_date, '%Y-%m-%d')
                if (datetime.now() - latest_dt).days < 1:
                    print(f"📅 {symbol} 数据已是最新，跳过更新")
                    return True
        
        # 从Yahoo Finance获取数据
        df = self.get_stock_data_from_yahoo(symbol)
        if df is None or df.empty:
            print(f"❌ {symbol} 无法获取有效数据")
            return False
        
        try:
            # 计算20日移动平均线
            df['sma_20'] = self.calculate_sma(df['close'])
            
            # 准备批量插入数据
            price_data = []
            for _, row in df.iterrows():
                try:
                    price_data.append((
                        symbol,
                        row['date'].strftime('%Y-%m-%d'),
                        float(row['open']),
                        float(row['high']),
                        float(row['low']),
                        float(row['close']),
                        int(row['volume']) if pd.notna(row['volume']) else 0,
                        float(row['sma_20']) if pd.notna(row['sma_20']) else None
                    ))
                except (ValueError, TypeError) as e:
                    print(f"⚠️ {symbol} 数据行处理失败: {e}")
                    continue
            
            if not price_data:
                print(f"❌ {symbol} 没有有效的价格数据可插入")
                return False
            
            # 批量插入数据库
            inserted_count = self.price_repo.insert_stock_prices(price_data)
            print(f"✅ {symbol} 成功插入 {len(price_data)} 条记录")
            return True
            
        except Exception as e:
            print(f"❌ {symbol} 数据处理失败: {e}")
            return False
    
    def update_all_stock_prices(self, force_update: bool = False):
        """更新所有股票的价格数据"""
        print("=" * 60)
        print("📊 开始更新所有股票价格数据...")
        
        stocks = self.stock_repo.get_all_stocks()
        total = len(stocks)
        print(f"📈 总计需要处理 {total} 只股票的价格数据")
        print("=" * 60)
        
        success_count = 0
        skip_count = 0
        error_count = 0
        
        for i, stock in enumerate(stocks, 1):
            try:
                print(f"[{i:2d}/{total}] ", end="", flush=True)
                
                # 检查是否需要更新
                if not force_update:
                    latest_date = self.price_repo.get_latest_price_date(stock['symbol'])
                    if latest_date:
                        latest_dt = datetime.strptime(latest_date, '%Y-%m-%d')
                        if (datetime.now() - latest_dt).days < 1:
                            print(f"📅 {stock['symbol']} 数据已是最新，跳过")
                            skip_count += 1
                            continue
                
                if self.update_stock_prices(stock['symbol'], force_update):
                    success_count += 1
                else:
                    error_count += 1
                
            except Exception as e:
                print(f"[{i:2d}/{total}] ❌ {stock['symbol']} 更新失败: {str(e)[:40]}...")
                error_count += 1
            
            # 每处理20只股票显示一次总体进度
            if i % 20 == 0:
                progress = (i / total) * 100
                print(f"🔄 总体进度: {progress:.1f}% ({i}/{total}) - 成功:{success_count}, 跳过:{skip_count}, 失败:{error_count}")
        
        print("=" * 60)
        print("✅ 所有股票价格数据更新完成")
        print(f"📊 成功: {success_count}, 跳过: {skip_count}, 失败: {error_count}, 总计: {total}")
        print("=" * 60)
    
    def get_cached_stock_data(self, symbol: str, days: int = 30) -> List[Dict[str, Any]]:
        """从缓存（数据库）获取股票数据"""
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        return self.price_repo.get_stock_prices(symbol, start_date, end_date)
    
    def ensure_data_availability(self, symbol: str, days: int = 30) -> List[Dict[str, Any]]:
        """确保数据可用性，优先从缓存获取，必要时从远程更新"""
        # 先尝试从缓存获取
        cached_data = self.get_cached_stock_data(symbol, days)
        
        # 检查数据是否足够新
        if cached_data:
            latest_date = cached_data[0]['date']  # 数据按日期倒序排列
            latest_dt = datetime.strptime(latest_date, '%Y-%m-%d')
            
            # 如果最新数据不超过1天，直接返回缓存数据
            if (datetime.now() - latest_dt).days <= 1:
                return cached_data
        
        # 数据不存在或过期，从远程更新
        print(f"缓存数据过期或不存在，正在从远程更新 {symbol}...")
        self.update_stock_prices(symbol, force_update=True)
        
        # 重新获取更新后的数据
        return self.get_cached_stock_data(symbol, days)