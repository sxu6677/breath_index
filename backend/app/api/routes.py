from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, List, Any, Optional
from datetime import datetime

from app.services.breadth_calculator import MarketBreadthCalculator
from app.services.data_service import DataService
from app.services.scheduler import get_scheduler
from app.database.connection import StockRepository, DatabaseManager

router = APIRouter()

# 初始化服务
breadth_calculator = MarketBreadthCalculator()
data_service = DataService()
stock_repo = StockRepository()
db_manager = DatabaseManager()

# 用于防止重复计算和更新的锁
IS_BREADTH_CALCULATING = False
IS_DATA_UPDATING = False


@router.get("/database/counts", response_model=Dict[str, Any])
async def get_database_counts():
    """获取数据库表行数"""
    try:
        stocks_count = db_manager.execute_query("SELECT COUNT(*) as count FROM stocks")[0]['count']
        stock_prices_count = db_manager.execute_query("SELECT COUNT(*) as count FROM stock_prices")[0]['count']
        return {
            "success": True,
            "data": {
                "stocks_count": stocks_count,
                "stock_prices_count": stock_prices_count
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取数据库计数失败: {str(e)}")


@router.get("/market-breadth", response_model=Dict[str, Any])
async def get_current_market_breadth():
    """获取当前市场广度"""
    try:
        data = breadth_calculator.ensure_current_market_breadth()
        return {
            "success": True,
            "data": data,
            "message": "成功获取市场广度数据"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取市场广度数据失败: {str(e)}")


@router.get("/market-breadth/summary", response_model=Dict[str, Any])
async def get_market_breadth_summary():
    """获取市场广度概要信息（包含趋势分析和行业排名）"""
    try:
        summary = breadth_calculator.get_market_breadth_summary()
        return {
            "success": True,
            "data": summary,
            "message": "成功获取市场广度概要信息"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取市场广度概要失败: {str(e)}")


@router.get("/market-breadth/history", response_model=Dict[str, Any])
async def get_market_breadth_history(days: int = 30):
    """获取历史市场广度数据"""
    try:
        if days > 365:
            raise HTTPException(status_code=400, detail="查询天数不能超过365天")
        
        history = breadth_calculator.get_market_breadth_history(days)
        return {
            "success": True,
            "data": {
                "history": history,
                "period_days": days,
                "total_records": len(history)
            },
            "message": f"成功获取过去{days}天的市场广度历史数据"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取历史数据失败: {str(e)}")


@router.get("/industries", response_model=Dict[str, Any])
async def get_industries():
    """获取所有行业列表"""
    try:
        from config import SP500_SECTORS
        industries = list(SP500_SECTORS.keys())
        return {
            "success": True,
            "data": {
                "industries": industries,
                "total_count": len(industries)
            },
            "message": "成功获取行业列表"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取行业列表失败: {str(e)}")


@router.get("/industries/rankings", response_model=Dict[str, Any])
async def get_industry_rankings(date: Optional[str] = None):
    """获取各行业广度排名"""
    try:
        if date:
            # 验证日期格式
            try:
                datetime.strptime(date, '%Y-%m-%d')
            except ValueError:
                raise HTTPException(status_code=400, detail="日期格式错误，请使用YYYY-MM-DD格式")
        
        rankings = breadth_calculator.get_industry_rankings(date)
        return {
            "success": True,
            "data": {
                "rankings": rankings,
                "date": date or datetime.now().strftime('%Y-%m-%d'),
                "total_industries": len(rankings)
            },
            "message": "成功获取行业广度排名"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取行业排名失败: {str(e)}")


@router.get("/industries/{industry}/breadth", response_model=Dict[str, Any])
async def get_industry_breadth(industry: str, date: Optional[str] = None):
    """获取特定行业的广度"""
    try:
        from config import SP500_SECTORS
        if industry not in SP500_SECTORS:
            raise HTTPException(status_code=404, detail=f"行业 '{industry}' 不存在")
        
        if date:
            try:
                datetime.strptime(date, '%Y-%m-%d')
            except ValueError:
                raise HTTPException(status_code=400, detail="日期格式错误，请使用YYYY-MM-DD格式")
        else:
            date = datetime.now().strftime('%Y-%m-%d')
        
        breadth_data = breadth_calculator.calculate_industry_breadth(industry, date)
        return {
            "success": True,
            "data": breadth_data,
            "message": f"成功获取{industry}行业的广度数据"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取行业广度失败: {str(e)}")


@router.get("/stocks", response_model=Dict[str, Any])
async def get_stocks():
    """获取所有股票列表"""
    try:
        stocks = stock_repo.get_all_stocks()
        return {
            "success": True,
            "data": {
                "stocks": stocks,
                "total_count": len(stocks)
            },
            "message": "成功获取股票列表"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取股票列表失败: {str(e)}")


@router.get("/stocks/{symbol}", response_model=Dict[str, Any])
async def get_stock_info(symbol: str):
    """获取特定股票信息"""
    try:
        stock = stock_repo.get_stock_by_symbol(symbol.upper())
        if not stock:
            raise HTTPException(status_code=404, detail=f"股票 '{symbol}' 不存在")
        
        return {
            "success": True,
            "data": stock,
            "message": f"成功获取{symbol}股票信息"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取股票信息失败: {str(e)}")


@router.post("/data/fix-prices", response_model=Dict[str, Any])
async def fix_stock_prices(background_tasks: BackgroundTasks, limit: int = 10):
    """修复股票价格数据（紧急修复）"""
    try:
        def fix_task():
            print("🔧 开始紧急修复股票价格数据...")
            
            # 获取股票列表
            stocks = stock_repo.get_all_stocks()[:limit]  # 限制修复数量
            if not stocks:
                print("❌ 没有股票数据")
                return
            
            print(f"📊 修复前 {len(stocks)} 只股票的价格数据")
            success_count = 0
            
            for i, stock in enumerate(stocks, 1):
                symbol = stock['symbol']
                print(f"[{i:2d}/{len(stocks)}] 修复 {symbol}...", end="", flush=True)
                
                try:
                    # 强制更新价格数据
                    if data_service.update_stock_prices(symbol, force_update=True):
                        success_count += 1
                        print(" ✅")
                    else:
                        print(" ❌")
                except Exception as e:
                    print(f" ❌ {str(e)[:50]}")
            
            print(f"🔧 紧急修复完成: {success_count}/{len(stocks)} 成功")
        
        background_tasks.add_task(fix_task)
        
        return {
            "success": True,
            "data": {
                "task_status": "started",
                "fixing_limit": limit
            },
            "message": f"股票价格数据紧急修复任务已启动，将修复前{limit}只股票"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"启动紧急修复任务失败: {str(e)}")


@router.post("/data/update", response_model=Dict[str, Any])
async def update_data(background_tasks: BackgroundTasks, force: bool = False):
    """更新数据（后台任务）"""
    global IS_DATA_UPDATING
    try:
        # 检查是否已经有更新任务在运行
        if IS_DATA_UPDATING and not force:
            return {
                "success": True,
                "data": {
                    "task_status": "already_running",
                    "force_update": force,
                    "is_updating": True
                },
                "message": "数据更新任务已在运行中，请等待完成后再试。如需强制重新开始，请使用force=true参数"
            }
        
        def update_task():
            global IS_DATA_UPDATING
            IS_DATA_UPDATING = True
            print(f"🔄 开始数据更新任务 (force={force})")
            try:
                # 更新股票基本信息
                data_service.update_sp500_stocks()
                # 更新股价数据
                data_service.update_all_stock_prices(force_update=force)
                # 更新市场广度数据
                breadth_calculator.update_historical_market_breadth(days=30)
                print("✅ 数据更新任务完成")
            except Exception as e:
                print(f"❌ 数据更新任务失败: {e}")
                raise
            finally:
                IS_DATA_UPDATING = False
        
        background_tasks.add_task(update_task)
        
        return {
            "success": True,
            "data": {
                "task_status": "started",
                "force_update": force,
                "is_updating": True
            },
            "message": "数据更新任务已启动，将在后台执行"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"启动数据更新任务失败: {str(e)}")


@router.get("/system/init-status", response_model=Dict[str, Any])
async def get_initialization_status(background_tasks: BackgroundTasks):
    """获取系统初始化状态（并在需要时触发计算）"""
    global IS_BREADTH_CALCULATING
    try:
        # 检查股票数据
        stocks = stock_repo.get_all_stocks()
        stock_count = len(stocks)
        
        # 检查是否有价格数据
        has_price_data = False
        price_data_count = 0
        if stock_count > 0:
            sample_stocks = stocks[:min(10, stock_count)]
            for stock in sample_stocks:
                if breadth_calculator.price_repo.get_latest_price_date(stock['symbol']):
                    price_data_count += 1
            has_price_data = price_data_count > len(sample_stocks) / 2
        
        # 检查是否有市场广度数据
        latest_breadth = breadth_calculator.get_latest_market_breadth()
        has_breadth_data = latest_breadth is not None
        
        # 判断初始化状态
        if stock_count == 0:
            init_status = "not_started"
            init_message = "系统尚未初始化，正在启动自动初始化..."
            progress = 0
        elif stock_count > 0 and not has_price_data:
            init_status = "stocks_loaded"
            init_message = f"股票信息已载入({stock_count}只)，正在获取价格数据..."
            progress = 30
        elif has_price_data and not has_breadth_data:
            init_status = "data_loaded"
            init_message = "价格数据已载入，正在计算市场广度..."
            progress = 70
            
            # --- 触发后台计算 ---
            if not IS_BREADTH_CALCULATING:
                def task():
                    global IS_BREADTH_CALCULATING
                    IS_BREADTH_CALCULATING = True
                    print("🚀 后台任务：开始计算市场广度...")
                    try:
                        breadth_calculator.ensure_current_market_breadth()
                        print("✅ 后台任务：市场广度计算完成。")
                    except Exception as e:
                        print(f"❌ 后台任务：市场广度计算失败: {e}")
                    finally:
                        IS_BREADTH_CALCULATING = False
                
                background_tasks.add_task(task)
                init_message = "价格数据已载入，已启动后台任务计算市场广度..."

        else:
            init_status = "completed"
            init_message = "系统初始化完成"
            progress = 100
        
        return {
            "success": True,
            "data": {
                "init_status": init_status,
                "init_message": init_message,
                "progress": progress,
                "stock_count": stock_count,
                "has_price_data": has_price_data,
                "has_breadth_data": has_breadth_data,
                "price_data_sample": f"{price_data_count}/{min(10, stock_count)}" if stock_count > 0 else "0/0",
                "latest_breadth_date": latest_breadth['date'] if latest_breadth else None,
                "is_calculating": IS_BREADTH_CALCULATING,
                "timestamp": datetime.now().isoformat()
            },
            "message": init_message
        }
    except Exception as e:
        return {
            "success": False,
            "data": {
                "init_status": "error", 
                "init_message": f"检查初始化状态时出错: {str(e)}",
                "progress": 0,
                "timestamp": datetime.now().isoformat()
            },
            "message": "初始化状态检查失败"
        }


@router.get("/debug/industry-data", response_model=Dict[str, Any])
async def get_debug_industry_data(sector: str, date: Optional[str] = None):
    """获取特定行业的原始数据以供调试"""
    if date is None:
        latest_breadth = breadth_calculator.get_latest_market_breadth()
        if latest_breadth:
            date = latest_breadth['date']
        else:
            date = datetime.now().strftime('%Y-%m-%d')
            
    query = """
        SELECT s.symbol, s.company_name, sp.date, sp.close_price, sp.sma_20
        FROM stocks s
        JOIN stock_prices sp ON s.symbol = sp.symbol
        WHERE s.sector = ? AND sp.date = ?
    """
    results = db_manager.execute_query(query, (sector, date))
    return {
        "success": True,
        "data": {
            "sector": sector,
            "date": date,
            "count": len(results),
            "records": results
        }
    }


@router.get("/system/status", response_model=Dict[str, Any])
async def get_system_status():
    """获取系统状态"""
    global IS_DATA_UPDATING, IS_BREADTH_CALCULATING
    try:
        # 检查数据库中的数据情况
        stocks = stock_repo.get_all_stocks()
        latest_breadth = breadth_calculator.get_latest_market_breadth()
        
        return {
            "success": True,
            "data": {
                "total_stocks": len(stocks),
                "latest_breadth_date": latest_breadth['date'] if latest_breadth else None,
                "latest_breadth_value": latest_breadth['market_breadth_value'] if latest_breadth else None,
                "database_status": "connected",
                "api_status": "running",
                "is_data_updating": IS_DATA_UPDATING,
                "is_breadth_calculating": IS_BREADTH_CALCULATING,
                "timestamp": datetime.now().isoformat()
            },
            "message": "系统运行正常" + (" (数据更新中)" if IS_DATA_UPDATING else "") + (" (计算中)" if IS_BREADTH_CALCULATING else "")
        }
    except Exception as e:
        return {
            "success": False,
            "data": {
                "database_status": "error",
                "api_status": "running",
                "is_data_updating": IS_DATA_UPDATING,
                "is_breadth_calculating": IS_BREADTH_CALCULATING,
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            },
            "message": "系统状态检查发现问题"
        }


@router.get("/scheduler/status", response_model=Dict[str, Any])
async def get_scheduler_status():
    """获取定时任务调度器状态"""
    try:
        scheduler = get_scheduler()
        status = scheduler.get_scheduler_status()
        
        return {
            "success": True,
            "data": status,
            "message": "成功获取调度器状态"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取调度器状态失败: {str(e)}")


@router.post("/scheduler/trigger", response_model=Dict[str, Any])
async def trigger_manual_update(background_tasks: BackgroundTasks, update_type: str = "daily"):
    """手动触发定时更新任务"""
    try:
        if update_type not in ["daily", "weekly", "integrity_check"]:
            raise HTTPException(status_code=400, detail="update_type 必须是 'daily', 'weekly' 或 'integrity_check'")
        
        async def manual_update_task():
            scheduler = get_scheduler()
            if update_type == "integrity_check":
                await scheduler._data_integrity_check_task()
            else:
                await scheduler.trigger_manual_update(update_type)
        
        background_tasks.add_task(manual_update_task)
        
        return {
            "success": True,
            "data": {
                "task_status": "started",
                "update_type": update_type
            },
            "message": f"已启动{update_type}类型的手动更新任务"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"启动手动更新任务失败: {str(e)}")