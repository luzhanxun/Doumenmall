# 生成斗买它结算单 - OpenClaw Skill

Generate Doumaita merchant settlement files from order Excel exports.

## Installation

```bash
# Upload to server
scp -r openclaw-skill/ user@your-server:/tmp/

# SSH and install
ssh user@your-server
cd /tmp/openclaw-skill
chmod +x install.sh
./install.sh
```

## Manual Installation

```bash
# Create skill directory
mkdir -p ~/.openclaw/workspace/skills/生成斗买它结算单

# Copy files
cp * ~/.openclaw/workspace/skills/生成斗买它结算单/

# Install dependencies
pip3 install -r requirements.txt --break-system-packages
# or
pip3 install -r requirements.txt --user
```

## Files

```
~/.openclaw/workspace/skills/生成斗买它结算单/
├── SKILL.md                       # Skill configuration (YAML front matter)
├── generate_settlements_skill.py  # Python script
├── mapping.json                   # Merchant/warehouse mapping
├── template.xlsx                  # Excel template
└── requirements.txt               # Python dependencies
```

## Usage

Trigger phrases:
- 生成斗买它结算单
- 生成斗买它结算
- 生成结算单
- 这些是斗买它的订单文件，将帮我生成 2026 年 1 月到 2026 年 2 月的结算单

## Testing

```bash
cd ~/.openclaw/workspace/skills/生成斗买它结算单
python3 generate_settlements_skill.py \
  --orders test.xlsx \
  --date_range "2026 年 1 月到 2026 年 2 月" \
  --output_dir /tmp/test
```
