# ⚡ 快速开始指南

## 5 分钟部署你的第一个项目

### 步骤 1: 启动工具

```bash
cd deploy-tool
docker-compose up -d
```

等待 1-2 分钟，让容器启动完成。

### 步骤 2: 打开 Web UI

在浏览器中打开：
```
http://localhost
```

你应该看到一个漂亮的紫色界面。

### 步骤 3: 上传你的项目

选择以下方式之一：

#### 方式 A: 上传 ZIP 文件

1. 将你的项目打包成 ZIP 文件
2. 拖拽到 "📦 Upload ZIP File" 区域
3. 或点击区域选择文件
4. 等待部署完成（通常 1-5 分钟）

#### 方式 B: 从 GitHub 克隆

1. 复制 GitHub 仓库 URL
2. 粘贴到 "🔗 Clone from GitHub" 的输入框
3. 点击 "Clone"
4. 等待部署完成

### 步骤 4: 预览你的项目

1. 部署完成后，项目状态会变为 "RUNNING"
2. 点击 "👁️ Preview" 按钮
3. 新标签页会打开你部署的项目

### 步骤 5: 管理项目

- **预览**: 点击 "👁️ Preview" 在浏览器查看
- **停止**: 点击 "⏹️ Stop" 暂停项目（保留文件和数据）
- **重新部署**: 点击 "🚀 Deploy" 重新构建和启动
- **删除**: 点击 "🗑️ Delete" 完全删除项目

## 📝 示例项目

### 示例 1: React 应用

```bash
# 创建一个简单的 React 项目
npx create-react-app my-app
cd my-app

# 打包成 ZIP
zip -r my-app.zip .

# 上传到工具
# (在 Web UI 中上传 my-app.zip)
```

### 示例 2: Flask 应用

```python
# app.py
from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return 'Hello, World!'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

然后：
```bash
# 创建 requirements.txt
echo "flask==2.0.0" > requirements.txt

# 打包
zip -r my-flask.zip app.py requirements.txt

# 上传到工具
```

### 示例 3: GitHub 项目

```bash
# 直接在工具中粘贴
https://github.com/facebookincubator/create-react-app

# 工具会自动克隆、检测、部署
```

## 🆘 常见问题

### Q: 部署需要多长时间？

A: 通常 1-5 分钟，取决于：
- 项目大小
- 依赖数量
- 网络速度
- Docker 镜像下载

第一次可能会慢一些（需要下载基础镜像）。

### Q: 项目显示 "STOPPED" 状态

A: 表示项目未部署或已停止。点击 "🚀 Deploy" 重新部署。

### Q: 预览链接无法访问

A: 
1. 检查项目状态是否为 "RUNNING"
2. 等待 30 秒（容器启动可能需要时间）
3. 尝试刷新浏览器页面
4. 查看服务器日志

### Q: 如何删除所有项目？

A: 点击每个项目的 "🗑️ Delete" 按钮，或：

```bash
docker-compose down -v
```

这会删除所有容器、镜像和数据。

## 🔍 检查服务状态

### 查看运行的容器

```bash
docker-compose ps
```

应该看到 `app` 和 `nginx` 两个容器。

### 查看日志

```bash
# 查看应用日志
docker-compose logs app

# 查看 Nginx 日志
docker-compose logs nginx

# 实时查看
docker-compose logs -f app
```

### 查看项目文件

```bash
# 列出所有项目
ls deploy-tool/projects/

# 查看特定项目
ls deploy-tool/projects/{project_id}/
```

## ⚙️ 高级配置

### 修改端口

编辑 `docker-compose.yml`：

```yaml
services:
  app:
    ports:
      - "8080:8000"  # 将 8080 映射到容器的 8000
  
  nginx:
    ports:
      - "8080:80"    # 将 8080 映射到 Nginx 的 80
```

然后重启：
```bash
docker-compose restart
```

### 修改项目目录

编辑 `docker-compose.yml` 的 volumes：

```yaml
volumes:
  - /your/custom/path:/app/projects
```

### 增加上传大小限制

编辑 Nginx 配置文件 `nginx/default.conf`：

```nginx
client_max_body_size 100M;
```

## 🚀 下一步

- 阅读 [README.md](README.md) 了解完整功能
- 查看 [API 文档](README.md#-api-文档) 集成到你的应用
- 配置 HTTPS 用于生产环境
- 添加用户认证和授权

## 💡 提示

1. **自动检测**: 工具会自动识别你的项目类型，无需手动配置
2. **实时刷新**: Web 页面每 5 秒自动刷新项目列表
3. **Docker 网络**: 所有容器都在 `deploy-network` 网络中运行
4. **端口分配**: 每个项目自动分配唯一的端口（8100-8999）

祝你使用愉快！🎉
