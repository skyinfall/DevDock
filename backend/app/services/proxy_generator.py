"""
代理配置生成器

负责：
- 生成 Nginx 配置文件
- 生成服务访问 URL
"""
from pathlib import Path
from typing import List, Tuple
from loguru import logger

from ..core.config import settings
from ..models.service import Service


class ProxyGenerator:
    """代理配置生成器"""
    
    def __init__(self):
        self._output_path = settings.BASE_DIR / "nginx" / "devdock.conf"
    
    def generate_config(self, services: List[Service], auto_reload: bool = False) -> Tuple[str, bool, str]:
        """
        生成 Nginx 配置
        
        Args:
            services: 服务列表
            auto_reload: 是否自动重载 nginx
            
        Returns:
            (配置内容, reload是否成功, 消息)
        """
        config = settings.load_config()
        
        # 生成完整配置
        output = self._generate_full_config(services, config.server.port)
        
        # 写入文件
        self._output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._output_path, 'w', encoding='utf-8') as f:
            f.write(output)
        
        logger.info(f"已生成 Nginx 配置: {self._output_path}")
        
        # 如果需要自动 reload
        reload_success = True
        reload_msg = "配置已生成"
        
        if auto_reload:
            from .nginx_manager import nginx_manager
            reload_success, reload_msg = nginx_manager.reload()
            if reload_success:
                logger.info("Nginx 配置已自动重载")
            else:
                logger.warning(f"Nginx reload 失败: {reload_msg}")
        
        return output, reload_success, reload_msg
    
    def _generate_full_config(self, services: List[Service], port: int) -> str:
        """生成完整的 devdock.conf 配置"""
        services_config = self._generate_services_config(services)
        api_port = port + 1  # 后端 API 端口 = 统一入口端口 + 1
        
        return f"""# DevDock 服务配置文件
# 此文件由 DevDock 自动生成，请勿手动修改
# 生成时间: {self._get_timestamp()}

upstream devdock_api {{
    server 127.0.0.1:{api_port};
}}

upstream devdock_frontend {{
    server 127.0.0.1:3000;
}}

server {{
    listen {port};
    server_name _;

    # DevDock 管理界面
    location / {{
        proxy_pass http://devdock_frontend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket 支持 (Vite HMR)
        proxy_read_timeout 86400;
    }}

    # DevDock API
    location /api/ {{
        proxy_pass http://devdock_api/api/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }}

    # ===== 子服务配置 =====
{services_config}
}}
"""
    
    def _get_timestamp(self) -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def _generate_services_config(self, services: List[Service]) -> str:
        """生成服务的 Nginx 配置"""
        configs = []
        
        for service in services:
            if not service.enabled:
                continue
            
            service_config = self._generate_service_config(service)
            if service_config:
                configs.append(service_config)
        
        if not configs:
            return "    # 暂无子服务配置"
        
        return "\n".join(configs)
    
    def _generate_services_config(self, services: List[Service]) -> str:
        """生成服务的 Nginx 配置"""
        configs = []
        
        for service in services:
            if not service.enabled:
                continue
            
            service_config = self._generate_service_config(service)
            if service_config:
                configs.append(service_config)
        
        return "\n".join(configs)
    
    def _generate_service_config(self, service: Service) -> str:
        """生成单个服务的 Nginx 配置"""
        lines = []
        route_path = service.route_path
        
        # 前端配置
        if service.frontend and service.frontend.port:
            # 注意：proxy_pass 不带尾部斜杠，保留完整请求路径
            # 这样 /smart-calendar/foo 会代理到 http://127.0.0.1:3001/smart-calendar/foo
            lines.append(f"""
    # 服务: {service.name} - {service.description or '无描述'}
    location {route_path}/ {{
        proxy_pass http://127.0.0.1:{service.frontend.port};
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket 支持 (Vite HMR)
        proxy_read_timeout 86400;
    }}""")
        
        # 后端配置
        if service.backend and service.backend.port:
            lines.append(f"""
    # 服务: {service.name} - 后端 API
    location {route_path}/api/ {{
        proxy_pass http://127.0.0.1:{service.backend.port}/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }}""")
        
        return "\n".join(lines)
    
    def get_service_url(self, service: Service, internal: bool = False) -> dict:
        """获取服务的访问 URL"""
        config = settings.load_config()
        
        if internal:
            # 直接访问内部端口
            return {
                "frontend": f"http://localhost:{service.frontend.port}/" if service.frontend and service.frontend.port else None,
                "backend": f"http://localhost:{service.backend.port}/" if service.backend and service.backend.port else None,
            }
        else:
            # 通过代理访问
            base_url = f"http://localhost:{config.server.port}"
            return {
                "frontend": f"{base_url}{service.route_path}/",
                "backend": f"{base_url}{service.route_path}/api/" if service.backend else None,
            }


# 全局代理生成器实例
proxy_generator = ProxyGenerator()
