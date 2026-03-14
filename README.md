## Install dependencies:

pip install pandas openpyxl

## Without template

python generate_settlements.py order_202501.xlsx order_202502.xlsx --mapping mapping.json --date_range "2025年1月-2月"

## With template

python generate_settlements.py order_*.xlsx --mapping mapping.json --date_range "2025年1月-2025年6月" --template template.xlsx

python generate_settlements.py input.xlsx --mapping mapping.json --date_range "2025年1月-2025年6月" --template template.xlsx