# DevDock 🚀

轻量级多服务管理平台 —— 一个端口，管理所有开发服务。

## 简介

DevDock 是一个专为开发环境设计的服务管理平台，帮助你在单台服务器上集中管理和访问多个前后端开发服务。通过统一的入口和智能的端口管理，让多服务开发变得简单高效。

## 特性

- 🎯 **统一入口**：一个端口访问所有服务，路径区分不同服务
- 🔌 **自动端口管理**：自动分配端口，告别端口冲突
- 🚀 **服务生命周期管理**：启动、停止、重启，一键操作
- 📝 **零侵入接入**：新服务无需任何改造即可接入
- 🎨 **可视化门户**：美观的 Web 界面，服务状态一目了然
- ⚙️ **配置简单**：YAML 配置，清晰易读

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- Nginx（可选，用于统一入口代理）

### 安装

```bash
# 克隆项目
git clone <repository-url>
cd DevDock

# 安装后端依赖
cd backend
pip install -r requirements.txt

# 安装前端依赖
cd ../frontend
npm install
```

### 启动

```bash
# 启动 DevDock（开发模式）
./scripts/start.sh

# 访问管理界面（开发模式直连前端）
open http://localhost:3000

# 或通过 Nginx 统一入口访问
open http://localhost:18080
```

## 项目结构

```
DevDock/
├── backend/                 # 管理后端 (FastAPI)
│   ├── app/
│   │   ├── api/            # API 路由
│   │   ├── core/           # 核心逻辑
│   │   ├── models/         # 数据模型
│   │   └── services/       # 业务服务
│   ├── requirements.txt
│   └── main.py
├── frontend/               # 管理前端 (React)
│   ├── src/
│   └── package.json
├── config/                 # 配置文件
│   ├── services.yaml       # 服务配置
│   └── devdock.yaml        # 平台配置
├── nginx/                  # Nginx 配置
│   └── devdock.conf
├── scripts/                # 脚本工具
│   ├── start.sh
│   └── stop.sh
├── docs/                   # 文档
│   └── REQUIREMENTS.md
└── README.md
```

## 配置示例

### 添加新服务

编辑 `config/services.yaml`：

```yaml
services:
  - name: my-app
    description: 我的应用
    path: /path/to/my-app
    frontend:
      command: npm run dev
    backend:
      command: python -m uvicorn main:app
      path: ./backend  # 相对于服务根目录
```

或通过 Web 界面添加服务，DevDock 会自动：
1. 分配不冲突的端口
2. 修改服务配置文件
3. 生成代理规则
4. 启动服务

## 端口分配

| 服务 | 端口 | 说明 |
|------|------|------|
| Nginx 统一入口 | 18080 (可配置) | 生产环境统一访问点 |
| DevDock 前端 | 3000 | 管理界面（开发模式） |
| DevDock API | 8081 | 后端 API 服务 |
| 子服务前端 | 3001-3100 | 自动分配 |
| 子服务后端 | 5001-5100 | 自动分配 |

> 💡 Nginx 端口可在 `config/devdock.yaml` 中修改 `server.port` 配置项

## 访问方式

**开发模式（直连）：**
```
管理界面：    http://server:3000/
API 文档：    http://server:8081/docs
```

**生产模式（通过 Nginx）：**
```
统一入口：    http://server:18080/
服务 A：      http://server:18080/svc-a/
服务 A API：  http://server:18080/svc-a/api/
服务 B：      http://server:18080/svc-b/
```

## Nginx 配置说明

DevDock 使用项目内的 Nginx 配置，**无需 root 权限**，以当前用户身份运行。

### 配置文件

```
nginx/
├── nginx.conf          # Nginx 主配置文件
└── devdock.conf        # 服务代理配置（自动生成）
```

### 自动管理

- 添加/删除服务时，DevDock 会自动更新 `devdock.conf` 并尝试 reload Nginx
- 如果 reload 失败，Web 界面会显示错误提示
- 可通过 API 手动控制 Nginx：
  - `GET /api/nginx/status` - 查看状态
  - `POST /api/nginx/start` - 启动
  - `POST /api/nginx/stop` - 停止
  - `POST /api/nginx/reload` - 重载配置

### 手动启动 Nginx

```bash
cd nginx
nginx -c ./nginx.conf -p .
```

## 文档

- [需求文档](docs/REQUIREMENTS.md)
- [架构设计](docs/ARCHITECTURE.md)
- [API 文档](docs/API.md)
- [部署指南](docs/DEPLOYMENT.md)

## License

MIT

