import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"

# 数据库配置
DATABASE_URL = f"sqlite:///{DATA_DIR}/market_data.db"

# API配置
API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = int(os.getenv("API_PORT", "8000"))
DEBUG = os.getenv("DEBUG", "true").lower() == "true"

# 数据更新配置
UPDATE_INTERVAL_HOURS = 24  # 数据更新间隔（小时）
SMA_PERIOD = 20  # 移动平均线周期

# S&P 500行业分类（GICS标准）
SP500_SECTORS = {
    "Information Technology": "Technology",
    "Health Care": "Healthcare", 
    "Financials": "Financial Services",
    "Consumer Discretionary": "Consumer Cyclical",
    "Communication Services": "Communication Services",
    "Industrials": "Industrials",
    "Consumer Staples": "Consumer Defensive",
    "Energy": "Energy",
    "Utilities": "Utilities",
    "Real Estate": "Real Estate",
    "Materials": "Basic Materials"
}

# 确保数据目录存在
DATA_DIR.mkdir(exist_ok=True)