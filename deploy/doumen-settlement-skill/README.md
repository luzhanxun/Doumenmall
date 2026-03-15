# Doumen Settlement Skill for OpenClaw

生成斗买它结算单 - Generate Doumaita merchant settlement files from order Excel exports.

## Files in This Package

```
doumen-settlement-skill/
├── generate_settlements_skill.py    # Main Python script
├── 生成斗买它结算单.skill          # OpenClaw skill configuration
├── mapping.json                     # Merchant/warehouse configuration
├── template.xlsx                    # Excel template for settlement files
├── requirements.txt                 # Python dependencies
└── README.md                        # This file
```

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- OpenClaw server installed on Linux

## Installation Steps

### Step 1: Install Python Dependencies

```bash
cd /path/to/doumen-settlement-skill
pip3 install -r requirements.txt
```

Or install globally:

```bash
sudo pip3 install pandas openpyxl
```

### Step 2: Copy Skill to OpenClaw Skills Directory

Copy the skill file to your OpenClaw skills directory:

```bash
# Copy the skill configuration
cp 生成斗买它结算单.skill ~/.openclaw/skills/

# Copy the entire skill package to a permanent location
sudo mkdir -p /opt/openclaw/skills/doumen-settlement
sudo cp -r * /opt/openclaw/skills/doumen-settlement/
```

### Step 3: Update Skill Configuration Path

Edit the skill file to use absolute paths if needed:

```bash
# The ${script_dir} variable in the skill config automatically
# resolves to the directory containing the skill file
```

### Step 4: Set Proper Permissions

```bash
# Make the Python script executable
chmod +x generate_settlements_skill.py

# Ensure OpenClaw can read the skill files
chmod 644 生成斗买它结算单.skill mapping.json
chmod 644 template.xlsx
```

### Step 5: Restart OpenClaw

```bash
# Restart your OpenClaw service
# Command depends on your setup
sudo systemctl restart openclaw
# Or if running manually:
# Kill and restart the OpenClaw process
```

## Configuration

### mapping.json

Defines merchants, warehouses, and fee rates:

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

Excel template with pre-formatted sheets:
- **订单** sheet: For order details
- **汇总** sheet: For summary calculations

## Usage

### Trigger Phrases

- "生成斗买它结算单"
- "生成斗买它结算"
- "生成结算单"
- "这些是斗买它的订单文件，将帮我生成 2026 年 1 月到 2026 年 2 月的结算单。"
- "帮我生成结算单"

### Example Interaction

```
User: 这些是斗买它的订单文件，将帮我生成 2026 年 1 月到 2026 年 2 月的结算单。
[User uploads: order_202501.xlsx, order_202502.xlsx]

Skill: Processing 2 order files for date range 2026 年 1 月到 2026 年 2 月...
Generated: /tmp/openclaw_output/海鲈生鲜专营店_2026 年 1 月 -2 月.xlsx
Generated: /tmp/openclaw_output/斗买它官方自营店_2026 年 1 月 -2 月.xlsx
Generated: /tmp/openclaw_output/停云小镇官方自营店_2026 年 1 月 -2 月.xlsx

[Download links for generated files]
```

## Testing

Test the skill directly:

```bash
python3 generate_settlements_skill.py \
  --orders order_202501.xlsx order_202502.xlsx \
  --date_range "2026 年 1 月到 2026 年 2 月" \
  --output_dir ./output
```

## Troubleshooting

### Python Not Found

```bash
# Check Python installation
python3 --version

# If not installed:
sudo apt-get install python3 python3-pip  # Debian/Ubuntu
sudo yum install python3 python3-pip      # RHEL/CentOS
```

### Module Not Found

```bash
# Reinstall dependencies
pip3 install -r requirements.txt --user
```

### Permission Denied

```bash
# Fix permissions
chmod 755 generate_settlements_skill.py
chmod 644 *.json *.xlsx *.skill
```

### Encoding Issues

Ensure your locale supports UTF-8:

```bash
# Check current locale
locale

# Set UTF-8 locale if needed
export LC_ALL=C.UTF-8
export LANG=C.UTF-8
```

### OpenClaw Skill Not Triggering

1. Verify the skill file is in the correct directory
2. Check OpenClaw logs for errors
3. Ensure the skill configuration JSON is valid:
   ```bash
   python3 -m json.tool 生成斗买它结算单.skill
   ```

## Support

For issues with the skill, check:
1. OpenClaw documentation
2. Python script output for error messages
3. OpenClaw server logs
