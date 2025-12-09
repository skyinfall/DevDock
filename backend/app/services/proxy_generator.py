"""
代理配置生成器

负责：
- 生成 Nginx 配置文件
- 生成服务访问 URL
"""
from pathlib import Path
from typing import List
from loguru import logger

from ..core.config import settings
from ..models.service import Service


class ProxyGenerator:
    """代理配置生成器"""
    
    def __init__(self):
        self._template_path = settings.BASE_DIR / "nginx" / "devdock.conf.template"
        self._output_path = settings.BASE_DIR / "nginx" / "devdock.conf"
    
    def generate_config(self, services: List[Service]) -> str:
        """生成 Nginx 配置"""
        config = settings.load_config()
        
        # 读取模板
        template = self._get_template()
        
        # 生成服务配置
        services_config = self._generate_services_config(services)
        
        # 替换占位符
        output = template.replace("# {{SERVICES_CONFIG}}", services_config)
        
        # 写入文件
        self._output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._output_path, 'w', encoding='utf-8') as f:
            f.write(output)
        
        logger.info(f"已生成 Nginx 配置: {self._output_path}")
        return output
    
    def _get_template(self) -> str:
        """获取配置模板"""
        if self._template_path.exists():
            with open(self._template_path, 'r', encoding='utf-8') as f:
                return f.read()
        
        # 默认模板
        return """
server {
    listen 80;
    server_name _;
    
    # DevDock 管理界面
    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
    
    # DevDock API
    location /api/ {
        proxy_pass http://127.0.0.1:8081/api/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
    }
    
    # {{SERVICES_CONFIG}}
}
"""
    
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
            lines.append(f"""
    # 服务: {service.name} - {service.description or '无描述'}
    location {route_path}/ {{
        proxy_pass http://127.0.0.1:{service.frontend.port}/;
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
