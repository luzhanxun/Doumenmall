---
name: 生成斗买它结算单
description: Generate Doumaita merchant settlement files from order Excel exports
trigger: phrase
phrases:
  - 生成斗买它结算单
  - 生成斗买它结算
  - 生成结算单
  - 这些是斗买它的订单文件
  - 帮我生成结算单
  - generate settlement
  - generate merchant settlement
arguments:
  - name: order_files
    description: Order Excel files uploaded by the user
    type: files
    required: true
    accept: [.xlsx, .xlsm]
  - name: date_range
    description: Date range for the settlement period
    type: string
    required: true
    extract_from_query: true
execution:
  command: python3
  args:
    - ${script_dir}/generate_settlements_skill.py
    - --orders
    - ${order_files}
    - --date_range
    - ${date_range}
    - --output_dir
    - ${output_dir}
  env:
    PYTHONIOENCODING: utf-8
    LC_ALL: C.UTF-8
output:
  type: files
  description: Generated settlement Excel files for each merchant
---

## Usage Examples

**Example 1:**
User: 这些是斗买它的订单文件，将帮我生成 2026 年 1 月到 2026 年 2 月的结算单。
[Uploads order files]

**Example 2:**
User: 生成斗买它结算单，日期范围是 2025 年 3 月 -5 月
[Uploads order files]

## Notes

- Requires mapping.json and optionally template.xlsx in the same directory
- Generates one settlement file per merchant
- Date formats: "YYYY 年 MM 月到 YYYY 年 MM 月", "YYYY 年 MM 月 -MM 月", "YYYY 年 MM 月"
