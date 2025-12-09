"""
Nginx 管理服务

负责：
- Nginx 进程管理（启动/停止/重载）
- 配置文件验证
- 状态检查
"""
import os
import subprocess
import shutil
from pathlib import Path
from typing import Optional, Tuple
from loguru import logger

from ..core.config import settings


class NginxManager:
    """Nginx 管理器"""
    
    def __init__(self):
        self._nginx_dir = settings.BASE_DIR / "nginx"
        self._config_file = self._nginx_dir / "nginx.conf"
        self._pid_file = settings.BASE_DIR / "data" / "nginx.pid"
        self._logs_dir = settings.BASE_DIR / "logs"
    
    def _ensure_dirs(self):
        """确保必要的目录存在"""
        self._logs_dir.mkdir(parents=True, exist_ok=True)
        (settings.BASE_DIR / "data").mkdir(parents=True, exist_ok=True)
    
    def _get_nginx_path(self) -> Optional[str]:
        """获取 nginx 可执行文件路径"""
        return shutil.which("nginx")
    
    def is_available(self) -> bool:
        """检查 nginx 是否可用"""
        return self._get_nginx_path() is not None
    
    def is_running(self) -> bool:
        """检查 nginx 是否正在运行"""
        if not self._pid_file.exists():
            return False
        
        try:
            pid = int(self._pid_file.read_text().strip())
            # 检查进程是否存在
            os.kill(pid, 0)
            return True
        except (ValueError, ProcessLookupError, PermissionError):
            return False
    
    def get_pid(self) -> Optional[int]:
        """获取 nginx 进程 ID"""
        if not self._pid_file.exists():
            return None
        try:
            return int(self._pid_file.read_text().strip())
        except (ValueError, FileNotFoundError):
            return None
    
    def test_config(self) -> Tuple[bool, str]:
        """
        测试 nginx 配置是否有效
        返回 (是否有效, 错误信息或成功信息)
        """
        nginx_path = self._get_nginx_path()
        if not nginx_path:
            return False, "未找到 nginx 命令"
        
        if not self._config_file.exists():
            return False, f"配置文件不存在: {self._config_file}"
        
        try:
            # 使用 -t 测试配置，-c 指定配置文件，-p 指定工作目录
            result = subprocess.run(
                [nginx_path, "-t", "-c", str(self._config_file), "-p", str(self._nginx_dir)],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                return True, "配置验证通过"
            else:
                error_msg = result.stderr or result.stdout or "配置验证失败"
                return False, error_msg.strip()
                
        except subprocess.TimeoutExpired:
            return False, "配置验证超时"
        except Exception as e:
            return False, f"配置验证出错: {str(e)}"
    
    def start(self) -> Tuple[bool, str]:
        """
        启动 nginx
        返回 (是否成功, 消息)
        """
        nginx_path = self._get_nginx_path()
        if not nginx_path:
            return False, "未找到 nginx 命令，请确保已安装 nginx"
        
        if self.is_running():
            return True, "Nginx 已在运行中"
        
        self._ensure_dirs()
        
        # 先测试配置
        valid, msg = self.test_config()
        if not valid:
            return False, f"配置验证失败: {msg}"
        
        try:
            # 启动 nginx，使用项目内的配置
            result = subprocess.run(
                [nginx_path, "-c", str(self._config_file), "-p", str(self._nginx_dir)],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                logger.info("Nginx 启动成功")
                return True, "Nginx 启动成功"
            else:
                error_msg = result.stderr or result.stdout or "启动失败"
                logger.error(f"Nginx 启动失败: {error_msg}")
                return False, f"启动失败: {error_msg.strip()}"
                
        except subprocess.TimeoutExpired:
            return False, "启动超时"
        except Exception as e:
            return False, f"启动出错: {str(e)}"
    
    def stop(self) -> Tuple[bool, str]:
        """
        停止 nginx
        返回 (是否成功, 消息)
        """
        nginx_path = self._get_nginx_path()
        if not nginx_path:
            return False, "未找到 nginx 命令"
        
        if not self.is_running():
            return True, "Nginx 未在运行"
        
        try:
            result = subprocess.run(
                [nginx_path, "-s", "stop", "-c", str(self._config_file), "-p", str(self._nginx_dir)],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                logger.info("Nginx 已停止")
                return True, "Nginx 已停止"
            else:
                error_msg = result.stderr or result.stdout or "停止失败"
                return False, f"停止失败: {error_msg.strip()}"
                
        except subprocess.TimeoutExpired:
            return False, "停止超时"
        except Exception as e:
            return False, f"停止出错: {str(e)}"
    
    def reload(self) -> Tuple[bool, str]:
        """
        重载 nginx 配置
        返回 (是否成功, 消息)
        """
        nginx_path = self._get_nginx_path()
        if not nginx_path:
            return False, "未找到 nginx 命令，请确保已安装 nginx"
        
        # 先测试配置
        valid, msg = self.test_config()
        if not valid:
            return False, f"配置验证失败，未执行 reload: {msg}"
        
        # 如果 nginx 未运行，尝试启动
        if not self.is_running():
            logger.info("Nginx 未运行，尝试启动...")
            return self.start()
        
        try:
            result = subprocess.run(
                [nginx_path, "-s", "reload", "-c", str(self._config_file), "-p", str(self._nginx_dir)],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                logger.info("Nginx 配置已重载")
                return True, "Nginx 配置已重载"
            else:
                error_msg = result.stderr or result.stdout or "重载失败"
                logger.error(f"Nginx reload 失败: {error_msg}")
                return False, f"重载失败: {error_msg.strip()}"
                
        except subprocess.TimeoutExpired:
            return False, "重载超时"
        except Exception as e:
            return False, f"重载出错: {str(e)}"
    
    def get_status(self) -> dict:
        """获取 nginx 状态信息"""
        return {
            "available": self.is_available(),
            "running": self.is_running(),
            "pid": self.get_pid(),
            "config_file": str(self._config_file),
            "nginx_path": self._get_nginx_path(),
        }


# 全局 Nginx 管理器实例
nginx_manager = NginxManager()

