#!/usr/bin/env python3
"""
Generate merchant settlement files from order exports - OpenClaw Skill Version.

This script is designed to be called from an OpenClaw skill.
It receives file paths and parameters from the skill runtime.

Usage (from OpenClaw skill):
    python generate_settlements_skill.py --orders <file1> <file2> ... --date_range "2026 年 1 月到 2026 年 2 月"

The script will output generated settlement files to the current directory.
"""

import argparse
import json
import os
import sys
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, numbers
from openpyxl.utils import get_column_letter


def validate_mapping(mapping_data):
    """Check mapping JSON structure and warehouse uniqueness."""
    if not isinstance(mapping_data, list):
        raise ValueError("Mapping JSON must be an array of merchant objects.")

    warehouse_to_merchant = {}
    for idx, merchant in enumerate(mapping_data):
        required_keys = {"merchant_name", "ware_houses", "platform_fee_rate", "admin_fee_rate"}
        if not required_keys.issubset(merchant.keys()):
            raise ValueError(f"Merchant at index {idx} missing one of {required_keys}")

        if not isinstance(merchant["ware_houses"], list):
            raise ValueError(f"Merchant '{merchant['merchant_name']}': 'ware_houses' must be a list.")

        for wh in merchant["ware_houses"]:
            if wh in warehouse_to_merchant:
                raise ValueError(f"Warehouse '{wh}' already assigned to '{warehouse_to_merchant[wh]}'.")
            warehouse_to_merchant[wh] = merchant["merchant_name"]

    return warehouse_to_merchant


def fill_order_data(df, order_id_col="订单号"):
    """
    Fill forward order-level columns for continuation rows.
    Assumes:
      - The first row of each order has all columns filled.
      - Subsequent rows have empty cells for order-level columns.
    For each row, if order_id is empty, copy values from previous row
    for any column where the current cell is empty (NaN).
    """
    df = df.copy()
    df.reset_index(drop=True, inplace=True)

    prev_row = None
    for i in range(len(df)):
        current = df.iloc[i]
        is_continuation = pd.isna(current.get(order_id_col)) or str(current.get(order_id_col)).strip() == ""

        if is_continuation and prev_row is not None:
            for col in df.columns:
                if pd.isna(current[col]) or (isinstance(current[col], str) and current[col].strip() == ""):
                    df.at[i, col] = prev_row[col]
        prev_row = df.iloc[i].copy()
    return df


def parse_order_file(file_path, warehouse_col="出货仓库", net_value_col="已支付金额", date_col="创建时间"):
    """Read an order file, fill continuation rows, and return DataFrame with parsed dates."""
    df = pd.read_excel(file_path, dtype=str)
    df = fill_order_data(df)
    df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
    df[net_value_col] = pd.to_numeric(df[net_value_col], errors='coerce').fillna(0)
    return df


def write_dataframe_to_sheet(ws, df, start_row=2):
    """
    Write DataFrame values to worksheet starting at start_row.
    Assumes header is already present in row 1.
    """
    # Clear existing data rows (if any) to avoid leftovers
    if ws.max_row >= start_row:
        ws.delete_rows(start_row, ws.max_row - start_row + 1)

    # Write data rows
    for r_idx, row in enumerate(df.itertuples(index=False), start=start_row):
        for c_idx, value in enumerate(row, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=value)


def parse_date_range(date_range_str):
    """
    Parse date range string like "2026 年 1 月到 2026 年 2 月" or "2025 年 1 月 -2 月".
    Returns a normalized date range string for use in filenames.
    """
    import re

    # Try format: "2026 年 1 月到 2026 年 2 月"
    match = re.search(r'(\d{4}) 年 (\d{1,2}) 月到 (\d{4}) 年 (\d{1,2}) 月', date_range_str)
    if match:
        year1, month1, year2, month2 = match.groups()
        if year1 == year2:
            return f"{year1}年{month1}月-{month2}月", f"{year1}年{month1}月-{month2}月"
        else:
            return f"{year1}年{month1}月-{year2}年{month2}月", f"{year1}年{month1}月-{year2}年{month2}月"

    # Try format: "2025 年 1 月 -2 月" (same year, different months)
    match = re.search(r'(\d{4}) 年 (\d{1,2}) 月 -(\d{1,2}) 月', date_range_str)
    if match:
        year, month1, month2 = match.groups()
        return f"{year}年{month1}月-{month2}月", f"{year}年{month1}月-{month2}月"

    # Try format: "2025 年 1 月" (single month)
    match = re.search(r'(\d{4}) 年 (\d{1,2}) 月', date_range_str)
    if match:
        year, month = match.groups()
        return f"{year}年{month}月", f"{year}年{month}月"

    # Fallback: use as-is
    return date_range_str, date_range_str


