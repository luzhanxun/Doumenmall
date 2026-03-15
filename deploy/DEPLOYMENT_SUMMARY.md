# Deployment Summary - 生成斗买它结算单 Skill

## Files Created

### Deployment Package
Located in: `deploy/doumen-settlement-skill/`

```
deploy/doumen-settlement-skill/
├── generate_settlements_skill.py    # Main Python script (Linux-compatible)
├── 生成斗买它结算单.skill          # OpenClaw skill configuration
├── mapping.json                     # Merchant/warehouse mapping
├── template.xlsx                    # Excel template
├── requirements.txt                 # Python dependencies (pandas, openpyxl)
├── README.md                        # English documentation
├── README_CN.md                     # Chinese documentation
└── deploy.sh                        # Automated deployment script
```

### Deployment Guide
- `deploy/DEPLOYMENT_GUIDE_CN.md` - Comprehensive Chinese deployment guide
- `deploy/DEPLOYMENT_GUIDE_EN.md` - Comprehensive English deployment guide (this file)

### Archive
- `deploy/doumen-settlement-skill.tar.gz` - Compressed archive for easy transfer

---

## Quick Start (3 Steps)

### Step 1: Upload to Server

```bash
# Using scp from your local machine
scp deploy/doumen-settlement-skill.tar.gz user@your-server:~/
```

### Step 2: SSH and Deploy

```bash
# SSH to server
ssh user@your-server

# Extract and deploy
tar -xzvf doumen-settlement-skill.tar.gz
cd doumen-settlement-skill
chmod +x deploy.sh
./deploy.sh
```

### Step 3: Restart OpenClaw

```bash
sudo systemctl restart openclaw
```

---

## Key Changes for Linux

1. **Python command**: Changed from `python` to `python3`
2. **Environment variables**: Added `LC_ALL=C.UTF-8` for UTF-8 support
3. **Path handling**: Using `Path(__file__).resolve().parent` for cross-platform compatibility
4. **Deployment script**: Created `deploy.sh` for automated Linux deployment

---

## Configuration Files

### mapping.json
Defines merchants, warehouses, and fee rates. Edit this file to match your business configuration.

### template.xlsx
Excel template with pre-formatted sheets. Modify for custom styling.

### 生成斗买它结算单.skill
OpenClaw skill configuration. Key settings:
- Trigger phrases for skill activation
- Input arguments (files, date range)
- Execution command and environment

---

## Testing

### Test Python Script Directly

```bash
cd /opt/openclaw/skills/doumen-settlement
python3 generate_settlements_skill.py \
  --orders test_order.xlsx \
  --date_range "2026 年 1 月到 2026 年 2 月" \
  --output_dir /tmp/test
```

### Test in OpenClaw

1. Start a conversation with OpenClaw
2. Say: "生成斗买它结算单"
3. Upload order files when prompted
4. Specify date range in your message

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Module not found | `pip3 install pandas openpyxl` |
| Permission denied | `chmod +x deploy.sh && ./deploy.sh` |
| Chinese garbled text | Set `LC_ALL=C.UTF-8` |
| Skill not triggering | Check `~/.openclaw/skills/` and restart service |

---

## File Locations After Deployment

| File | Location |
|------|----------|
| Skill config | `~/.openclaw/skills/生成斗买它结算单.skill` |
| Python script | `/opt/openclaw/skills/doumen-settlement/generate_settlements_skill.py` |
| Mapping | `/opt/openclaw/skills/doumen-settlement/mapping.json` |
| Template | `/opt/openclaw/skills/doumen-settlement/template.xlsx` |

---

## Support

For detailed instructions, see:
- `DEPLOYMENT_GUIDE_CN.md` - Chinese guide
- `doumen-settlement-skill/README_CN.md` - Chinese README
- `doumen-settlement-skill/README.md` - English README

---

**Version:** 1.0.0
**Date:** 2026-03-14
