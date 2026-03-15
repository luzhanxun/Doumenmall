# OpenClaw 技能部署指南
## 生成斗买它结算单技能

---

## 📦 部署包内容

部署包位于项目目录的 `deploy/doumen-settlement-skill/` 文件夹中：

```
deploy/doumen-settlement-skill/
├── generate_settlements_skill.py    # Python 脚本
├── 生成斗买它结算单.skill          # OpenClaw 技能配置
├── mapping.json                     # 商户/仓库映射配置
├── template.xlsx                    # Excel 模板
├── requirements.txt                 # Python 依赖
├── README.md                        # 英文说明文档
├── README_CN.md                     # 中文说明文档
└── deploy.sh                        # 自动部署脚本
```

---

## 🚀 快速部署（3 步完成）

### 方法一：使用部署脚本（推荐）

```bash
# 1. 将部署包上传到服务器
# 可以使用 scp、ftp 或其他方式
scp -r deploy/doumen-settlement-skill/ user@your-server:/tmp/

# 2. SSH 登录服务器
ssh user@your-server

# 3. 进入技能目录并运行部署脚本
cd /tmp/doumen-settlement-skill
chmod +x deploy.sh
./deploy.sh

# 4. 重启 OpenClaw 服务
sudo systemctl restart openclaw
```

### 方法二：手动部署

```bash
# 1. 安装 Python 依赖
pip3 install pandas openpyxl

# 2. 创建技能目录
sudo mkdir -p /opt/openclaw/skills/doumen-settlement

# 3. 复制技能文件
sudo cp -r /tmp/doumen-settlement-skill/* /opt/openclaw/skills/doumen-settlement/

# 4. 复制技能配置到用户目录
# 注意：根据你的 OpenClaw 配置，路径可能是 ~/.openclaw/workspace/skills/
cp /tmp/doumen-settlement-skill/生成斗买它结算单.skill ~/.openclaw/workspace/skills/

# 5. 设置权限
sudo chmod +x /opt/openclaw/skills/doumen-settlement/generate_settlements_skill.py
sudo chmod 644 /opt/openclaw/skills/doumen-settlement/*.json
sudo chmod 644 /opt/openclaw/skills/doumen-settlement/*.xlsx

# 6. 重启 OpenClaw
sudo systemctl restart openclaw
```

---

## 📋 详细部署步骤

### 步骤 1：准备工作

确保服务器已安装：
- Python 3.8 或更高版本
- pip3
- OpenClaw 服务

检查 Python 版本：
```bash
python3 --version
```

### 步骤 2：上传部署包

**Windows 用户（使用 PowerShell）：**
```powershell
# 压缩部署包
Compress-Archive -Path "d:\Code\AI\DoumenMall\deploy\doumen-settlement-skill" -DestinationPath "doumen-settlement-skill.zip"

# 使用 scp 上传（需要 OpenSSH）
scp d:\Code\AI\DoumenMall\deploy\doumen-settlement-skill.zip user@your-server:~/
```

**Linux/Mac 用户：**
```bash
# 如果已有 tar.gz 包
scp doumen-settlement-skill.tar.gz user@your-server:~/

# 或者使用 rsync
rsync -avz deploy/doumen-settlement-skill/ user@your-server:~/doumen-settlement-skill/
```

### 步骤 3：服务器端部署

登录服务器后：

```bash
# 解压文件（如果是 zip 格式）
unzip doumen-settlement-skill.zip
# 或
tar -xzvf doumen-settlement-skill.tar.gz

# 进入技能目录
cd doumen-settlement-skill

# 运行部署脚本
chmod +x deploy.sh
./deploy.sh
```

### 步骤 4：验证部署

```bash
# 1. 检查技能文件是否存在
ls -la ~/.openclaw/skills/生成斗买它结算单.skill

# 2. 验证 JSON 格式
python3 -m json.tool ~/.openclaw/skills/生成斗买它结算单.skill

# 3. 测试 Python 脚本
cd /opt/openclaw/skills/doumen-settlement
python3 generate_settlements_skill.py --help
```

### 步骤 5：重启服务

```bash
# 重启 OpenClaw 服务
sudo systemctl restart openclaw

# 检查服务状态
sudo systemctl status openclaw
```

---

## 🔧 配置说明

### mapping.json 配置

编辑 `/opt/openclaw/skills/doumen-settlement/mapping.json`：

```json
[
  {
    "merchant_name": "海鲈生鲜专营店",
    "ware_houses": ["海鲈生鲜专营店"],
    "platform_fee_rate": 0.03,
    "admin_fee_rate": 0.02
  },
  {
    "merchant_name": "斗买它官方自营店",
    "ware_houses": ["斗买它自营店", "斗买它蕉芋粉仓库", "斗买它自营店荔枝仓库"],
    "platform_fee_rate": 0.02,
    "admin_fee_rate": 0.01
  }
]
```

**字段说明：**
- `merchant_name`: 商户名称（也是输出文件名的一部分）
- `ware_houses`: 仓库列表，属于该商户的所有仓库
- `platform_fee_rate`: 平台费率（小数，如 0.03 表示 3%）
- `admin_fee_rate`: 管理费费率（小数）

### template.xlsx 模板

模板文件包含两个工作表：
- **订单**：用于放置订单详情
- **汇总**：用于放置汇总数据

