"""
服务管理器

负责：
- 服务的增删改查
- 配置文件的读写
- 服务状态的维护
"""
import yaml
from pathlib import Path
from typing import List, Optional, Dict
from loguru import logger

from ..core.config import settings
from ..models.service import (
    Service, ServiceCreate, ServiceUpdate, ServiceResponse,
    FrontendConfig, BackendConfig, ServiceStatus
)
from .port_manager import port_manager
from .process_manager import process_manager
from .proxy_generator import proxy_generator


class ServiceManager:
    """服务管理器"""
    
    def __init__(self):
        self._services: Dict[str, Service] = {}
        self._load_services()
    
    def _load_services(self):
        """从配置文件加载服务"""
        config_path = settings.SERVICES_CONFIG_PATH
        
        if not config_path.exists():
            logger.info("服务配置文件不存在，将创建空配置")
            return
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f) or {}
            
            services_data = config_data.get('services', [])
            
            for svc_data in services_data:
                # 构建 Service 对象
                frontend_data = svc_data.get('frontend')
                backend_data = svc_data.get('backend')
                
                frontend = None
                if frontend_data:
                    frontend = FrontendConfig(**frontend_data)
                    # 注册已分配的端口
                    if frontend.port:
                        port_manager.register_existing_ports(
                            svc_data['name'],
                            frontend_port=frontend.port,
                            backend_port=None
                        )
                
                backend = None
                if backend_data:
                    backend = BackendConfig(**backend_data)
                    if backend.port:
                        port_manager.register_existing_ports(
                            svc_data['name'],
                            frontend_port=None,
                            backend_port=backend.port
                        )
                
                service = Service(
                    name=svc_data['name'],
                    description=svc_data.get('description', ''),
                    path=svc_data['path'],
                    enabled=svc_data.get('enabled', True),
                    frontend=frontend,
                    backend=backend,
                )
                
                self._services[service.name] = service
            
            logger.info(f"已加载 {len(self._services)} 个服务配置")
            
        except Exception as e:
            logger.error(f"加载服务配置失败: {e}")
    
    def _save_services(self):
        """保存服务配置到文件"""
        config_path = settings.SERVICES_CONFIG_PATH
        
        # 确保目录存在
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        services_data = []
        for service in self._services.values():
            svc_dict = {
                'name': service.name,
                'description': service.description,
                'path': service.path,
                'enabled': service.enabled,
            }
            
            if service.frontend:
                svc_dict['frontend'] = {
                    'command': service.frontend.command,
                    'port': service.frontend.port,
                    'env': service.frontend.env,
                }
            
            if service.backend:
                svc_dict['backend'] = {
                    'command': service.backend.command,
                    'path': service.backend.path,
                    'port': service.backend.port,
                    'env': service.backend.env,
                }
            
            services_data.append(svc_dict)
        
        config_data = {'services': services_data}
        
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config_data, f, allow_unicode=True, default_flow_style=False)
        
        logger.info("服务配置已保存")
    
    def list_services(self, include_disabled: bool = True) -> List[ServiceResponse]:
        """获取所有服务"""
        services = []
        for service in self._services.values():
            if include_disabled or service.enabled:
                # 更新运行状态
                service_status = process_manager.check_service_status(service)
                if service.frontend:
                    service.frontend.status = service_status
                if service.backend:
                    service.backend.status = service_status
                services.append(ServiceResponse.from_service(service))
        return services
    
    def get_service(self, name: str) -> Optional[ServiceResponse]:
        """获取单个服务"""
        service = self._services.get(name)
        if service:
            return ServiceResponse.from_service(service)
        return None
    
    def create_service(self, data: ServiceCreate) -> ServiceResponse:
        """创建新服务"""
        if data.name in self._services:
            raise ValueError(f"服务 {data.name} 已存在")
        
        # 验证路径存在
        if not Path(data.path).exists():
            raise ValueError(f"服务路径不存在: {data.path}")
        
        # 分配端口
        frontend_port = port_manager.allocate_frontend_port(data.name)
        if not frontend_port:
            raise RuntimeError("无法分配前端端口")
        
        frontend = FrontendConfig(
            command=data.frontend_command,
            port=frontend_port,
        )
        
        backend = None
        if data.backend_command:
            backend_port = port_manager.allocate_backend_port(data.name)
            if not backend_port:
                raise RuntimeError("无法分配后端端口")
            
            backend = BackendConfig(
                command=data.backend_command,
                path=data.backend_path,
                port=backend_port,
            )
        
        service = Service(
            name=data.name,
            description=data.description,
            path=data.path,
            frontend=frontend,
            backend=backend,
        )
        
        self._services[data.name] = service
        self._save_services()
        
        # 生成代理配置并尝试 reload nginx
        _, reload_success, reload_msg = proxy_generator.generate_config(
            list(self._services.values()), 
            auto_reload=True
        )
        
        logger.info(f"创建服务: {data.name}")
        
        response = ServiceResponse.from_service(service)
        # 将 nginx reload 结果附加到响应中（通过日志记录）
        if not reload_success:
            logger.warning(f"服务已创建，但 Nginx reload 失败: {reload_msg}")
        
        return response
    
    def update_service(self, name: str, data: ServiceUpdate) -> ServiceResponse:
        """更新服务配置"""
        if name not in self._services:
            raise ValueError(f"服务 {name} 不存在")
        
        service = self._services[name]
        
        if data.description is not None:
            service.description = data.description
        if data.enabled is not None:
            service.enabled = data.enabled
        if data.frontend_command is not None and service.frontend:
            service.frontend.command = data.frontend_command
        if data.backend_command is not None:
            if service.backend:
                service.backend.command = data.backend_command
        if data.backend_path is not None and service.backend:
            service.backend.path = data.backend_path
        
        self._save_services()
        
        logger.info(f"更新服务: {name}")
        return ServiceResponse.from_service(service)
    
    def delete_service(self, name: str) -> bool:
        """删除服务"""
        if name not in self._services:
            raise ValueError(f"服务 {name} 不存在")
        
        service = self._services[name]
        
        # 先停止服务
        if service.status == ServiceStatus.RUNNING:
            import asyncio
            asyncio.create_task(process_manager.stop_service(service))
        
        # 释放端口
        port_manager.release_ports(name)
        
        # 删除服务
        del self._services[name]
        self._save_services()
        
        # 重新生成代理配置并尝试 reload nginx
        _, reload_success, reload_msg = proxy_generator.generate_config(
            list(self._services.values()),
            auto_reload=True
        )
        
        if not reload_success:
            logger.warning(f"服务已删除，但 Nginx reload 失败: {reload_msg}")
        
        logger.info(f"删除服务: {name}")
        return True
    
    async def start_service(self, name: str) -> ServiceResponse:
        """启动服务"""
        if name not in self._services:
            raise ValueError(f"服务 {name} 不存在")
        
        service = self._services[name]
        
        if not service.enabled:
            raise ValueError(f"服务 {name} 已禁用")
        
        success = await process_manager.start_service(service)
        if not success:
            raise RuntimeError(f"启动服务 {name} 失败")
        
        self._save_services()
        return ServiceResponse.from_service(service)
    
    async def stop_service(self, name: str) -> ServiceResponse:
        """停止服务"""
        if name not in self._services:
            raise ValueError(f"服务 {name} 不存在")
        
        service = self._services[name]
        
        success = await process_manager.stop_service(service)
        if not success:
            raise RuntimeError(f"停止服务 {name} 失败")
        
        self._save_services()
        return ServiceResponse.from_service(service)
    
    async def restart_service(self, name: str) -> ServiceResponse:
        """重启服务"""
        if name not in self._services:
            raise ValueError(f"服务 {name} 不存在")
        
        service = self._services[name]
        
        success = await process_manager.restart_service(service)
        if not success:
            raise RuntimeError(f"重启服务 {name} 失败")
        
        self._save_services()
        return ServiceResponse.from_service(service)


# 全局服务管理器实例
service_manager = ServiceManager()

