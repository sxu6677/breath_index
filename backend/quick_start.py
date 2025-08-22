#!/usr/bin/env python3
"""
快速启动脚本 - 用于Docker容器快速启动
"""
import os
import sys

# 添加当前目录到Python路径
sys.path.insert(0, '/app')
os.environ['PYTHONPATH'] = '/app'

def main():
    """快速启动主函数"""
    print("🚀 快速启动模式...")
    
    try:
        # 导入必要的模块
        from app.main import app
        import uvicorn
        
        print("✅ 应用模块加载成功")
        print("🌐 启动Web服务器...")
        
        # 启动uvicorn服务器
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            log_level="info",
            access_log=True
        )
        
    except Exception as e:
        print(f"❌ 启动失败: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()