#!/usr/bin/env python3
"""
快速诊断和修复股价数据问题
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.connection import DatabaseManager, StockRepository, StockPriceRepository

def check_database_status():
    """检查数据库状态"""
    print("🔍 检查数据库状态...")
    
    db_manager = DatabaseManager()
    
    try:
        # 检查stocks表
        stocks_count = db_manager.execute_query("SELECT COUNT(*) as count FROM stocks")[0]['count']
        print(f"📊 stocks表记录数: {stocks_count}")
        
        # 检查stock_prices表
        prices_count = db_manager.execute_query("SELECT COUNT(*) as count FROM stock_prices")[0]['count']
        print(f"📈 stock_prices表记录数: {prices_count}")
        
        if prices_count == 0:
            print("❌ 发现问题：stock_prices表没有数据！")
            return True
        else:
            print("✅ stock_prices表有数据")
            return False
            
    except Exception as e:
        print(f"❌ 数据库检查失败: {e}")
        return True

def quick_fix():
    """快速修复方法"""
    print("\n🔧 执行快速修复...")
    
    try:
        from app.services.data_service import DataService
        
        data_service = DataService()
        
        # 获取前5只股票进行测试修复
        stock_repo = StockRepository()
        stocks = stock_repo.get_all_stocks()[:5]
        
        if not stocks:
            print("❌ 没有股票数据，请先运行股票更新")
            return False
            
        print(f"📊 尝试修复前 {len(stocks)} 只股票的价格数据...")
        
        success_count = 0
        for i, stock in enumerate(stocks, 1):
            symbol = stock['symbol']
            print(f"[{i}/{len(stocks)}] 修复 {symbol}...", end="", flush=True)
            
            try:
                # 强制更新
                if data_service.update_stock_prices(symbol, force_update=True):
                    success_count += 1
                    print(" ✅")
                else:
                    print(" ❌")
            except Exception as e:
                print(f" ❌ 错误: {e}")
        
        print(f"\n📊 修复结果: 成功 {success_count}/{len(stocks)}")
        
        # 验证修复结果
        db_manager = DatabaseManager()
        prices_count = db_manager.execute_query("SELECT COUNT(*) as count FROM stock_prices")[0]['count']
        print(f"📈 修复后 stock_prices 记录数: {prices_count}")
        
        return prices_count > 0
        
    except Exception as e:
        print(f"❌ 快速修复失败: {e}")
        return False

if __name__ == "__main__":
    print("🚀 股价数据快速修复工具")
    print("=" * 40)
    
    needs_fix = check_database_status()
    
    if needs_fix:
        print("\n⚠️ 检测到股价数据缺失，开始修复...")
        success = quick_fix()
        
        if success:
            print("\n✅ 修复完成！请重新访问前端页面。")
        else:
            print("\n❌ 修复失败，请查看错误信息或联系技术支持。")
    else:
        print("\n✅ 数据库状态正常，无需修复。")