from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import threading
import time

from app.api.routes import router
from app.database.connection import init_database, StockRepository
from app.services.data_service import DataService
from app.services.breadth_calculator import MarketBreadthCalculator
from app.services.scheduler import initialize_scheduler, shutdown_scheduler


def check_and_initialize_data():
    """检查系统状态（延迟初始化）"""
    try:
        print("🔍 检查系统初始化状态...")
        
        # 检查是否有股票数据
        stock_repo = StockRepository()
        stocks = stock_repo.get_all_stocks()
        
        if len(stocks) == 0:
            print("📊 检测到系统未初始化")
            print("💡 应用已启动，可通过以下方式初始化：")
            print("   - 访问 /api/data/update 接口")
            print("   - 或使用定时任务自动更新")
        else:
            print(f"✅ 系统已初始化，共有 {len(stocks)} 只股票数据")
            
    except Exception as e:
        print(f"❌ 检查状态时出错: {str(e)}")
        print("💡 请稍后手动调用 /api/data/update 接口进行初始化")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时初始化数据库
    init_database()
    
    # 在后台线程中检查并初始化数据
    init_thread = threading.Thread(target=check_and_initialize_data, daemon=True)
    init_thread.start()
    
    # 启动定时任务调度器
    try:
        await initialize_scheduler()
        print("🕐 定时数据更新调度器已启动")
    except Exception as e:
        print(f"❌ 启动定时调度器失败: {e}")
    
    yield
    
    # 关闭时的清理工作
    try:
        await shutdown_scheduler()
        print("⏹️ 定时任务调度器已关闭")
    except Exception as e:
        print(f"❌ 关闭定时调度器失败: {e}")


app = FastAPI(
    title="Market Breadth API",
    description="交易指标展示系统API",
    version="1.0.0",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(router, prefix="/api")


@app.get("/")
async def root():
    return {"message": "Market Breadth API is running"}


if __name__ == "__main__":
    import uvicorn
    from config import API_HOST, API_PORT, DEBUG
    
    uvicorn.run(
        "main:app",
        host=API_HOST,
        port=API_PORT,
        reload=DEBUG
    )