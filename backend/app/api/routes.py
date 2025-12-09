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


# ==================== Nginx 配置 API ====================

@router.get("/nginx/config")
async def get_nginx_config():
    """获取生成的 Nginx 配置"""
    services = [service_manager._services[name] for name in service_manager._services]
    config = proxy_generator.generate_config(services)
    return {"config": config}


@router.post("/nginx/reload")
async def reload_nginx():
    """提示用户重载 Nginx 配置"""
    return {
        "message": "Nginx 配置已更新，请手动执行以下命令重载配置",
        "commands": [
            "sudo cp ./nginx/devdock.conf /etc/nginx/conf.d/",
            "sudo nginx -t",
            "sudo nginx -s reload"
        ]
    }

