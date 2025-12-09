"""
端口管理服务

负责：
- 端口自动分配
- 端口冲突检测
- 端口状态追踪
"""
import socket
from typing import Set, Optional, Dict
from loguru import logger

from ..core.config import settings, PortRange


class PortManager:
    """端口管理器"""
    
    def __init__(self):
        self._allocated_frontend_ports: Set[int] = set()
        self._allocated_backend_ports: Set[int] = set()
        self._service_ports: Dict[str, Dict[str, int]] = {}  # service_name -> {frontend: port, backend: port}
    
    def _is_port_available(self, port: int) -> bool:
        """检查端口是否可用"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                s.bind(('127.0.0.1', port))
                return True
        except (socket.error, OSError):
            return False
    
    def _allocate_from_range(self, port_range: PortRange, allocated: Set[int]) -> Optional[int]:
        """从端口范围中分配一个可用端口"""
        for port in range(port_range.start, port_range.end + 1):
            if port not in allocated and self._is_port_available(port):
                return port
        return None
    
    def allocate_frontend_port(self, service_name: str) -> Optional[int]:
        """为服务分配前端端口"""
        config = settings.load_config()
        port = self._allocate_from_range(
            config.ports.frontend,
            self._allocated_frontend_ports
        )
        if port:
            self._allocated_frontend_ports.add(port)
            if service_name not in self._service_ports:
                self._service_ports[service_name] = {}
            self._service_ports[service_name]['frontend'] = port
            logger.info(f"为服务 {service_name} 分配前端端口: {port}")
        return port
    
    def allocate_backend_port(self, service_name: str) -> Optional[int]:
        """为服务分配后端端口"""
        config = settings.load_config()
        port = self._allocate_from_range(
            config.ports.backend,
            self._allocated_backend_ports
        )
        if port:
            self._allocated_backend_ports.add(port)
            if service_name not in self._service_ports:
                self._service_ports[service_name] = {}
            self._service_ports[service_name]['backend'] = port
            logger.info(f"为服务 {service_name} 分配后端端口: {port}")
        return port
    
    def release_ports(self, service_name: str):
        """释放服务占用的端口"""
        if service_name in self._service_ports:
            ports = self._service_ports[service_name]
            if 'frontend' in ports:
                self._allocated_frontend_ports.discard(ports['frontend'])
            if 'backend' in ports:
                self._allocated_backend_ports.discard(ports['backend'])
            del self._service_ports[service_name]
            logger.info(f"释放服务 {service_name} 的端口")
    
    def get_service_ports(self, service_name: str) -> Dict[str, int]:
        """获取服务的端口信息"""
        return self._service_ports.get(service_name, {})
    
    def register_existing_ports(self, service_name: str, frontend_port: Optional[int], backend_port: Optional[int]):
        """注册已存在的端口分配（从配置恢复时使用）"""
        if service_name not in self._service_ports:
            self._service_ports[service_name] = {}
        
        if frontend_port:
            self._allocated_frontend_ports.add(frontend_port)
            self._service_ports[service_name]['frontend'] = frontend_port
        
        if backend_port:
            self._allocated_backend_ports.add(backend_port)
            self._service_ports[service_name]['backend'] = backend_port


# 全局端口管理器实例
port_manager = PortManager()


