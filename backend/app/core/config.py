"""
DevDock 配置管理模块
"""
from pathlib import Path
from typing import Optional, List
import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class PortRange(BaseModel):
    """端口范围配置"""
    start: int = 3001
    end: int = 3100


class PortsConfig(BaseModel):
    """端口配置"""
    frontend: PortRange = PortRange(start=3001, end=3100)
    backend: PortRange = PortRange(start=5001, end=5100)


class ProxyConfig(BaseModel):
    """代理配置"""
    type: str = "nginx"
    config_path: str = "./nginx/devdock.conf"


class LoggingConfig(BaseModel):
    """日志配置"""
    level: str = "info"
    path: str = "./logs"


class HealthCheckConfig(BaseModel):
    """健康检查配置"""
    enabled: bool = True
    interval: int = 30
    timeout: int = 5


class ServerConfig(BaseModel):
    """服务器配置"""
    port: int = 18080  # Nginx 统一入口端口
    host: str = "0.0.0.0"
    # 允许访问的主机名列表（用于 Vite 开发服务器安全检查）
    allowed_hosts: List[str] = Field(default_factory=lambda: ["localhost", "127.0.0.1"])


class DevDockConfig(BaseModel):
    """DevDock 主配置"""
    server: ServerConfig = ServerConfig()
    ports: PortsConfig = PortsConfig()
    proxy: ProxyConfig = ProxyConfig()
    logging: LoggingConfig = LoggingConfig()
    health_check: HealthCheckConfig = HealthCheckConfig()


class Settings(BaseSettings):
    """应用设置"""
    # 项目根目录
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent.parent
    
    # 配置文件路径
    CONFIG_PATH: Path = BASE_DIR / "config" / "devdock.yaml"
    SERVICES_CONFIG_PATH: Path = BASE_DIR / "config" / "services.yaml"
    
    # 运行时状态文件
    RUNTIME_STATE_PATH: Path = BASE_DIR / "data" / "runtime_state.yaml"
    
    # DevDock 配置（从配置文件加载）
    devdock: Optional[DevDockConfig] = None
    
    def load_config(self) -> DevDockConfig:
        """从配置文件加载配置"""
        if self.CONFIG_PATH.exists():
            with open(self.CONFIG_PATH, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)
                self.devdock = DevDockConfig(**config_data)
        else:
            self.devdock = DevDockConfig()
        return self.devdock
    
    class Config:
        env_file = ".env"


# 全局设置实例
settings = Settings()


