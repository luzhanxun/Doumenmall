# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Doumen Merchant Settlement Generator - generates merchant settlement Excel files from order export files. Each settlement file contains aggregated order data and fee calculations for one merchant.

## Commands

```bash
# Install dependencies
pip install pandas openpyxl

# Without template
python generate_settlements.py order_202501.xlsx order_202502.xlsx --mapping mapping.json --date_range "2025 年 1 月 -2 月"

# With template
python generate_settlements.py input.xlsx --mapping mapping.json --date_range "2025 年 1 月 -2025 年 6 月" --template template.xlsx
```

## Architecture

**Single-file Python application** (`generate_settlements.py`) with the following workflow:

1. **Load mapping** - Reads `mapping.json` defining merchants, their warehouses, and fee rates
2. **Parse order files** - Reads Excel exports, fills forward order-level data for multi-item orders
3. **Map to merchants** - Validates warehouses exist in mapping, assigns each row to a merchant
4. **Generate settlements** - Creates one Excel file per merchant with:
   - `订单` sheet: filtered and sorted order items
   - `汇总` sheet: summary with total net, fee rate, service fee, and payable amount

**Key functions:**
- `validate_mapping()` - validates JSON structure and warehouse uniqueness
- `fill_order_data()` - fills empty order-level columns for continuation rows
- `parse_order_file()` - reads Excel, fills continuation rows, parses dates/net values
- `write_dataframe_to_sheet()` - writes DataFrame to existing worksheet preserving formatting

## File Formats

**mapping.json**: Array of merchant objects with `merchant_name`, `ware_houses`, `platform_fee_rate`, `admin_fee_rate`

**Order Excel**: Single sheet with headers; key columns are `订单号`, `创建时间`, `出货仓库`, `已支付金额`

**Output Excel**: Two sheets (`订单`, `汇总`) with settlement calculations
