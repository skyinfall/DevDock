"""
进程管理服务

负责：
- 启动/停止/重启服务进程
- 进程状态监控
- 服务配置自动修改
"""
import os
import signal
import subprocess
import asyncio
from pathlib import Path
from typing import Optional, Dict, Any
import psutil
from loguru import logger

from ..models.service import Service, ServiceStatus, FrontendConfig, BackendConfig
from .port_manager import port_manager


class ProcessManager:
    """进程管理器"""
    
    def __init__(self):
        self._processes: Dict[str, Dict[str, subprocess.Popen]] = {}  # service_name -> {frontend: process, backend: process}
    
    def _prepare_frontend_env(self, service: Service, port: int) -> Dict[str, str]:
        """准备前端服务的环境变量"""
        from ..core.config import settings
        
        env = os.environ.copy()
        config = settings.load_config()
        
        # 设置端口环境变量（支持多种前端框架）
        env['PORT'] = str(port)
        env['VITE_PORT'] = str(port)
        env['DEV_SERVER_PORT'] = str(port)
        
        # 设置允许的主机名（用于 Vite 安全检查）
        # 格式：逗号分隔的主机名列表
        if config.server.allowed_hosts:
            env['VITE_ALLOWED_HOSTS'] = ','.join(config.server.allowed_hosts)
        
        # 合并用户自定义环境变量
        if service.frontend and service.frontend.env:
            env.update(service.frontend.env)
        
        return env
    
    def _prepare_backend_env(self, service: Service, port: int) -> Dict[str, str]:
        """准备后端服务的环境变量"""
        env = os.environ.copy()
        
        # 设置端口环境变量
        env['PORT'] = str(port)
        env['API_PORT'] = str(port)
        
        # 合并用户自定义环境变量
        if service.backend and service.backend.env:
            env.update(service.backend.env)
        
        return env
    
    def _build_frontend_command(self, service: Service, port: int) -> str:
        """构建前端启动命令"""
        if not service.frontend:
            return ""
        
        base_command = service.frontend.command or "npm run dev"
        base_path = f"/{service.name}/"  # 子路径，如 /smart-calendar/
        
        # 根据命令类型添加端口和 base 参数
        if 'vite' in base_command.lower() or 'npm run dev' in base_command:
            # Vite 项目：添加 --port 和 --base 参数
            args = []
            if '--port' not in base_command:
                args.append(f"--port {port}")
            if '--base' not in base_command:
                args.append(f"--base {base_path}")
            
            if args:
                return f"{base_command} -- {' '.join(args)}"
        elif 'next' in base_command.lower():
            # Next.js 项目：通过环境变量设置 basePath
            # 注意：Next.js 的 basePath 需要在 next.config.js 中配置
            if '-p' not in base_command and '--port' not in base_command:
                return f"{base_command} -p {port}"
        
        return base_command
    
    def _build_backend_command(self, service: Service, port: int) -> str:
        """构建后端启动命令"""
        if not service.backend or not service.backend.command:
            return ""
        
        base_command = service.backend.command
        
        # 根据命令类型添加端口参数
        if 'uvicorn' in base_command:
            if '--port' not in base_command:
                return f"{base_command} --port {port}"
        elif 'flask' in base_command.lower():
            if '--port' not in base_command and '-p' not in base_command:
                return f"{base_command} --port {port}"
        elif 'gunicorn' in base_command:
            if '-b' not in base_command and '--bind' not in base_command:
                return f"{base_command} -b 127.0.0.1:{port}"
        
        return base_command
    
    async def start_service(self, service: Service) -> bool:
        """启动服务"""
        try:
            service_name = service.name
            
            if service_name not in self._processes:
                self._processes[service_name] = {}
            
            # 启动前端
            if service.frontend:
                frontend_port = service.frontend.port
                if not frontend_port:
                    frontend_port = port_manager.allocate_frontend_port(service_name)
                    if not frontend_port:
                        logger.error(f"无法为服务 {service_name} 分配前端端口")
                        return False
                    service.frontend.port = frontend_port
                
                # 检测是否是 Vite 项目，如果是则注入 allowedHosts 配置
                from .config_modifier import config_modifier
                framework = config_modifier.detect_frontend_framework(service.path)
                if framework == 'vite':
                    config_modifier.inject_vite_allowed_hosts(service.path)
                
                env = self._prepare_frontend_env(service, frontend_port)
                command = self._build_frontend_command(service, frontend_port)
                
                logger.info(f"启动前端服务 {service_name}: {command}")
                
                process = subprocess.Popen(
                    command,
                    shell=True,
                    cwd=service.path,
                    env=env,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    preexec_fn=os.setsid if os.name != 'nt' else None
                )
                
                self._processes[service_name]['frontend'] = process
                service.frontend.pid = process.pid
                service.frontend.status = ServiceStatus.RUNNING
            
            # 启动后端
            if service.backend and service.backend.command:
                backend_port = service.backend.port
                if not backend_port:
                    backend_port = port_manager.allocate_backend_port(service_name)
                    if not backend_port:
                        logger.error(f"无法为服务 {service_name} 分配后端端口")
                        return False
                    service.backend.port = backend_port
                
                backend_path = Path(service.path) / service.backend.path
                env = self._prepare_backend_env(service, backend_port)
                command = self._build_backend_command(service, backend_port)
                
                logger.info(f"启动后端服务 {service_name}: {command}")
                
                process = subprocess.Popen(
                    command,
                    shell=True,
                    cwd=str(backend_path),
                    env=env,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    preexec_fn=os.setsid if os.name != 'nt' else None
                )
                
                self._processes[service_name]['backend'] = process
                service.backend.pid = process.pid
                service.backend.status = ServiceStatus.RUNNING
            
            logger.info(f"服务 {service_name} 启动成功")
            return True
            
        except Exception as e:
            logger.error(f"启动服务 {service.name} 失败: {e}")
            return False
    
    async def stop_service(self, service: Service) -> bool:
        """停止服务"""
        try:
            service_name = service.name
            
            if service_name not in self._processes:
                return True
            
            processes = self._processes[service_name]
            
            # 停止前端
            if 'frontend' in processes:
                process = processes['frontend']
                self._terminate_process(process)
                if service.frontend:
                    service.frontend.status = ServiceStatus.STOPPED
                    service.frontend.pid = None
            
            # 停止后端
            if 'backend' in processes:
                process = processes['backend']
                self._terminate_process(process)
                if service.backend:
                    service.backend.status = ServiceStatus.STOPPED
                    service.backend.pid = None
            
            del self._processes[service_name]
            logger.info(f"服务 {service_name} 已停止")
            return True
            
        except Exception as e:
            logger.error(f"停止服务 {service.name} 失败: {e}")
            return False
    
    def _terminate_process(self, process: subprocess.Popen):
        """终止进程及其子进程"""
        try:
            if os.name != 'nt':
                # Unix: 终止整个进程组
                os.killpg(os.getpgid(process.pid), signal.SIGTERM)
            else:
                # Windows
                parent = psutil.Process(process.pid)
                for child in parent.children(recursive=True):
                    child.terminate()
                parent.terminate()
        except (ProcessLookupError, psutil.NoSuchProcess):
            pass
    
    async def restart_service(self, service: Service) -> bool:
        """重启服务"""
        await self.stop_service(service)
        await asyncio.sleep(1)  # 等待端口释放
        return await self.start_service(service)
    
    def check_service_status(self, service: Service) -> ServiceStatus:
        """检查服务状态"""
        service_name = service.name
        
        if service_name not in self._processes:
            return ServiceStatus.STOPPED
        
        processes = self._processes[service_name]
        
        # 如果进程字典为空，返回 STOPPED
        if not processes:
            return ServiceStatus.STOPPED
        
        all_running = True
        any_error = False
        
        for ptype, process in processes.items():
            if process.poll() is not None:
                # 进程已退出
                if process.returncode != 0:
                    any_error = True
                all_running = False
        
        if any_error:
            return ServiceStatus.ERROR
        if all_running:
            return ServiceStatus.RUNNING
        return ServiceStatus.STOPPED


# 全局进程管理器实例
process_manager = ProcessManager()

