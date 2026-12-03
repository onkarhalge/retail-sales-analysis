# Retail Sales - Data Cleaning & Analysis (Python Mini Project)

## Run in PyCharm
1. Unzip and open the folder in PyCharm (File > Open).
2. Create/select a Python interpreter (File > Settings > Project > Python Interpreter).
3. Open the terminal in PyCharm and run:  `pip install -r requirements.txt`
4. Right-click `main.py` > Run 'main'.

## Structure
- data/sales_data.csv   - raw, messy dataset (1,030 rows)
- main.py               - load, clean, analyze, visualize
- generate_dataset.py   - script that created the dataset (optional)
- output/               - cleaned CSV and charts are saved here

## Cleaning steps
Standardize column names, remove duplicates, fix city text, convert dates,
fill missing values with median, recompute sales, remove outliers (IQR), add new columns.

## Tools
pandas, numpy, matplotlib
