# 斗买它结算单技能部署指南

## 快速部署（推荐）

在 Linux 服务器上执行以下命令：

```bash
# 1. 上传技能包到服务器
scp -r doumen-settlement-skill/ user@your-server:/tmp/

# 2. SSH 登录服务器
ssh user@your-server

# 3. 进入技能目录
cd /tmp/doumen-settlement-skill

# 4. 运行部署脚本
chmod +x deploy.sh
./deploy.sh

# 5. 重启 OpenClaw 服务
sudo systemctl restart openclaw
```

## 手动部署

### 步骤 1：安装 Python 依赖

```bash
pip3 install pandas openpyxl
```

### 步骤 2：复制技能文件

```bash
# 创建技能目录
sudo mkdir -p /opt/openclaw/skills/doumen-settlement

# 复制所有文件
sudo cp -r * /opt/openclaw/skills/doumen-settlement/

# 复制技能配置到 OpenClaw 技能目录
# 部署脚本会自动检测正确的路径 (~/.openclaw/workspace/skills 或 ~/.openclaw/skills)
cp 生成斗买它结算单.skill ~/.openclaw/workspace/skills/
```

### 步骤 3：设置权限

```bash
# 脚本可执行权限
chmod +x /opt/openclaw/skills/doumen-settlement/generate_settlements_skill.py

# 文件读取权限
chmod 644 /opt/openclaw/skills/doumen-settlement/*.json
chmod 644 /opt/openclaw/skills/doumen-settlement/*.xlsx
chmod 644 /opt/openclaw/skills/doumen-settlement/*.skill
```

### 步骤 4：重启 OpenClaw

```bash
sudo systemctl restart openclaw
```

## 验证部署

### 测试 Python 脚本

```bash
cd /opt/openclaw/skills/doumen-settlement

# 运行测试（需要有订单文件）
python3 generate_settlements_skill.py \
  --orders test_order.xlsx \
  --date_range "2026 年 1 月到 2026 年 2 月" \
  --output_dir /tmp/test_output
```

### 检查技能配置

```bash
# 验证 JSON 格式
python3 -m json.tool ~/.openclaw/workspace/skills/生成斗买它结算单.skill

# 查看技能文件
cat ~/.openclaw/workspace/skills/生成斗买它结算单.skill
```

### 测试技能触发

在 OpenClaw 中输入：
```
生成斗买它结算单
```

## 文件结构

部署后的文件结构：

```
/opt/openclaw/skills/doumen-settlement/
├── generate_settlements_skill.py    # Python 脚本
├── 生成斗买它结算单.skill          # OpenClaw 技能配置
├── mapping.json                     # 商户/仓库映射
├── template.xlsx                    # Excel 模板
├── requirements.txt                 # Python 依赖
├── README.md                        # 英文说明
├── README_CN.md                     # 中文说明（本文件）
└── deploy.sh                        # 部署脚本

~/.openclaw/workspace/skills/
└── 生成斗买它结算单.skill          # 技能配置
```

## 常见问题

### 问题 1：Python 模块未找到

```bash
# 重新安装依赖
pip3 install -r /opt/openclaw/skills/doumen-settlement/requirements.txt --user
```

### 问题 2：权限错误

```bash
# 修复权限
sudo chown -R $USER:$USER /opt/openclaw/skills/doumen-settlement
sudo chmod -R 755 /opt/openclaw/skills/doumen-settlement
```

### 问题 3：中文乱码

确保系统 locale 支持 UTF-8：

```bash
# 检查当前 locale
locale

# 如果没有 UTF-8，安装并设置
sudo locale-gen zh_CN.UTF-8
sudo update-locale LANG=zh_CN.UTF-8
export LANG=zh_CN.UTF-8
export LC_ALL=zh_CN.UTF-8
```

### 问题 4：技能不触发

1. 检查 OpenClaw 日志：
   ```bash
   journalctl -u openclaw -f
   ```

2. 验证技能文件是否存在：
   ```bash
   ls -la ~/.openclaw/skills/
   ```

3. 重启 OpenClaw 服务：
   ```bash
   sudo systemctl restart openclaw
   ```

## 使用说明

### 触发短语

用户可以使用以下短语触发技能：

- "生成斗买它结算单"
- "生成斗买它结算"
- "生成结算单"
- "这些是斗买它的订单文件，将帮我生成 2026 年 1 月到 2026 年 2 月的结算单。"
- "帮我生成结算单"

### 输入要求

- 一个或多个 Excel 订单文件（.xlsx 或 .xlsm）
- 日期范围（从用户对话中提取）

### 输出

为每个商户生成一个结算单 Excel 文件，包含：
- **订单**工作表：筛选和排序的订单项
- **汇总**工作表：汇总数据（总净额、费率、服务费、应付金额）

## 配置说明

### mapping.json

定义商户、仓库和费率：

```json
[
  {
    "merchant_name": "商户名称",
    "ware_houses": ["仓库 1", "仓库 2"],
    "platform_fee_rate": 0.03,
    "admin_fee_rate": 0.02
  }
]
```

### template.xlsx

Excel 模板，包含：
- **订单**工作表：用于订单详情
- **汇总**工作表：用于汇总计算

## 技术支持

如遇问题，请检查：
1. OpenClaw 文档
2. Python 脚本输出
3. OpenClaw 服务日志
