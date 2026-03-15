# OpenClaw Skill Installation Guide

## 生成斗买它结算单 (Generate Doumaita Settlement)

### Files Created

1. **generate_settlements_skill.py** - Skill-compliant wrapper script
2. **skills/生成斗买它结算单.skill** - OpenClaw skill configuration
3. **skills/README.md** - Skill documentation

### Installation Steps

#### Option 1: Global Installation

Copy the skill file to your OpenClaw skills directory:

```bash
# Windows (PowerShell)
Copy-Item "d:\Code\AI\DoumenMall\skills\生成斗买它结算单.skill" ~/.openclaw/skills/

# Or add to your OpenClaw configuration:
# Edit ~/.openclaw/config.json and add the skill path
```

#### Option 2: Project-Local Installation

The skill can reference the script directly from the project directory. The skill configuration uses `${script_dir}` to resolve paths relative to the skill file location.

### Configuration Requirements

Ensure the following files exist in the project directory:

- `mapping.json` - Merchant/warehouse mapping configuration
- `template.xlsx` - Optional template for consistent formatting

### Usage Examples

**Example 1: Basic settlement generation**
```
User: 这些是斗买它的订单文件，将帮我生成 2026 年 1 月到 2026 年 2 月的结算单。
[Attaches: order_202501.xlsx, order_202502.xlsx]
```

**Example 2: Short date format**
```
User: 生成斗买它结算单，日期范围是 2025 年 3 月 -5 月
[Attaches: input.xlsx]
```

**Example 3: Single month**
```
User: 生成结算单，2025 年 1 月的订单
[Attaches: order_202501.xlsx]
```

### Supported Date Range Formats

| Format | Example |
|--------|---------|
| Full range | 2026 年 1 月到 2026 年 2 月 |
| Same year | 2025 年 1 月 -3 月 |
| Single month | 2025 年 1 月 |

### Output

The skill generates one Excel file per merchant:
- `海鲈生鲜专营店_2026 年 1 月 -2 月.xlsx`
- `斗买它官方自营店_2026 年 1 月 -2 月.xlsx`
- `停云小镇官方自营店_2026 年 1 月 -2 月.xlsx`

Each file contains:
- **订单** sheet: Filtered and sorted order items
- **汇总** sheet: Summary with calculations (total net, fee rate, service fee, payable amount)

### Troubleshooting

**Issue: Script not found**
- Ensure Python is in PATH
- Verify the script path in the skill configuration matches your installation

**Issue: Encoding errors in console output**
- This is a display issue only; the generated files are correct
- Set PYTHONIOENCODING=utf-8 in environment if needed

**Issue: Unknown warehouse error**
- Check that all warehouses in order files are defined in mapping.json