如需修改格式，可以编辑此模板文件，然后重启 OpenClaw。

---

## 📖 使用说明

### 触发短语

用户可以使用以下短语触发技能：

| 触发短语 | 说明 |
|---------|------|
| 生成斗买它结算单 | 标准触发语 |
| 生成斗买它结算 | 简写形式 |
| 生成结算单 | 通用触发语 |
| 这些是斗买它的订单文件... | 带上下文的请求 |
| 帮我生成结算单 | 请求式触发 |

### 用户交互示例

```
用户：这些是斗买它的订单文件，将帮我生成 2026 年 1 月到 2026 年 2 月的结算单。
[用户上传：order_202501.xlsx, order_202502.xlsx]

技能：正在处理 2 个订单文件，日期范围：2026 年 1 月到 2026 年 2 月...
已生成：海鲈生鲜专营店_2026 年 1 月 -2 月.xlsx
已生成：斗买它官方自营店_2026 年 1 月 -2 月.xlsx
已生成：停云小镇官方自营店_2026 年 1 月 -2 月.xlsx

[下载链接]
```

---

## ⚠️ 故障排除

### 问题 1：Python 模块未找到

**错误信息：** `ModuleNotFoundError: No module named 'pandas'`

**解决方案：**
```bash
pip3 install pandas openpyxl
# 或者
pip3 install -r /opt/openclaw/skills/doumen-settlement/requirements.txt
```

### 问题 2：权限错误

**错误信息：** `Permission denied`

**解决方案：**
```bash
sudo chown -R $USER:$USER /opt/openclaw/skills/doumen-settlement
sudo chmod 755 /opt/openclaw/skills/doumen-settlement/generate_settlements_skill.py
sudo chmod 644 /opt/openclaw/skills/doumen-settlement/*.json
sudo chmod 644 /opt/openclaw/skills/doumen-settlement/*.xlsx
```

### 问题 3：中文乱码

**症状：** 输出或文件名中的中文显示为乱码

**解决方案：**
```bash
# 检查当前 locale
locale

# 如果没有 UTF-8，安装并设置
sudo locale-gen zh_CN.UTF-8
sudo update-locale LANG=zh_CN.UTF-8

# 重新加载配置
source /etc/default/locale

# 或者在脚本中设置环境变量
export LANG=zh_CN.UTF-8
export LC_ALL=zh_CN.UTF-8
```

### 问题 4：技能不触发

**症状：** 输入触发短语后没有响应

**排查步骤：**

1. 检查技能文件是否存在：
   ```bash
   ls -la ~/.openclaw/skills/
   ```

2. 验证 JSON 格式：
   ```bash
   python3 -m json.tool ~/.openclaw/skills/生成斗买它结算单.skill
   ```

3. 查看 OpenClaw 日志：
   ```bash
   journalctl -u openclaw -f
   # 或
   sudo tail -f /var/log/openclaw.log
   ```

4. 重启 OpenClaw 服务：
   ```bash
   sudo systemctl restart openclaw
   ```

### 问题 5：部署脚本报错

**错误信息：** `./deploy.sh: Permission denied`

**解决方案：**
```bash
chmod +x deploy.sh
./deploy.sh
```

---

## 🧪 测试

### 直接测试 Python 脚本

```bash
cd /opt/openclaw/skills/doumen-settlement

# 创建测试输出目录
mkdir -p /tmp/test_output

# 运行测试（需要有订单文件）
python3 generate_settlements_skill.py \
  --orders /path/to/order_file.xlsx \
  --date_range "2026 年 1 月到 2026 年 2 月" \
  --output_dir /tmp/test_output

# 查看生成的文件
ls -la /tmp/test_output/
```

### 在 OpenClaw 中测试

1. 启动 OpenClaw
2. 输入触发短语：`生成斗买它结算单`
3. 上传测试订单文件
4. 检查是否生成结算单

---

## 📁 文件位置总结

| 文件 | 位置 | 用途 |
|-----|------|-----|
| 技能配置 | `~/.openclaw/skills/生成斗买它结算单.skill` | OpenClaw 读取的技能定义 |
| 脚本文件 | `/opt/openclaw/skills/doumen-settlement/generate_settlements_skill.py` | Python 执行脚本 |
| 映射配置 | `/opt/openclaw/skills/doumen-settlement/mapping.json` | 商户/仓库映射 |
| 模板文件 | `/opt/openclaw/skills/doumen-settlement/template.xlsx` | Excel 模板 |

---

## 📞 技术支持

如遇问题，请检查：

1. **OpenClaw 文档**：https://github.com/anthropics/claude-code
2. **Python 脚本输出**：运行 `python3 generate_settlements_skill.py --help`
3. **OpenClaw 服务日志**：`journalctl -u openclaw -f`
4. **技能部署日志**：运行 `./deploy.sh` 时的输出

---

## 📝 更新技能

如需更新技能配置或脚本：

```bash
# 1. 停止 OpenClaw 服务
sudo systemctl stop openclaw

# 2. 更新文件
sudo cp -r /tmp/new-skill-files/* /opt/openclaw/skills/doumen-settlement/

# 3. 重启服务
sudo systemctl start openclaw
```

---

**最后更新：** 2026-03-14
**版本：** 1.0.0
