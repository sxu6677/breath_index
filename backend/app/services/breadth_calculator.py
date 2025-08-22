from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import json

from app.database.connection import StockPriceRepository, MarketBreadthRepository, StockRepository
from app.services.data_service import DataService
from config import SP500_SECTORS


class MarketBreadthCalculator:
    def __init__(self):
        self.stock_repo = StockRepository()
        self.price_repo = StockPriceRepository()
        self.breadth_repo = MarketBreadthRepository()
        self.data_service = DataService()
    
    def calculate_industry_breadth(self, sector: str, date: str) -> Dict[str, Any]:
        """计算单个行业的广度"""
        above_sma, total_stocks = self.price_repo.get_stocks_above_sma(sector, date)
        
        if total_stocks == 0:
            return {
                "sector": sector,
                "breadth_percentage": 0.0,
                "stocks_above_sma": 0,
                "total_stocks": 0,
                "date": date
            }
        
        breadth_percentage = (above_sma / total_stocks) * 100
        
        return {
            "sector": sector,
            "breadth_percentage": round(breadth_percentage, 2),
            "stocks_above_sma": above_sma,
            "total_stocks": total_stocks,
            "date": date
        }
    
    def _get_latest_available_date(self) -> str:
        """从数据库获取有股价数据的最新日期"""
        latest_date = self.price_repo.get_latest_price_date_overall()
        if latest_date:
            print(f"✅ 找到数据库中最新的数据日期: {latest_date}")
            return latest_date
        
        # 如果数据库为空，则回退到昨天
        fallback_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        print(f"⚠️ 数据库中无价格数据，回退到昨天: {fallback_date}")
        return fallback_date

    def calculate_market_breadth(self, date: str) -> Dict[str, Any]:
        """计算市场广度（所有行业的平均值）"""
        industry_breadths = []
        calculation_details = {}
        
        # 获取所有行业的广度
        for sector in SP500_SECTORS.keys():
            industry_breadth = self.calculate_industry_breadth(sector, date)
            industry_breadths.append(industry_breadth)
            calculation_details[sector] = industry_breadth
        
        # 过滤掉没有股票的行业
        valid_industry_breadths = [ib for ib in industry_breadths if ib["total_stocks"] > 0]
        
        # 计算市场平均广度
        if valid_industry_breadths:
            total_breadth = sum(ib["breadth_percentage"] for ib in valid_industry_breadths)
            market_breadth = total_breadth / len(valid_industry_breadths)
        else:
            market_breadth = 0.0
        
        return {
            "date": date,
            "market_breadth_value": round(market_breadth, 2),
            "industry_details": calculation_details,
            "total_industries": len(valid_industry_breadths),
            "calculation_timestamp": datetime.now().isoformat()
        }
    
    def update_market_breadth_for_date(self, date: str) -> Dict[str, Any]:
        """更新指定日期的市场广度数据"""
        print("=" * 60)
        print(f"📊 开始计算 {date} 的市场广度指标...")
        print("=" * 60)
        
        # 使用数据库中最新的可用日期进行计算
        calculation_date = self._get_latest_available_date()
        print(f"🧮 正在使用日期 {calculation_date} 计算市场广度...")
        market_breadth_data = self.calculate_market_breadth(calculation_date)
        
        # 保存到数据库
        print("💾 保存计算结果到数据库...")
        self.breadth_repo.insert_market_breadth(
            date=calculation_date,
            breadth_value=market_breadth_data["market_breadth_value"],
            calculation_details=market_breadth_data["industry_details"]
        )
        
        print("=" * 60)
        print(f"✅ {calculation_date} 的市场广度计算完成")
        print(f"📈 市场广度值: {market_breadth_data['market_breadth_value']:.2f}%")
        print(f"📊 覆盖行业: {market_breadth_data['total_industries']} 个")
        print("=" * 60)
        return market_breadth_data
    
    def get_latest_market_breadth(self) -> Optional[Dict[str, Any]]:
        """获取最新的市场广度数据"""
        return self.breadth_repo.get_latest_market_breadth()
    
    def get_market_breadth_history(self, days: int = 30) -> List[Dict[str, Any]]:
        """获取历史市场广度数据"""
        return self.breadth_repo.get_market_breadth_history(days)
    
    def ensure_current_market_breadth(self) -> Dict[str, Any]:
        """确保有当前的市场广度数据"""
        print("🔍 检查当前市场广度数据...")
        
        latest_breadth = self.get_latest_market_breadth()
        
        # 检查最新广度数据的日期是否早于最新的股价日期
        latest_price_date = self._get_latest_available_date()
        
        if not latest_breadth or latest_breadth['date'] < latest_price_date:
            print(f"⚠️ 广度数据(日:{latest_breadth['date'] if latest_breadth else 'N/A'})已过时，需要为 {latest_price_date} 更新。")
            return self.update_market_breadth_for_date(latest_price_date)
        
        print("✅ 当前市场广度数据已是最新。")
        return latest_breadth
    
    def update_historical_market_breadth(self, days: int = 30):
        """更新历史市场广度数据"""
        print("=" * 80)
        print(f"🚀 开始更新过去 {days} 天的历史市场广度数据...")
        print("=" * 80)
        
        # 确保股票基本信息是最新的
        print("📋 第1步: 更新股票基本信息...")
        self.data_service.update_sp500_stocks()
        
        # 更新所有股票的历史价格数据
        print("📈 第2步: 更新股票价格数据...")
        self.data_service.update_all_stock_prices(force_update=True)
        
        # 获取所有可用的交易日
        available_dates = self.price_repo.get_available_dates(days)
        print(f"📅 找到过去 {days} 天内 {len(available_dates)} 个有效交易日。")
        
        # 计算每一天的市场广度
        print(f"🧮 第3步: 计算历史市场广度...")
        calculated_count = 0
        skipped_count = 0
        error_count = 0
        
        for i, date in enumerate(available_dates, 1):
            print(f"[{i:2d}/{len(available_dates)}] 处理日期: {date}...", end="", flush=True)
            
            # 检查该日期是否已有数据
            existing_data = self.breadth_repo.get_breadth_by_date(date)
            if existing_data:
                print(" 📅 已存在，跳过")
                skipped_count += 1
                continue
            
            try:
                result = self.calculate_market_breadth(date)
                if result:
                    # 保存到数据库
                    self.breadth_repo.insert_market_breadth(
                        date=date,
                        breadth_value=result["market_breadth_value"],
                        calculation_details=result["industry_details"]
                    )
                    print(f" ✅ 成功 ({result['market_breadth_value']:.1f}%)")
                    calculated_count += 1
                else:
                    print(" ⚠️  计算失败")
                    error_count += 1
            except Exception as e:
                print(f" ❌ 错误: {str(e)[:40]}...")
                error_count += 1
                continue
        
        print("=" * 80)
        print("🎉 历史市场广度数据更新完成")
        print(f"📊 统计: 成功 {calculated_count}, 跳过 {skipped_count}, 失败 {error_count}, 总计 {len(available_dates)} 天")
        print("=" * 80)
    
    def get_industry_rankings(self, date: str = None) -> List[Dict[str, Any]]:
        """获取各行业广度排名"""
        if date is None:
            date = self._get_latest_available_date()
        
        rankings = []
        for sector in SP500_SECTORS.keys():
            industry_breadth = self.calculate_industry_breadth(sector, date)
            if industry_breadth['total_stocks'] > 0:
                rankings.append(industry_breadth)
        
        # 按广度百分比降序排列
        rankings.sort(key=lambda x: x['breadth_percentage'], reverse=True)
        
        # 添加排名
        for i, ranking in enumerate(rankings, 1):
            ranking['rank'] = i
        
        return rankings
    
    def get_market_breadth_summary(self) -> Dict[str, Any]:
        """获取市场广度概要信息"""
        # 确保数据已更新为最新的可用状态
        latest_data = self.ensure_current_market_breadth()
        
        # 获取历史数据用于趋势分析
        history = self.get_market_breadth_history(7)  # 过去7天
        
        # 计算趋势
        trend = "stable"
        newest_avg, oldest_avg = None, None
        if len(history) >= 4: # 至少需要4天的数据来比较
            # history[0] 是最新的, history[-1] 是最旧的
            newest_avg = sum(d['market_breadth_value'] for d in history[:3]) / 3
            oldest_avg = sum(d['market_breadth_value'] for d in history[-3:]) / 3
            
            if newest_avg > oldest_avg + 5:
                trend = "improving"
            elif newest_avg < oldest_avg - 5:
                trend = "declining"
        
        # 获取行业排名
        industry_rankings = self.get_industry_rankings(latest_data['date'])
        
        # 确保排名不为空
        strongest_sector = industry_rankings[0] if industry_rankings else {}
        weakest_sector = industry_rankings[-1] if industry_rankings else {}

        return {
            "current_breadth": latest_data,
            "trend": {
                "status": trend,
                "days_analyzed": len(history),
                "recent_3day_avg": round(newest_avg, 2) if newest_avg is not None else None,
                "older_3day_avg": round(oldest_avg, 2) if oldest_avg is not None else None,
            },
            "history": history,
            "industry_rankings": industry_rankings,
            "summary": {
                "strongest_sector": strongest_sector.get('sector'),
                "strongest_sector_breadth": strongest_sector.get('breadth_percentage'),
                "weakest_sector": weakest_sector.get('sector'),
                "weakest_sector_breadth": weakest_sector.get('breadth_percentage'),
                "above_50_percent": len([r for r in industry_rankings if r.get('breadth_percentage', 0) > 50]),
                "total_sectors": len(industry_rankings)
            }
        }