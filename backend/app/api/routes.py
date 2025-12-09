"""
API 路由定义
"""
from typing import List
from fastapi import APIRouter, HTTPException

from ..models.service import ServiceCreate, ServiceUpdate, ServiceResponse
from ..services.service_manager import service_manager
from ..services.proxy_generator import proxy_generator

router = APIRouter()


# ==================== 服务管理 API ====================

@router.get("/services", response_model=List[ServiceResponse])
async def list_services(include_disabled: bool = True):
    """获取所有服务列表"""
    return service_manager.list_services(include_disabled=include_disabled)


@router.get("/services/{name}", response_model=ServiceResponse)
async def get_service(name: str):
    """获取单个服务详情"""
    service = service_manager.get_service(name)
    if not service:
        raise HTTPException(status_code=404, detail=f"服务 {name} 不存在")
    return service


@router.post("/services", response_model=ServiceResponse)
async def create_service(data: ServiceCreate):
    """创建新服务"""
    try:
        return service_manager.create_service(data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/services/{name}", response_model=ServiceResponse)
async def update_service(name: str, data: ServiceUpdate):
    """更新服务配置"""
    try:
        return service_manager.update_service(name, data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/services/{name}")
async def delete_service(name: str):
    """删除服务"""
    try:
        service_manager.delete_service(name)
        return {"message": f"服务 {name} 已删除"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ==================== 服务控制 API ====================

@router.post("/services/{name}/start", response_model=ServiceResponse)
async def start_service(name: str):
    """启动服务"""
    try:
        return await service_manager.start_service(name)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/services/{name}/stop", response_model=ServiceResponse)
async def stop_service(name: str):
    """停止服务"""
    try:
        return await service_manager.stop_service(name)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/services/{name}/restart", response_model=ServiceResponse)
async def restart_service(name: str):
    """重启服务"""
    try:
        return await service_manager.restart_service(name)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 服务 URL 获取 ====================

@router.get("/services/{name}/urls")
async def get_service_urls(name: str):
    """获取服务的访问 URL"""
    service = service_manager.get_service(name)
    if not service:
        raise HTTPException(status_code=404, detail=f"服务 {name} 不存在")
    
    # 需要从内部获取 Service 对象
    internal_service = service_manager._services.get(name)
    if not internal_service:
        raise HTTPException(status_code=404, detail=f"服务 {name} 不存在")
    
    return {
        "proxy": proxy_generator.get_service_url(internal_service, internal=False),
        "direct": proxy_generator.get_service_url(internal_service, internal=True),
    }


# ==================== 系统状态 API ====================

@router.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok"}


@router.get("/stats")
async def get_stats():
    """获取系统统计信息"""
    services = service_manager.list_services()
    running = sum(1 for s in services if s.status.value == "running")
    stopped = sum(1 for s in services if s.status.value == "stopped")
    error = sum(1 for s in services if s.status.value == "error")
    
    return {
        "total": len(services),
        "running": running,
        "stopped": stopped,
        "error": error,
    }


# ==================== Nginx 管理 API ====================

@router.get("/nginx/status")
async def get_nginx_status():
    """获取 Nginx 状态"""
    from ..services.nginx_manager import nginx_manager
    return nginx_manager.get_status()


@router.get("/nginx/config")
async def get_nginx_config():
    """获取当前 Nginx 配置内容"""
    from ..core.config import settings
    config_path = settings.BASE_DIR / "nginx" / "devdock.conf"
    
    if not config_path.exists():
        return {"config": "", "message": "配置文件尚未生成"}
    
    return {
        "config": config_path.read_text(encoding='utf-8'),
        "path": str(config_path)
    }


@router.post("/nginx/generate")
async def generate_nginx_config(auto_reload: bool = True):
    """
    重新生成 Nginx 配置
    
    Args:
        auto_reload: 是否自动 reload nginx（默认 True）
    """
    services = list(service_manager._services.values())
    config, reload_success, reload_msg = proxy_generator.generate_config(
        services, 
        auto_reload=auto_reload
    )
    
    return {
        "success": True,
        "reload_success": reload_success,
        "reload_message": reload_msg,
        "services_count": len(services),
    }


@router.post("/nginx/start")
async def start_nginx():
    """启动 Nginx"""
    from ..services.nginx_manager import nginx_manager
    success, message = nginx_manager.start()
    
    if not success:
        raise HTTPException(status_code=500, detail=message)
    
    return {"success": True, "message": message}


@router.post("/nginx/stop")
async def stop_nginx():
    """停止 Nginx"""
    from ..services.nginx_manager import nginx_manager
    success, message = nginx_manager.stop()
    
    if not success:
        raise HTTPException(status_code=500, detail=message)
    
    return {"success": True, "message": message}


@router.post("/nginx/reload")
async def reload_nginx():
    """重载 Nginx 配置"""
    from ..services.nginx_manager import nginx_manager
    success, message = nginx_manager.reload()
    
    return {
        "success": success,
        "message": message,
    }


@router.post("/nginx/test")
async def test_nginx_config():
    """测试 Nginx 配置是否有效"""
    from ..services.nginx_manager import nginx_manager
    valid, message = nginx_manager.test_config()
    
    return {
        "valid": valid,
        "message": message,
    }

