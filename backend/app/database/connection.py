import sqlite3
import json
from datetime import datetime
from typing import List, Optional, Dict, Any
from pathlib import Path

from config import DATA_DIR


class DatabaseManager:
    def __init__(self):
        self.db_path = DATA_DIR / "market_data.db"
        
    def get_connection(self):
        """获取数据库连接"""
        return sqlite3.connect(str(self.db_path))
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """执行查询并返回结果"""
        with self.get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def execute_update(self, query: str, params: tuple = ()) -> int:
        """执行更新操作并返回影响的行数"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor.rowcount
    
    def execute_many(self, query: str, params_list: List[tuple]) -> int:
        """批量执行操作"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.executemany(query, params_list)
            conn.commit()
            return cursor.rowcount


def init_database():
    """初始化数据库表"""
    db_manager = DatabaseManager()
    
    # 创建股票基本信息表
    create_stocks_table = """
    CREATE TABLE IF NOT EXISTS stocks (
        symbol VARCHAR(10) PRIMARY KEY,
        company_name VARCHAR(255) NOT NULL,
        industry VARCHAR(100),
        sector VARCHAR(100),
        market_cap DECIMAL(15,2),
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """
    
    # 创建股价历史数据表
    create_stock_prices_table = """
    CREATE TABLE IF NOT EXISTS stock_prices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        symbol VARCHAR(10) NOT NULL,
        date DATE NOT NULL,
        open_price DECIMAL(10,4) NOT NULL,
        high_price DECIMAL(10,4) NOT NULL,
        low_price DECIMAL(10,4) NOT NULL,
        close_price DECIMAL(10,4) NOT NULL,
        volume BIGINT NOT NULL,
        sma_20 DECIMAL(10,4),
        FOREIGN KEY (symbol) REFERENCES stocks(symbol),
        UNIQUE(symbol, date)
    )
    """
    
    # 创建市场广度历史数据表
    create_market_breadth_table = """
    CREATE TABLE IF NOT EXISTS market_breadth (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date DATE UNIQUE NOT NULL,
        market_breadth_value DECIMAL(5,2) NOT NULL,
        calculation_details TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """
    
    # 创建索引
    create_indexes = [
        "CREATE INDEX IF NOT EXISTS idx_stock_prices_symbol_date ON stock_prices(symbol, date DESC)",
        "CREATE INDEX IF NOT EXISTS idx_market_breadth_date ON market_breadth(date DESC)",
        "CREATE INDEX IF NOT EXISTS idx_stocks_sector ON stocks(sector)",
        "CREATE INDEX IF NOT EXISTS idx_stocks_industry ON stocks(industry)"
    ]
    
    # 执行建表语句
    db_manager.execute_update(create_stocks_table)
    db_manager.execute_update(create_stock_prices_table)
    db_manager.execute_update(create_market_breadth_table)
    
    # 创建索引
    for index_sql in create_indexes:
        db_manager.execute_update(index_sql)
    
    print("数据库初始化完成")


# 数据库操作类
class StockRepository:
    def __init__(self):
        self.db = DatabaseManager()
    
    def insert_or_update_stock(self, symbol: str, company_name: str, industry: str, sector: str, market_cap: Optional[float] = None):
        """插入或更新股票基本信息"""
        query = """
        INSERT OR REPLACE INTO stocks (symbol, company_name, industry, sector, market_cap, updated_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """
        params = (symbol, company_name, industry, sector, market_cap, datetime.now())
        return self.db.execute_update(query, params)
    
    def get_stock_by_symbol(self, symbol: str) -> Optional[Dict[str, Any]]:
        """根据符号获取股票信息"""
        query = "SELECT * FROM stocks WHERE symbol = ?"
        results = self.db.execute_query(query, (symbol,))
        return results[0] if results else None
    
    def get_stocks_by_sector(self, sector: str) -> List[Dict[str, Any]]:
        """根据行业获取股票列表"""
        query = "SELECT * FROM stocks WHERE sector = ?"
        return self.db.execute_query(query, (sector,))
    
    def get_all_stocks(self) -> List[Dict[str, Any]]:
        """获取所有股票"""
        query = "SELECT * FROM stocks ORDER BY symbol"
        return self.db.execute_query(query)