def main():
    parser = argparse.ArgumentParser(description="Generate merchant settlement files (OpenClaw Skill).")
    parser.add_argument("--orders", nargs="+", required=True, help="Path(s) to order Excel file(s).")
    parser.add_argument("--date_range", required=True, help="Date range string for settlement title.")
    parser.add_argument("--mapping", help="Path to mapping JSON file (default: mapping.json in script directory).")
    parser.add_argument("--template", help="Optional template Excel file (default: template.xlsx in script directory).")
    parser.add_argument("--output_dir", help="Output directory for settlement files (default: current directory).")
    args = parser.parse_args()

    # Resolve paths relative to script directory
    script_dir = Path(__file__).parent

    mapping_path = Path(args.mapping) if args.mapping else script_dir / "mapping.json"
    template_path = Path(args.template) if args.template else script_dir / "template.xlsx"
    output_dir = Path(args.output_dir) if args.output_dir else Path.cwd()
    output_dir.mkdir(parents=True, exist_ok=True)

    # Parse date range
    display_date_range, filename_date_range = parse_date_range(args.date_range)

    # 1. Load and validate mapping
    try:
        with open(mapping_path, 'r', encoding='utf-8') as f:
            mapping = json.load(f)
        warehouse_to_merchant = validate_mapping(mapping)
    except Exception as e:
        print(f"Error in mapping file: {e}", file=sys.stderr)
        sys.exit(1)

    # 2. Process all order files
    all_items = []
    for file in args.orders:
        try:
            df = parse_order_file(file)
            all_items.append(df)
        except Exception as e:
            print(f"Error processing file {file}: {e}", file=sys.stderr)
            sys.exit(1)

    if not all_items:
        print("No order data found.", file=sys.stderr)
        sys.exit(1)

    combined = pd.concat(all_items, ignore_index=True)

    # 3. Map to merchants
    unknown_warehouses = set(combined["出货仓库"].dropna().unique()) - set(warehouse_to_merchant.keys())
    if unknown_warehouses:
        print(f"Unknown warehouse(s): {unknown_warehouses}", file=sys.stderr)
        sys.exit(1)

    combined["merchant"] = combined["出货仓库"].map(warehouse_to_merchant)

    # 4. Group by merchant and generate files
    generated_files = []
    for merchant_name, group in combined.groupby("merchant"):
        group_sorted = group.sort_values("创建时间").reset_index(drop=True)

        total_net = group_sorted["已支付金额"].sum()
        merchant_config = next(m for m in mapping if m["merchant_name"] == merchant_name)
        fee_rate = merchant_config["platform_fee_rate"] + merchant_config["admin_fee_rate"]
        service_fee = total_net * fee_rate
        total_payable = total_net - service_fee

        out_file = f"{merchant_name}_{filename_date_range}.xlsx"
        out_path = output_dir / out_file

        # Use template if provided
        if template_path.exists():
            # Load template workbook
            wb = load_workbook(template_path)
            # Ensure required sheets exist (create if missing)
            if "订单" not in wb.sheetnames:
                wb.create_sheet("订单")
            if "汇总" not in wb.sheetnames:
                wb.create_sheet("汇总")

            # Write orders to "订单" sheet
            ws_orders = wb["订单"]
            write_dataframe_to_sheet(ws_orders, group_sorted)

            # Update summary in "汇总" sheet
            ws_summary = wb["汇总"]
            ws_summary["B1"] = f'{display_date_range} “斗买它”商城平台服务费结算单'
            ws_summary["A3"] = 1
            ws_summary["B3"] = merchant_name
            ws_summary["C3"] = total_net
            ws_summary["E3"] = total_net
            ws_summary["F3"] = fee_rate
            ws_summary["G3"] = service_fee
            ws_summary["H3"] = total_payable

            # Save the workbook
            wb.save(out_path)
            generated_files.append(str(out_path))
            print(f"Generated {out_path} (using template)")
        else:
            # Fallback to basic method
            with pd.ExcelWriter(out_path, engine='openpyxl') as writer:
                group_sorted.to_excel(writer, sheet_name="订单", index=False)

                summary_df = pd.DataFrame()
                summary_df.to_excel(writer, sheet_name="汇总", index=False, header=False, startrow=2)

                workbook = writer.book
                sheet = workbook["汇总"]

                sheet["B1"] = f'{display_date_range} “斗买它”商城平台服务费结算单'
                sheet["A3"] = 1
                sheet["B3"] = merchant_name
                sheet["C3"] = total_net
                sheet["E3"] = total_net
                sheet["F3"] = fee_rate
                sheet["G3"] = service_fee
                sheet["H3"] = total_payable

                title_font = Font(bold=True, size=14)
                sheet["B1"].font = title_font

                for cell in ["C3", "E3", "G3", "H3"]:
                    sheet[cell].number_format = numbers.FORMAT_CURRENCY_CN
                sheet["F3"].number_format = numbers.FORMAT_PERCENTAGE

                for col in ["A", "B", "C", "D", "E", "F", "G", "H"]:
                    sheet.column_dimensions[col].width = 15

            generated_files.append(str(out_path))
            print(f"Generated {out_path}")

    # Output generated files as JSON for OpenClaw to capture
    print(f"\n---GENERATED_FILES---")
    print(json.dumps(generated_files, ensure_ascii=False))
    print("---END_FILES---")
    print("Done.")


if __name__ == "__main__":
    main()
