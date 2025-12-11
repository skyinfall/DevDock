"""
服务配置修改器

负责：
- 自动修改前端服务的端口配置
- 支持多种前端框架 (Vite, CRA, Next.js 等)
"""
import re
import json
from pathlib import Path
from typing import Optional
from loguru import logger


class ConfigModifier:
    """配置修改器"""
    
    # 需要注入到 vite.config 头部的代码（读取 VITE_ALLOWED_HOSTS 环境变量）
    VITE_ALLOWED_HOSTS_MARKER = '// [DevDock] 从环境变量读取允许的主机名'
    VITE_ALLOWED_HOSTS_INJECTION = '''// [DevDock] 从环境变量读取允许的主机名
const __devdock_allowedHosts = process.env.VITE_ALLOWED_HOSTS
  ? process.env.VITE_ALLOWED_HOSTS.split(',')
  : undefined;
'''
    
    def modify_vite_config(self, project_path: str, port: int) -> bool:
        """修改 Vite 配置文件"""
        vite_configs = [
            Path(project_path) / "vite.config.ts",
            Path(project_path) / "vite.config.js",
            Path(project_path) / "vite.config.mts",
            Path(project_path) / "vite.config.mjs",
        ]
        
        for config_path in vite_configs:
            if config_path.exists():
                return self._modify_vite_file(config_path, port)
        
        # 如果没有配置文件，可以通过命令行参数设置端口
        logger.info(f"未找到 Vite 配置文件，将使用命令行参数设置端口")
        return True
    
    def _modify_vite_file(self, config_path: Path, port: int) -> bool:
        """修改 Vite 配置文件"""
        try:
            content = config_path.read_text(encoding='utf-8')
            
            # 检查是否已有 server.port 配置
            if 'server' in content and 'port' in content:
                # 使用更健壮的方法：找到 server 块并修改其中的 port
                modified = self._modify_port_in_server_block(content, port)
                if modified and modified != content:
                    config_path.write_text(modified, encoding='utf-8')
                    logger.info(f"已修改 {config_path} 的端口为 {port}")
                    return True
            
            # 如果没有 server 配置，添加一个
            # 寻找 export default defineConfig 或类似的导出语句
            patterns = [
                (r'(defineConfig\s*\(\s*{)', rf'\1\n  server: {{ port: {port} }},'),
                (r'(export\s+default\s+{)', rf'\1\n  server: {{ port: {port} }},'),
            ]
            
            for pattern, replacement in patterns:
                if re.search(pattern, content):
                    content = re.sub(pattern, replacement, content, count=1)
                    config_path.write_text(content, encoding='utf-8')
                    logger.info(f"已在 {config_path} 添加端口配置 {port}")
                    return True
            
            logger.warning(f"无法自动修改 {config_path}，将使用命令行参数")
            return True
            
        except Exception as e:
            logger.error(f"修改 Vite 配置失败: {e}")
            return False
    
    def _modify_port_in_server_block(self, content: str, port: int) -> Optional[str]:
        """
        在 server 块中修改 port 值
        使用括号匹配算法处理嵌套结构
        """
        # 找到 server: { 或 server : { 的位置
        server_match = re.search(r'server\s*:\s*\{', content)
        if not server_match:
            return None
        
        server_start = server_match.end() - 1  # 指向 '{'
        
        # 使用括号匹配找到 server 块的结束位置
        server_end = self._find_matching_brace(content, server_start)
        if server_end == -1:
            return None
        
        # 提取 server 块内容
        server_block = content[server_start:server_end + 1]
        
        # 在 server 块内查找并替换 port 值
        # 匹配 port: 数字 或 port : 数字（考虑各种空格情况）
        port_pattern = r'(port\s*:\s*)\d+'
        if re.search(port_pattern, server_block):
            new_server_block = re.sub(port_pattern, rf'\g<1>{port}', server_block, count=1)
            return content[:server_start] + new_server_block + content[server_end + 1:]
        
        return None
    
    def _find_matching_brace(self, content: str, start: int) -> int:
        """
        从 start 位置（应该是 '{'）开始，找到匹配的 '}'
        正确处理嵌套的大括号
        """
        if start >= len(content) or content[start] != '{':
            return -1
        
        depth = 0
        in_string = False
        string_char = None
        i = start
        
        while i < len(content):
            char = content[i]
            
            # 处理字符串（忽略字符串内的括号）
            if char in ('"', "'", '`') and (i == 0 or content[i-1] != '\\'):
                if not in_string:
                    in_string = True
                    string_char = char
                elif char == string_char:
                    in_string = False
                    string_char = None
            
            # 不在字符串内时计算括号深度
            if not in_string:
                if char == '{':
                    depth += 1
                elif char == '}':
                    depth -= 1
                    if depth == 0:
                        return i
            
            i += 1
        
        return -1  # 未找到匹配的括号
    
    def inject_vite_allowed_hosts(self, project_path: str) -> bool:
        """
        在 Vite 配置文件中注入 allowedHosts 配置
        使其从环境变量 VITE_ALLOWED_HOSTS 读取允许的主机名列表
        """
        vite_configs = [
            Path(project_path) / "vite.config.ts",
            Path(project_path) / "vite.config.js",
            Path(project_path) / "vite.config.mts",
            Path(project_path) / "vite.config.mjs",
        ]
        
        for config_path in vite_configs:
            if config_path.exists():
                return self._inject_allowed_hosts_to_vite(config_path)
        
        logger.info(f"未找到 Vite 配置文件，跳过 allowedHosts 注入")
        return True
    
    def _inject_allowed_hosts_to_vite(self, config_path: Path) -> bool:
        """在 Vite 配置文件中注入 allowedHosts"""
        try:
            content = config_path.read_text(encoding='utf-8')
            modified = False
            
            # 检查是否已经注入过
            if self.VITE_ALLOWED_HOSTS_MARKER in content:
                logger.debug(f"{config_path} 已包含 allowedHosts 注入代码")
            else:
                # 在文件开头（import 语句之后）注入变量声明
                # 查找最后一个 import 语句的位置
                import_matches = list(re.finditer(r'^import\s+.*?[\'"][^\'"]+[\'"];?\s*$', content, re.MULTILINE))
                if import_matches:
                    # 在最后一个 import 后插入
                    last_import_end = import_matches[-1].end()
                    content = content[:last_import_end] + '\n\n' + self.VITE_ALLOWED_HOSTS_INJECTION + content[last_import_end:]
                else:
                    # 没有 import 语句，在文件开头插入
                    content = self.VITE_ALLOWED_HOSTS_INJECTION + '\n' + content
                modified = True
                logger.info(f"已在 {config_path} 注入 allowedHosts 变量声明")
            
            # 检查 server 块中是否已有 allowedHosts 配置（注意：要检查配置项，不是变量名）
            # 使用正则匹配 "allowedHosts:" 或 "allowedHosts :" 来避免匹配变量名
            if not re.search(r'allowedHosts\s*:', content):
                # 在 server 块中添加 allowedHosts
                new_content = self._add_allowed_hosts_to_server_block(content)
                if new_content != content:
                    content = new_content
                    modified = True
                    logger.info(f"已在 {config_path} 的 server 块中添加 allowedHosts")
            
            if modified:
                config_path.write_text(content, encoding='utf-8')
            
            return True
            
        except Exception as e:
            logger.error(f"注入 allowedHosts 失败: {e}")
            return False
    
    def _add_allowed_hosts_to_server_block(self, content: str) -> str:
        """在 server 块中添加 allowedHosts 配置"""
        # 找到 server: { 的位置
        server_match = re.search(r'server\s*:\s*\{', content)
        if not server_match:
            # 没有 server 块，尝试添加
            patterns = [
                (r'(defineConfig\s*\(\s*{)', r'\1\n  server: { allowedHosts: __devdock_allowedHosts },'),
                (r'(export\s+default\s+{)', r'\1\n  server: { allowedHosts: __devdock_allowedHosts },'),
            ]
            for pattern, replacement in patterns:
                if re.search(pattern, content):
                    return re.sub(pattern, replacement, content, count=1)
            return content
        
        # 在 server 块的开头添加 allowedHosts
        server_start = server_match.end()
        # 在 { 后面插入 allowedHosts
        return content[:server_start] + '\n    allowedHosts: __devdock_allowedHosts,' + content[server_start:]

    def modify_package_json_port(self, project_path: str, port: int) -> bool:
        """修改 package.json 中的 dev 脚本端口"""
        package_json_path = Path(project_path) / "package.json"
        
        if not package_json_path.exists():
            return False
        
        try:
            with open(package_json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            scripts = data.get('scripts', {})
            dev_script = scripts.get('dev', '')
            
            # 检查是否是 Vite 项目
            if 'vite' in dev_script:
                # 移除现有的 --port 参数
                dev_script = re.sub(r'\s*--port\s+\d+', '', dev_script)
                # 添加新的端口参数
                scripts['dev'] = f"{dev_script} --port {port}"
            
            # 检查是否是 Next.js 项目
            elif 'next dev' in dev_script:
                dev_script = re.sub(r'\s*-p\s+\d+', '', dev_script)
                dev_script = re.sub(r'\s*--port\s+\d+', '', dev_script)
                scripts['dev'] = f"{dev_script} -p {port}"
            
            # 检查是否是 Create React App
            elif 'react-scripts start' in dev_script:
                # CRA 使用环境变量设置端口
                scripts['dev'] = f"PORT={port} {dev_script}"
            
            data['scripts'] = scripts
            
            with open(package_json_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"已修改 {package_json_path} 的开发服务器端口")
            return True
            
        except Exception as e:
            logger.error(f"修改 package.json 失败: {e}")
            return False
    
    def detect_frontend_framework(self, project_path: str) -> Optional[str]:
        """检测前端框架类型"""
        project = Path(project_path)
        
        # 检查 package.json
        package_json = project / "package.json"
        if package_json.exists():
            try:
                with open(package_json, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                deps = {**data.get('dependencies', {}), **data.get('devDependencies', {})}
                
                if 'vite' in deps:
                    return 'vite'
                if 'next' in deps:
                    return 'nextjs'
                if 'react-scripts' in deps:
                    return 'cra'
                if 'vue' in deps:
                    if 'vite' in deps:
                        return 'vite'
                    return 'vue-cli'
                if '@angular/cli' in deps:
                    return 'angular'
                    
            except Exception:
                pass
        
        # 检查配置文件
        if (project / "vite.config.ts").exists() or (project / "vite.config.js").exists():
            return 'vite'
        if (project / "next.config.js").exists() or (project / "next.config.mjs").exists():
            return 'nextjs'
        if (project / "vue.config.js").exists():
            return 'vue-cli'
        if (project / "angular.json").exists():
            return 'angular'
        
        return None


# 全局配置修改器实例
config_modifier = ConfigModifier()
