"""
服务数据模型
"""
from enum import Enum
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class ServiceStatus(str, Enum):
    """服务状态枚举"""
    STOPPED = "stopped"      # 已停止
    STARTING = "starting"    # 启动中
    RUNNING = "running"      # 运行中
    STOPPING = "stopping"    # 停止中
    ERROR = "error"          # 错误状态


class FrontendConfig(BaseModel):
    """前端配置"""
    command: str = "npm run dev"
    port: Optional[int] = None  # 由系统分配
    env: Dict[str, str] = Field(default_factory=dict)
    
    # 运行时信息
    pid: Optional[int] = None
    status: ServiceStatus = ServiceStatus.STOPPED


class BackendConfig(BaseModel):
    """后端配置"""
    command: Optional[str] = None
    path: str = "./backend"  # 相对于服务根目录
    port: Optional[int] = None  # 由系统分配
    env: Dict[str, str] = Field(default_factory=dict)
    
    # 运行时信息
    pid: Optional[int] = None
    status: ServiceStatus = ServiceStatus.STOPPED


class Service(BaseModel):
    """服务模型"""
    name: str = Field(..., description="服务唯一标识")
    description: str = Field(default="", description="服务描述")
    path: str = Field(..., description="服务项目根目录")
    enabled: bool = Field(default=True, description="是否启用")
    
    frontend: Optional[FrontendConfig] = None
    backend: Optional[BackendConfig] = None
    
    # 计算属性
    @property
    def status(self) -> ServiceStatus:
        """获取服务整体状态"""
        statuses = []
        if self.frontend:
            statuses.append(self.frontend.status)
        if self.backend:
            statuses.append(self.backend.status)
        
        if not statuses:
            return ServiceStatus.STOPPED
        
        # 如果有任何错误，返回错误
        if ServiceStatus.ERROR in statuses:
            return ServiceStatus.ERROR
        # 如果有任何启动中/停止中，返回对应状态
        if ServiceStatus.STARTING in statuses:
            return ServiceStatus.STARTING
        if ServiceStatus.STOPPING in statuses:
            return ServiceStatus.STOPPING
        # 如果全部运行中，返回运行中
        if all(s == ServiceStatus.RUNNING for s in statuses):
            return ServiceStatus.RUNNING
        # 否则返回停止
        return ServiceStatus.STOPPED
    
    @property
    def route_path(self) -> str:
        """获取路由路径"""
        return f"/{self.name}"


class ServiceCreate(BaseModel):
    """创建服务的请求模型"""
    name: str = Field(..., description="服务唯一标识", pattern=r"^[a-z0-9-]+$")
    description: str = Field(default="", description="服务描述")
    path: str = Field(..., description="服务项目根目录")
    
    frontend_command: str = Field(default="npm run dev", description="前端启动命令")
    backend_command: Optional[str] = Field(default=None, description="后端启动命令")
    backend_path: str = Field(default="./backend", description="后端目录")


class ServiceUpdate(BaseModel):
    """更新服务的请求模型"""
    description: Optional[str] = None
    enabled: Optional[bool] = None
    frontend_command: Optional[str] = None
    backend_command: Optional[str] = None
    backend_path: Optional[str] = None


class ServiceResponse(BaseModel):
    """服务响应模型"""
    name: str
    description: str
    path: str
    enabled: bool
    status: ServiceStatus
    route_path: str
    frontend: Optional[FrontendConfig] = None
    backend: Optional[BackendConfig] = None
    
    @classmethod
    def from_service(cls, service: Service) -> "ServiceResponse":
        return cls(
            name=service.name,
            description=service.description,
            path=service.path,
            enabled=service.enabled,
            status=service.status,
            route_path=service.route_path,
            frontend=service.frontend,
            backend=service.backend,
        )


