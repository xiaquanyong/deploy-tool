# 🚀 Auto-Deploy Preview Tool

一个零代码部署工具，让没有开发经验的用户可以轻松上传或链接项目，系统自动识别项目类型、打包并部署，实时预览效果。

## ✨ 功能特性

- **零配置部署**: 自动检测项目类型（React、Vue、Flask、FastAPI 等）
- **双重上传方式**: 支持 ZIP 文件上传或 GitHub 仓库链接
- **一键预览**: 部署后立即获得可访问的预览链接
- **完整容器隔离**: 每个项目独立 Docker 容器，互不影响
- **简洁 Web UI**: 非技术用户友好的界面设计

## 🏗️ 架构

```
用户浏览器
    ↓
Web UI (HTML/JS)
    ↓
FastAPI 后端
    ├→ 项目类型检测 (detector.py)
    ├→ Dockerfile 生成 (builder.py)
    ├→ Docker 构建和运行 (deploy.py)
    └→ Nginx 代理配置 (proxy.py)
    ↓
Docker 容器 (每个项目一个)
    ↓
Nginx 反向代理
    ↓
预览链接 (http://localhost/preview/{project_id}/)
```

## 📋 支持的项目类型

### 前端项目
- **React** - 自动检测 `react-scripts`
- **Vue** - 自动检测 `vue` 依赖
- **Next.js** - 自动检测 `next` 依赖
- **Nuxt** - 自动检测 Nuxt 配置
- **纯静态 HTML** - 包含 `index.html` 的项目

### 后端项目
- **Node.js** - Express、Fastify 等
- **FastAPI** - Python 异步 Web 框架
- **Flask** - Python 轻量级框架
- **Django** - Python 全功能框架

## 🚀 快速开始

### 前置要求

- Docker & Docker Compose
- Python 3.9+（如果直接运行，不使用 Docker）

### 方式一：使用 Docker Compose（推荐）

```bash
# 进入项目目录
cd deploy-tool

# 启动服务
docker-compose up -d

# 打开浏览器访问
http://localhost
```

服务将在以下地址运行：
- **Web UI**: http://localhost:80
- **API**: http://localhost:8000
- **项目预览**: http://localhost/preview/{project_id}/

### 方式二：本地直接运行

```bash
# 安装依赖
pip install -r requirements.txt

# 运行应用
python main.py

# 访问 UI
http://localhost:8000
```

## 📖 使用指南

### 上传 ZIP 项目

1. 打开 Web UI
2. 点击 "📦 Upload ZIP File" 区域
3. 选择或拖拽你的 ZIP 文件
4. 系统自动：
   - 解压文件
   - 检测项目类型
   - 生成 Dockerfile
   - 构建 Docker 镜像
   - 启动容器
   - 生成预览链接

### 从 GitHub 克隆

1. 打开 Web UI
2. 粘贴 GitHub 仓库 URL（如 `https://github.com/user/repo`）
3. 点击 "Clone"
4. 系统自动执行克隆和部署

### 管理项目

- **Preview（预览）**: 在浏览器中打开项目
- **Stop（停止）**: 停止容器（不删除）
- **Delete（删除）**: 完全删除项目和容器
- **Redeploy（重新部署）**: 重新构建和启动

## 🛠️ 项目结构

```
deploy-tool/
├── main.py                      # FastAPI 主应用
├── requirements.txt             # Python 依赖
├── Dockerfile                   # 工具自身的 Docker 镜像
├── docker-compose.yml           # Docker Compose 配置
│
├── api/                         # API 模块
│   ├── upload.py               # ZIP 文件上传处理
│   ├── github.py               # GitHub 仓库克隆
│   └── deploy.py               # 部署管理
│
├── core/                        # 核心模块
│   ├── detector.py             # 项目类型检测
│   ├── builder.py              # Dockerfile 生成
│   └── proxy.py                # Nginx 配置管理
│
├── static/
│   └── index.html              # Web UI 前端
│
├── nginx/
│   └── default.conf            # Nginx 反向代理配置
│
└── projects/                    # 上传的项目存储目录
    └── {project_id}/           # 每个项目的目录
        ├── Dockerfile          # 自动生成
        ├── deploy.json         # 部署信息
        └── ...                 # 项目文件
```

