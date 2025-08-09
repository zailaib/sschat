以下是基于已下载的 **`docker.io/matrixconduit/matrix-conduit:latest`** 镜像的本地部署指南，涵盖快速启动、基础配置和客户端连接验证：

---

### **1. 快速启动（最小化配置）**
#### **(1) 创建数据目录**
```bash
mkdir -p ~/conduit/data
```

#### **(2) 运行容器**
```bash
podman run -d \
  --name conduit \
  -p 6167:6167 \
  -v ~/conduit/data:/data \
  -e CONDUIT_SERVER_NAME="localhost" \
  -e CONDUIT_CONFIG="/home/linjie/conduit/conduit.toml" \
  -e CONDUIT_DATABASE="sqlite:///data/conduit_db.sqlite" \
  -e CONDUIT_ALLOW_REGISTRATION=false \
  docker.io/matrixconduit/matrix-conduit:latest
```

#### **(3) 验证运行状态**
```bash
podman logs -f conduit  # 查看实时日志
```
正常输出应包含：
```
INFO  [conduit] Server started on http://0.0.0.0:6167
```

---

### **2. 基础配置（自定义域名与加密）**
#### **(1) 创建配置文件**
```bash
cat > ~/conduit/conduit.toml <<EOF
[global]
server_name = "your.domain.com"  # 替换为你的域名
port = 6167

[database]
type = "sqlite"
path = "/data/conduit_db.sqlite"

[encryption]
enabled = true  # 强制端到端加密
EOF
```

#### **(2) 重新启动容器**
```bash
podman stop conduit
podman rm conduit
podman run -d \
  --name conduit \
  -p 6167:6167 \
  -v ~/conduit/data:/data \
  -v ~/conduit/conduit.toml:/conduit.toml \
  docker.io/matrixconduit/matrix-conduit:latest
```

---

### **3. 反向代理（Nginx容器）**
#### **(1) 运行Nginx容器**
```bash
podman run -d \
  --name nginx \
  -p 8080:8080 -p 8443:8443 \
  -v ~/wks/sschat/conduit/nginx.conf:/etc/nginx/nginx.conf \
  -v ~/wks/sschat/conduit/certs:/etc/nginx/certs \
  docker.io/nginx:latest
```

#### **(2) 创建Nginx配置**
```bash
mkdir -p ~/conduit/certs
cat > ~/conduit/nginx.conf <<EOF
events {}
http {
    server {
        listen 8443 ssl;
        server_name your.domain.com;

        ssl_certificate /etc/nginx/certs/cert.pem;
        ssl_certificate_key /etc/nginx/certs/key.pem;

        location /_matrix {
            proxy_pass http://conduit:6167;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
    }
}
EOF
```

#### **(3) 放置SSL证书**
将证书文件放入：
- cert.pem → ~/conduit/certs/cert.pem
- key.pem → ~/conduit/certs/key.pem

---

### **4. 客户端连接测试**
#### **(1) Web客户端访问**
直接访问: `https://your.domain.com:8443`

#### **(2) 桌面客户端配置**
1. 下载 [Element](https://element.io/)  
2. 设置 → 高级 → 自定义 Homeserver URL 输入 `https://your.domain.com:8443`

#### **(2) 命令行验证**
```bash
curl -X GET "http://localhost:6167/_matrix/client/versions"
```
正常响应：
```json
{"versions":["v1.1","v1.2"]}
```

---

### **2. P2P模式部署 (已启用)**
#### **(1) 通过compose.yml启用**
#### **(2) 端口验证方法**
```bash
# 验证P2P端口6168是否开放
nc -zv localhost 6168 || telnet localhost 6168

# 查看P2P服务日志
podman logs sschat_homeserver_1 | grep -i p2p
```
在`homeserver`服务的`environment`部分添加：
```yaml
CONDUIT_P2P_ENABLED: 'true'  # P2P模式已启用
CONDUIT_P2P_PORT: '6168'     # P2P通信端口
```

#### **(2) 通过conduit.toml启用**
在 `conduit.toml` 中添加：
```toml
[p2p]
enabled = true
port = 6168  # P2P 通信端口
```

### **5. 高级配置（可选）**
#### **(1) 数据库迁移至 PostgreSQL**
```toml
[database]
type = "postgres"
url = "postgres://user:password@localhost/conduit"
```

---

### **6. 故障排查与冲突解决**
| **问题/冲突**           | **解决方案**                              |
|-------------------------|------------------------------------------|
| 端口冲突 (6167,6168,80,443) | 检查端口占用：`ss -tulnp`，修改compose.yml中的端口映射 |
| proxy网络不存在         | 创建网络：`podman network create proxy`  |
| 挂载卷权限问题          | 确保当前用户对挂载目录(~/conduit)有读写权限 |
| SSL证书路径错误         | 确保证书文件(cert.pem/key.pem)位于~/conduit/certs/ |
| 客户端无法连接          | 检查 `server_name` 是否与客户端输入一致  |
| 联邦通信失败            | 确认 DNS 已配置 `_matrix._tcp` SRV 记录 |
| 高内存占用              | 限制容器内存：`podman update --memory 1G conduit` |

---

### **7. 数据备份**
```bash
sqlite3 ~/conduit/data/conduit_db.sqlite ".backup ~/conduit_backup.sqlite"
```

---

### **8. Podman Compose 使用说明**
#### **(1) 安装podman-compose**
```bash
pip install podman-compose
```

#### **(2) 创建proxy网络**
```bash
podman network create proxy
```

#### **(3) 启动服务**
```bash
podman-compose -f compose.yml up -d
```

#### **(4) 验证网络创建**
```bash
podman network ls
```
应能看到名为proxy的网络

#### **(3) 常用命令**
```bash
# 查看服务状态
podman-compose ps

# 停止服务
podman-compose down

# 查看日志
podman-compose logs -f
```

```
linjie@fedora ~/w/sschat (master)> 
podman-compose -f compose.yml down && podman-compose -f compose.yml up -d
```

通过以上步骤，你的 **Conduit Matrix 服务器** 已可在本地运行。如需扩展功能（如用户注册审核、性能监控），可进一步调整配置！
