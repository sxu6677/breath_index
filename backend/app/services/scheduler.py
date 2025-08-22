import asyncio
from datetime import datetime, time, timedelta
from typing import Optional
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.events import EVENT_JOB_EXECUTED, EVENT_JOB_ERROR
import pytz

from app.services.data_service import DataService
from app.services.breadth_calculator import MarketBreadthCalculator

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataUpdateScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.data_service = DataService()
        self.breadth_calculator = MarketBreadthCalculator()
        self.is_running = False
        
        # 添加事件监听器
        self.scheduler.add_listener(self._job_listener, 
                                   EVENT_JOB_EXECUTED | EVENT_JOB_ERROR)
    
    def _job_listener(self, event):
        """监听任务执行结果"""
        if event.exception:
            logger.error(f"定时任务执行失败: {event.job_id} - {event.exception}")
        else:
            logger.info(f"定时任务执行成功: {event.job_id}")
    
    async def _daily_update_task(self):
        """每日数据更新任务"""
        try:
            logger.info("=" * 60)
            logger.info("🕐 开始执行每日定时数据更新...")
            logger.info(f"⏰ 执行时间: {datetime.now()}")
            logger.info("=" * 60)
            
            # 1. 更新S&P 500股票基本信息
            logger.info("📊 步骤1: 更新S&P 500股票基本信息...")
            self.data_service.update_sp500_stocks()
            
            # 2. 更新所有股票价格数据
            logger.info("💹 步骤2: 更新所有股票价格数据...")
            self.data_service.update_all_stock_prices(force_update=False)
            
            # 3. 更新市场广度数据
            logger.info("📈 步骤3: 更新市场广度数据...")
            self.breadth_calculator.update_historical_market_breadth(days=30)
            
            logger.info("=" * 60)
            logger.info("✅ 每日定时数据更新完成")
            logger.info("=" * 60)
            
        except Exception as e:
            logger.error(f"❌ 每日定时数据更新失败: {str(e)}")
            raise
    
    async def _weekly_maintenance_task(self):
        """每周维护任务"""
        try:
            logger.info("🔧 开始执行每周维护任务...")
            
            # 强制更新所有数据（包括已经最新的数据）
            logger.info("🔄 强制更新所有股票价格数据...")
            self.data_service.update_all_stock_prices(force_update=True)
            
            # 更新更长历史的市场广度数据
            logger.info("📊 更新90天历史市场广度数据...")
            self.breadth_calculator.update_historical_market_breadth(days=90)
            
            logger.info("✅ 每周维护任务完成")
            
        except Exception as e:
            logger.error(f"❌ 每周维护任务失败: {str(e)}")
            raise
    
    def _check_data_completeness(self, days: int = 30) -> dict:
        """检查数据完整性"""
        try:
            from app.database.connection import StockRepository
            
            # 获取最近30天的市场广度数据
            history = self.breadth_calculator.get_market_breadth_history(days)
            
            # 计算预期的交易日数量（排除周末，简化计算）
            # 实际应该更精确地排除节假日，这里简化处理
            expected_trading_days = max(1, int(days * 5 / 7))  # 大概估算
            actual_data_count = len(history)
            
            # 检查是否有明显的数据缺失（少于预期的70%）
            completeness_ratio = actual_data_count / expected_trading_days if expected_trading_days > 0 else 0
            is_complete = completeness_ratio >= 0.7
            
            # 检查最新数据的日期
            latest_date = None
            if history:
                latest_date = max(item['date'] for item in history)
            
            # 检查是否需要更新（最新数据是否过旧）
            today = datetime.now().date()
            needs_update = False
            
            if latest_date:
                latest_dt = datetime.strptime(latest_date, '%Y-%m-%d').date()
                days_old = (today - latest_dt).days
                
                # 如果最新数据超过3天（考虑周末），则认为需要更新
                needs_update = days_old > 3
            else:
                needs_update = True  # 没有数据，肯定需要更新
            
            return {
                'is_complete': is_complete,
                'needs_update': needs_update,
                'actual_data_count': actual_data_count,
                'expected_trading_days': expected_trading_days,
                'completeness_ratio': completeness_ratio,
                'latest_date': latest_date,
                'days_since_latest': (today - datetime.strptime(latest_date, '%Y-%m-%d').date()).days if latest_date else None
            }
            
        except Exception as e:
            logger.error(f"❌ 检查数据完整性失败: {str(e)}")
            return {
                'is_complete': False,
                'needs_update': True,
                'error': str(e)
            }
    
    async def _data_integrity_check_task(self):
        """每10分钟执行的数据完整性检查任务"""
        try:
            # 检查是否有更新任务正在运行
            from app.api.routes import IS_DATA_UPDATING
            
            if IS_DATA_UPDATING:
                logger.info("🔄 数据更新任务正在运行中，跳过完整性检查")
                return
            
            logger.info("🔍 执行数据完整性检查...")
            
            # 检查近30天数据完整性
            check_result = self._check_data_completeness(30)
            
            logger.info(f"📊 数据完整性检查结果:")
            logger.info(f"   - 数据完整: {'✅' if check_result['is_complete'] else '❌'}")
            logger.info(f"   - 需要更新: {'✅' if check_result['needs_update'] else '❌'}")
            logger.info(f"   - 实际数据: {check_result.get('actual_data_count', 0)} 条")
            logger.info(f"   - 预期数据: {check_result.get('expected_trading_days', 0)} 条")
            logger.info(f"   - 完整度: {check_result.get('completeness_ratio', 0):.1%}")
            logger.info(f"   - 最新日期: {check_result.get('latest_date', 'N/A')}")
            
            # 如果需要更新且没有更新任务在运行
            if check_result['needs_update'] and not IS_DATA_UPDATING:
                logger.info("🚀 检测到数据缺失，自动触发数据更新...")
                
                # 触发数据更新（使用与API相同的逻辑）
                await self._auto_data_update()
            else:
                logger.info("✅ 数据完整性良好，无需更新")
                
        except Exception as e:
            logger.error(f"❌ 数据完整性检查任务失败: {str(e)}")
    
    async def _auto_data_update(self):
        """自动数据更新（与手动更新使用相同的防重复逻辑）"""
        try:
            # 这里需要与routes.py中的更新逻辑保持一致
            from app.api.routes import IS_DATA_UPDATING
            import app.api.routes as routes
            
            # 设置更新状态
            routes.IS_DATA_UPDATING = True
            logger.info("🔄 开始自动数据更新任务...")
            
            try:
                # 更新股票基本信息
                self.data_service.update_sp500_stocks()
                # 更新股价数据
                self.data_service.update_all_stock_prices(force_update=False)
                # 更新市场广度数据
                self.breadth_calculator.update_historical_market_breadth(days=30)
                logger.info("✅ 自动数据更新任务完成")
            except Exception as e:
                logger.error(f"❌ 自动数据更新任务失败: {e}")
                raise
            finally:
                routes.IS_DATA_UPDATING = False
                
        except Exception as e:
            logger.error(f"❌ 自动数据更新失败: {str(e)}")
            raise
    
    def start_scheduler(self):
        """启动定时任务调度器"""
        try:
            # 美国东部时间
            eastern_tz = pytz.timezone('America/New_York')
            
            # 每个交易日的下午6点（美股收盘后2小时）更新数据
            self.scheduler.add_job(
                self._daily_update_task,
                trigger=CronTrigger(
                    hour=18,  # 下午6点
                    minute=0,
                    day_of_week='mon-fri',  # 周一到周五
                    timezone=eastern_tz
                ),
                id='daily_data_update',
                name='每日数据更新',
                max_instances=1,  # 防止重复执行
                coalesce=True,    # 合并错过的任务
                misfire_grace_time=3600  # 错过任务的容错时间（1小时）
            )
            
            # 每周六晚上11点执行维护任务
            self.scheduler.add_job(
                self._weekly_maintenance_task,
                trigger=CronTrigger(
                    hour=23,  # 晚上11点
                    minute=0,
                    day_of_week='sat',  # 周六
                    timezone=eastern_tz
                ),
                id='weekly_maintenance',
                name='每周维护任务',
                max_instances=1,
                coalesce=True,
                misfire_grace_time=3600
            )
            
            # 每10分钟执行数据完整性检查
            self.scheduler.add_job(
                self._data_integrity_check_task,
                trigger=IntervalTrigger(minutes=10),
                id='data_integrity_check',
                name='数据完整性检查',
                max_instances=1,
                coalesce=True,
                misfire_grace_time=300  # 错过任务的容错时间（5分钟）
            )
            
            # 启动调度器
            self.scheduler.start()
            self.is_running = True
            
            logger.info("🚀 定时任务调度器已启动")
            logger.info("📅 每日更新时间: 美东时间18:00 (交易日)")
            logger.info("🔧 每周维护时间: 美东时间周六23:00")
            logger.info("🔍 数据完整性检查: 每10分钟执行一次")
            
        except Exception as e:
            logger.error(f"❌ 启动定时任务调度器失败: {str(e)}")
            raise
    
    def stop_scheduler(self):
        """停止定时任务调度器"""
        try:
            if self.is_running and self.scheduler.running:
                self.scheduler.shutdown(wait=True)
                self.is_running = False
                logger.info("⏹️ 定时任务调度器已停止")
        except Exception as e:
            logger.error(f"❌ 停止定时任务调度器失败: {str(e)}")
    
    def get_scheduler_status(self) -> dict:
        """获取调度器状态"""
        jobs_info = []
        if self.scheduler.running:
            for job in self.scheduler.get_jobs():
                next_run = job.next_run_time
                jobs_info.append({
                    'id': job.id,
                    'name': job.name,
                    'next_run_time': next_run.isoformat() if next_run else None,
                    'next_run_time_local': next_run.strftime('%Y-%m-%d %H:%M:%S %Z') if next_run else None
                })
        
        return {
            'is_running': self.is_running,
            'scheduler_running': self.scheduler.running if hasattr(self.scheduler, 'running') else False,
            'jobs': jobs_info,
            'total_jobs': len(jobs_info)
        }
    
    async def trigger_manual_update(self, update_type: str = 'daily'):
        """手动触发更新任务"""
        try:
            if update_type == 'daily':
                logger.info("🔄 手动触发每日数据更新...")
                await self._daily_update_task()
            elif update_type == 'weekly':
                logger.info("🔄 手动触发每周维护任务...")
                await self._weekly_maintenance_task()
            else:
                raise ValueError(f"不支持的更新类型: {update_type}")
                
        except Exception as e:
            logger.error(f"❌ 手动触发更新失败: {str(e)}")
            raise

# 全局调度器实例
scheduler_instance: Optional[DataUpdateScheduler] = None

def get_scheduler() -> DataUpdateScheduler:
    """获取调度器实例（单例模式）"""
    global scheduler_instance
    if scheduler_instance is None:
        scheduler_instance = DataUpdateScheduler()
    return scheduler_instance

async def initialize_scheduler():
    """初始化并启动调度器"""
    try:
        scheduler = get_scheduler()
        if not scheduler.is_running:
            scheduler.start_scheduler()
        return scheduler
    except Exception as e:
        logger.error(f"❌ 初始化调度器失败: {str(e)}")
        raise

async def shutdown_scheduler():
    """关闭调度器"""
    global scheduler_instance
    if scheduler_instance and scheduler_instance.is_running:
        scheduler_instance.stop_scheduler()
        scheduler_instance = None