## 📝 API 文档

### 上传文件
```bash
POST /api/upload
Content-Type: multipart/form-data

参数: file (ZIP 文件)

返回:
{
  "project_id": "abc12345",
  "path": "/app/projects/abc12345",
  "status": "success",
  "message": "..."
}
```

### 克隆 GitHub
```bash
POST /api/github
Content-Type: application/json

{
  "url": "https://github.com/user/repo"
}

返回:
{
  "project_id": "abc12345",
  "path": "/app/projects/abc12345",
  "status": "success",
  "message": "..."
}
```

### 部署项目
```bash
POST /api/deploy
Content-Type: application/json

{
  "project_id": "abc12345"
}

返回:
{
  "project_id": "abc12345",
  "status": "success",
  "preview_url": "/preview/abc12345/",
  "port": 8123,
  "project_type": "react"
}
```

### 查看状态
```bash
GET /api/status/{project_id}

返回:
{
  "project_id": "abc12345",
  "status": "running",
  "container_status": "running",
  "port": 8123,
  "preview_url": "/preview/abc12345/",
  "project_type": "react"
}
```

### 停止项目
```bash
POST /api/stop/{project_id}
```

### 删除项目
```bash
DELETE /api/project/{project_id}
```

### 列表项目
```bash
GET /api/projects

返回:
{
  "projects": [...]
}
```

## 🔧 配置

### 环境变量

```bash
# 项目存储目录
PROJECTS_DIR=./projects

# Nginx 配置目录
NGINX_CONFIG_DIR=/etc/nginx/conf.d

# 服务器地址和端口
HOST=0.0.0.0
PORT=8000
```

### Docker Compose 自定义

编辑 `docker-compose.yml`：

```yaml
services:
  app:
    ports:
      - "8000:8000"  # 修改 API 端口
    environment:
      - PROJECTS_DIR=/app/projects
  
  nginx:
    ports:
      - "80:80"      # 修改 HTTP 端口
      - "443:443"    # 添加 HTTPS 端口
```

## 🐛 故障排除

### 容器无法构建

- 检查 Dockerfile 是否正确生成
- 查看 Docker 构建日志：`docker logs deploy-tool_app_1`
- 确保项目根目录包含必要文件（package.json、requirements.txt 等）

### 预览无法访问

- 检查容器是否正在运行：`docker ps`
- 检查端口是否被占用
- 查看 Nginx 日志：`docker logs deploy-tool_nginx_1`
- 检查项目是否正确监听在预期端口

### 项目部署失败

- 确保 ZIP 文件结构正确
- 如果是前端项目，确保有 `package.json` 和构建脚本
- 如果是后端项目，确保有 `requirements.txt` 或 `package.json`
- 查看 Docker 容器日志

## 🔐 安全说明

- 当前版本面向内部小团队，未实现身份认证
- 如需公开使用，建议添加：
  - 用户认证和授权
  - API 速率限制
  - 上传文件大小限制
  - 项目隔离和配额管理

## 📦 部署到生产环境

### 使用 Nginx 反向代理

```nginx
server {
    listen 443 ssl http2;
    server_name deploy.example.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 使用系统服务

创建 `/etc/systemd/system/deploy-tool.service`:

```ini
[Unit]
Description=Auto-Deploy Preview Tool
After=docker.service
Requires=docker.service

[Service]
Type=simple
WorkingDirectory=/opt/deploy-tool
ExecStart=/usr/bin/docker-compose up
Restart=unless-stopped

[Install]
WantedBy=multi-user.target
```

然后：

```bash
sudo systemctl daemon-reload
sudo systemctl enable deploy-tool
sudo systemctl start deploy-tool
```

## 📄 许可

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📞 支持

如有问题，请联系团队或查看项目文档。
