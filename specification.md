# Doumen Merchant Settlement Generator

## Overview
This program generates merchant settlement files (Excel format) from order export files (Excel format). Order files are exported from the Doumen mall system, typically monthly, but can span multiple months. One settlement file is created per merchant, aggregating all orders across warehouses belonging to that merchant.

## Inputs

### 1. Order files
- One or more Excel (`.xlsx`) files.
- Each file contains a **single sheet**.
- Rows represent order items. If an order has multiple items, it occupies multiple rows.
- The first row contains column headers.
- Orders are exported in **descending** order by the `创建时间` (creation time) column.
- For multi‑item orders, the order‑level columns (e.g., order ID, creation time, warehouse) are **empty** on the second and subsequent rows. Only item‑specific columns (product name, quantity, `已支付金额`, etc.) are filled.
- Key columns:
  - `订单号` – order identifier (used to group items)
  - `创建时间` – creation datetime (for sorting)
  - `出货仓库` – warehouse name (maps to a merchant)
  - `已支付金额` – net value of the item (summed per order/merchant)
- Any additional columns are preserved in the output.

### 2. Mapping JSON file
Contains merchant definitions. Format: array of objects, each with:

```json
{
  "merchant_name": "海鲈生鲜专营店",
  "ware_houses": ["海鲈生鲜专营店"],
  "platform_fee_rate": 0.03,
  "admin_fee_rate": 0.02
}
```

- **merchant_name**: string
- **ware_houses**: list of warehouse names belonging to this merchant
- **platform_fee_rate**: decimal (e.g., 0.05 for 5%)
- **admin_fee_rate**: decimal

Warehouse names must be unique across all merchants (no overlap).

3. Date range
A string used in the settlement title, e.g., "2025年1月" or "2025.01.01-2025.01.31".

4. Template file (optional)
An Excel template file (.xlsx) containing two sheets: 订单 and 汇总.

The 订单 sheet should have the desired header row (row 1) and any formatting (column widths, styles, etc.). The program will populate order data starting from row 2.

The 汇总 sheet should contain the summary layout, with cells B1, A3, B3, C3, E3, F3, G3, H3 left empty or with placeholder values; the program will overwrite these cells with the computed values while preserving all other formatting.

If no template is provided, the program generates a new workbook with basic formatting.

Output
For each merchant, one Excel file named {merchant_name}_{date_range}.xlsx containing two sheets:

Sheet 1: 订单
Contains all order items belonging to that merchant.

Headers are identical to the input file (or as defined in the template).

Rows are sorted ascending by 创建时间.

Multi‑item orders are fully expanded (one row per item) with order‑level data filled in.

Sheet 2: 汇总
Summary settlement data with the following cells filled:

| Cell | Content |
|------|---------|
| B1   | {date_range} "斗买它"商城平台服务费结算单 |
| A3   | 1 (serial number, always 1 as there is one summary row) |
| B3   | Merchant name |
| C3   | Sum of 已支付金额 for all items (total net sales) |
| E3   | Same as C3 |
| F3   | Service fee rate = platform_fee_rate + admin_fee_rate (displayed as percentage) |
| G3   | Service fee = C3 × F3 |
| H3   | Total payable = C3 – G3 |

All other cells and formatting are preserved from the template (if provided), otherwise basic formatting (bold title, currency, percentage) is applied.

## Execution Steps
- **Validate mapping**: Ensure JSON is well-formed, all required fields exist, and warehouses are unique.
- **Parse order files**: For each file:
  - Read all rows.
  - Fill forward order-level data for continuation rows (using the order ID column to detect order boundaries).
  - Combine all items into a single dataset.
- **Map to merchants**:
  - Look up the warehouse in each row using the 出货仓库 column.
  - If a warehouse is not found in the mapping, raise an error and abort.
  - Assign a merchant name to each row.
- **Generate settlement files**: For each merchant:
  - Filter its items.
  - Sort ascending by 创建时间.
  - If a template was provided:
    - Load the template workbook.
    - Write the sorted order items into the 订单 sheet starting at row 2 (preserving header and formatting).
    - Update the summary cells in the 汇总 sheet.
    - Save the file as {merchant_name}_{date_range}.xlsx.
  - If no template: create a new workbook with basic formatting as described.


Assumptions & Notes
The first column is assumed to be the order ID (订单号). If your file uses a different column name, adjust the logic accordingly.

Continuation rows are detected by an empty order ID cell. Order‑level columns are filled from the previous row only if the current cell is empty.

The 已支付金额 column is summed for totals.

All data is read as strings initially to preserve empty cells; numeric conversion is done explicitly.

Date parsing uses proper datetime conversion; invalid dates may cause sorting issues.

When using a template, the program preserves all existing formatting in both sheets. Only the data rows in 订单 (starting row 2) and the specified summary cells in 汇总 are overwritten.

If the template lacks the required sheets, they will be created (but with no formatting). It is recommended to ensure both sheets exist in the template.