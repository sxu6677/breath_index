from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class Stock(BaseModel):
    symbol: str
    company_name: str
    industry: str
    sector: str
    market_cap: Optional[float] = None
    updated_at: Optional[datetime] = None


class StockPrice(BaseModel):
    id: Optional[int] = None
    symbol: str
    date: str
    open_price: float
    high_price: float
    low_price: float
    close_price: float
    volume: int
    sma_20: Optional[float] = None


class MarketBreadth(BaseModel):
    id: Optional[int] = None
    date: str
    market_breadth_value: float
    calculation_details: str  # JSON格式存储各行业广度
    created_at: Optional[datetime] = None


class IndustryBreadth(BaseModel):
    industry: str
    breadth_percentage: float
    stocks_above_sma: int
    total_stocks: int
    date: str