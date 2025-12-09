"""
DevDock 后端入口
"""
import sys
from pathlib import Path
from contextlib import asynccontextmanager

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from loguru import logger

from app.api import router
from app.core.config import settings


def setup_logging():
    """配置日志"""
    config = settings.load_config()
    log_path = settings.BASE_DIR / config.logging.path
    log_path.mkdir(parents=True, exist_ok=True)
    
    # 移除默认处理器
    logger.remove()
    
    # 控制台日志
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=config.logging.level.upper()
    )
    
    # 文件日志
    logger.add(
        log_path / "devdock.log",
        rotation="10 MB",
        retention="7 days",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=config.logging.level.upper()
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动
    setup_logging()
    logger.info("=" * 50)
    logger.info("DevDock 启动中...")
    
    # 加载配置
    config = settings.load_config()
    
    # 确保必要的目录存在
    (settings.BASE_DIR / "data").mkdir(parents=True, exist_ok=True)
    (settings.BASE_DIR / "logs").mkdir(parents=True, exist_ok=True)
    
    logger.info(f"后端 API 端口: {config.server.port + 1}")
    logger.info(f"前端端口范围: {config.ports.frontend.start}-{config.ports.frontend.end}")
    logger.info(f"后端端口范围: {config.ports.backend.start}-{config.ports.backend.end}")
    logger.info("DevDock 启动完成 ✓")
    logger.info("=" * 50)
    
    yield
    
    # 关闭
    logger.info("DevDock 正在关闭...")
    
    # 停止所有运行中的服务
    from app.services.service_manager import service_manager
    from app.services.process_manager import process_manager
    
    for name, service in service_manager._services.items():
        try:
            await process_manager.stop_service(service)
            logger.info(f"已停止服务: {name}")
        except Exception as e:
            logger.error(f"停止服务 {name} 失败: {e}")
    
    logger.info("DevDock 已关闭")


# 创建 FastAPI 应用
app = FastAPI(
    title="DevDock",
    description="轻量级多服务管理平台",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册 API 路由
app.include_router(router, prefix="/api")

# 静态文件服务（前端构建产物）
frontend_dist = settings.BASE_DIR / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    
    config = settings.load_config()
    
    print(f"""
╔══════════════════════════════════════════════════════════╗
║                     DevDock 服务管理平台                    ║
╠══════════════════════════════════════════════════════════╣
║  后端 API:  http://localhost:{config.server.port + 1}                         ║
║  API 文档:  http://localhost:{config.server.port + 1}/docs                    ║
║                                                          ║
║  前端界面请单独启动:                                        ║
║  cd frontend && npm run dev                              ║
╚══════════════════════════════════════════════════════════╝
    """)
    
    uvicorn.run(
        "main:app",
        host=config.server.host,
        port=config.server.port + 1,  # 后端服务端口 = 主端口 + 1
        reload=True,
    )