class StockPriceRepository:
    def __init__(self):
        self.db = DatabaseManager()
    
    def insert_stock_prices(self, prices_data: List[tuple]):
        """批量插入股价数据"""
        query = """
        INSERT OR REPLACE INTO stock_prices 
        (symbol, date, open_price, high_price, low_price, close_price, volume, sma_20)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        return self.db.execute_many(query, prices_data)
    
    def get_latest_price_date(self, symbol: str) -> Optional[str]:
        """获取某股票最新的价格日期"""
        query = "SELECT MAX(date) as latest_date FROM stock_prices WHERE symbol = ?"
        results = self.db.execute_query(query, (symbol,))
        return results[0]['latest_date'] if results and results[0]['latest_date'] else None

    def get_latest_price_date_overall(self) -> Optional[str]:
        """获取整个数据库中最新的价格日期"""
        query = "SELECT MAX(date) as latest_date FROM stock_prices"
        results = self.db.execute_query(query)
        return results[0]['latest_date'] if results and results[0]['latest_date'] else None

    def get_available_dates(self, days_limit: int) -> List[str]:
        """获取在指定天数内存在价格数据的唯一日期列表"""
        query = """
        SELECT DISTINCT date 
        FROM stock_prices 
        WHERE date >= date('now', '-' || ? || ' days')
        ORDER BY date DESC
        """
        results = self.db.execute_query(query, (days_limit,))
        return [row['date'] for row in results]
    
    def get_stock_prices(self, symbol: str, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """获取指定时间段的股价数据"""
        query = """
        SELECT * FROM stock_prices 
        WHERE symbol = ? AND date BETWEEN ? AND ?
        ORDER BY date DESC
        """
        return self.db.execute_query(query, (symbol, start_date, end_date))
    
    def get_stocks_above_sma(self, sector: str, date: str) -> tuple:
        """获取某行业在指定日期高于20日均线的股票数量"""
        query = """
        SELECT 
            COUNT(sp.symbol) as total_stocks,
            SUM(CASE WHEN sp.close_price > sp.sma_20 AND sp.sma_20 IS NOT NULL THEN 1 ELSE 0 END) as above_sma
        FROM stocks s
        JOIN stock_prices sp ON s.symbol = sp.symbol
        WHERE s.sector = ? AND sp.date = ?
        """
        results = self.db.execute_query(query, (sector, date))
        if results and results[0]['total_stocks'] is not None:
            return results[0]['above_sma'] or 0, results[0]['total_stocks']
        return 0, 0


class MarketBreadthRepository:
    def __init__(self):
        self.db = DatabaseManager()
    
    def insert_market_breadth(self, date: str, breadth_value: float, calculation_details: Dict[str, Any]):
        """插入市场广度数据"""
        query = """
        INSERT OR REPLACE INTO market_breadth (date, market_breadth_value, calculation_details)
        VALUES (?, ?, ?)
        """
        details_json = json.dumps(calculation_details, ensure_ascii=False)
        return self.db.execute_update(query, (date, breadth_value, details_json))
    
    def get_latest_market_breadth(self) -> Optional[Dict[str, Any]]:
        """获取最新的市场广度数据"""
        query = "SELECT * FROM market_breadth ORDER BY date DESC LIMIT 1"
        results = self.db.execute_query(query)
        if results:
            result = results[0]
            result['calculation_details'] = json.loads(result['calculation_details'])
            return result
        return None

    def get_breadth_by_date(self, date: str) -> Optional[Dict[str, Any]]:
        """根据日期获取市场广度数据"""
        query = "SELECT * FROM market_breadth WHERE date = ?"
        results = self.db.execute_query(query, (date,))
        if results:
            result = results[0]
            result['calculation_details'] = json.loads(result['calculation_details'])
            return result
        return None
    
    def get_market_breadth_history(self, days: int = 30) -> List[Dict[str, Any]]:
        """获取历史市场广度数据"""
        query = """
        SELECT * FROM market_breadth 
        WHERE date >= date('now', '-' || ? || ' days')
        ORDER BY date DESC
        """
        results = self.db.execute_query(query, (days,))
        for result in results:
            result['calculation_details'] = json.loads(result['calculation_details'])
        return list(reversed(results))  # 按日期正序返回