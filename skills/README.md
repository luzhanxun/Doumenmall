# 生成斗买它结算单 (Generate Doumaita Settlement)

OpenClaw skill for generating merchant settlement files from order Excel exports.

## Installation

Copy the skill file to your OpenClaw skills directory:

```bash
# Copy to OpenClaw skills directory
cp "生成斗买它结算单.skill" ~/.openclaw/skills/
```

Or use the full path in your OpenClaw configuration:

```json
{
  "skills": [
    "d:/Code/AI/DoumenMall/skills/生成斗买它结算单.skill"
  ]
}
```

## Usage

### Trigger Phrases

- "生成斗买它结算单"
- "生成斗买它结算"
- "生成结算单"
- "这些是斗买它的订单文件，将帮我生成 2026 年 1 月到 2026 年 2 月的结算单。"
- "帮我生成结算单"

### Example

**User:** "这些是斗买它的订单文件，将帮我生成 2026 年 1 月到 2026 年 2 月的结算单。"

The skill will:
1. Process the uploaded order Excel files
2. Parse the date range "2026 年 1 月到 2026 年 2 月"
3. Generate settlement files for each merchant
4. Return the generated Excel files

## Requirements

- Python 3.7+
- pandas
- openpyxl

## Configuration Files

The skill requires the following files in the script directory:

- `mapping.json` - Defines merchants, warehouses, and fee rates
- `template.xlsx` (optional) - Template for consistent formatting

## Output

The skill generates one Excel file per merchant with:
- `订单` sheet: Filtered and sorted order items
- `汇总` sheet: Summary with total net, fee rate, service fee, and payable amount
