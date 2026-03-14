#!/usr/bin/env python3
"""
Generate merchant settlement files from order exports.
Usage:
    python generate_settlements.py <order_file1> [order_file2 ...] --mapping mapping.json --date_range "2025年1月" [--template template.xlsx]
"""

import argparse
import json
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


def main():
    parser = argparse.ArgumentParser(description="Generate merchant settlement files.")
    parser.add_argument("order_files", nargs="+", help="Path(s) to order Excel file(s).")
    parser.add_argument("--mapping", required=True, help="Path to mapping JSON file.")
    parser.add_argument("--date_range", required=True, help="Date range string for settlement title.")
    parser.add_argument("--template", help="Optional template Excel file with formatting.")
    args = parser.parse_args()

    # 1. Load and validate mapping
    try:
        with open(args.mapping, 'r', encoding='utf-8') as f:
            mapping = json.load(f)
        warehouse_to_merchant = validate_mapping(mapping)
    except Exception as e:
        print(f"Error in mapping file: {e}", file=sys.stderr)
        sys.exit(1)

    # 2. Process all order files
    all_items = []
    for file in args.order_files:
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
    for merchant_name, group in combined.groupby("merchant"):
        group_sorted = group.sort_values("创建时间").reset_index(drop=True)

        total_net = group_sorted["已支付金额"].sum()
        merchant_config = next(m for m in mapping if m["merchant_name"] == merchant_name)
        fee_rate = merchant_config["platform_fee_rate"] + merchant_config["admin_fee_rate"]
        service_fee = total_net * fee_rate
        total_payable = total_net - service_fee

        out_file = f"{merchant_name}_{args.date_range}.xlsx"
        out_path = Path(out_file)

        # Use template if provided
        if args.template:
            # Load template workbook
            wb = load_workbook(args.template)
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
            ws_summary["B1"] = f'{args.date_range} “斗买它”商城平台服务费结算单'
            ws_summary["A3"] = 1
            ws_summary["B3"] = merchant_name
            ws_summary["C3"] = total_net
            ws_summary["E3"] = total_net
            ws_summary["F3"] = fee_rate
            ws_summary["G3"] = service_fee
            ws_summary["H3"] = total_payable

            # Save the workbook
            wb.save(out_path)
            print(f"Generated {out_path} (using template)")
        else:
            # Fallback to previous method (create new workbook with basic formatting)
            with pd.ExcelWriter(out_path, engine='openpyxl') as writer:
                group_sorted.to_excel(writer, sheet_name="订单", index=False)

                summary_df = pd.DataFrame()
                summary_df.to_excel(writer, sheet_name="汇总", index=False, header=False, startrow=2)

                workbook = writer.book
                sheet = workbook["汇总"]

                sheet["B1"] = f'{args.date_range} “斗买它”商城平台服务费结算单'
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

            print(f"Generated {out_path}")

    print("Done.")


if __name__ == "__main__":
    main()