"""Preflight the validated Olist CSV snapshot against our proposed MySQL schema.
Run from the repository: python scripts/profile_mysql_compatibility.py
Reads processed data and schema documents; writes only a profiling report.
Does not connect to MySQL or modify source/processed CSVs.
"""
from pathlib import Path
from decimal import Decimal, InvalidOperation
import re

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'processed'
REPORTS = ROOT / 'reports'

# Parent-first order, matching 02_create_tables.sql.
TABLES = [
    ('Category Translation', 'category_translation_cleaned.csv', 73, 3),
    ('Geolocation ZIP Lookup', 'geolocation_zip_lookup.csv', 19015, 29),
    ('Customers', 'customers_cleaned.csv', 99441, 34),
    ('Sellers', 'sellers_cleaned.csv', 3095, 33),
    ('Products', 'products_cleaned.csv', 32951, 26),
    ('Geolocation', 'geolocation_cleaned.csv', 738332, 15),
    ('Orders', 'orders_cleaned.csv', 99441, 26),
    ('Order Items', 'order_items_cleaned.csv', 112650, 8),
    ('Payments', 'payments_cleaned.csv', 103886, 9),
    ('Reviews', 'reviews_cleaned.csv', 99224, 11),
]
KEYS = {
    'Category Translation': ['product_category_name'],
    'Geolocation ZIP Lookup': ['geolocation_zip_prefix_standardized'],
    'Customers': ['customer_id'], 'Sellers': ['seller_id'],
    'Products': ['product_id'], 'Orders': ['order_id'],
    'Order Items': ['order_id', 'order_item_id'],
    'Payments': ['order_id', 'payment_sequential'],
    'Reviews': ['review_id', 'order_id'],
    # Geolocation's auto-increment key is not a CSV column.
}
ZIP = 'geolocation_zip_prefix_standardized'
FKS = {
    'Customers': [(ZIP, 'Geolocation ZIP Lookup', ZIP, 278)],
    'Sellers': [(ZIP, 'Geolocation ZIP Lookup', ZIP, 7)],
    'Geolocation': [(ZIP, 'Geolocation ZIP Lookup', ZIP, 0)],
    'Products': [('product_category_name', 'Category Translation', 'product_category_name', 610)],
    'Orders': [('customer_id', 'Customers', 'customer_id', 0)],
    'Order Items': [('order_id', 'Orders', 'order_id', 0),
                    ('product_id', 'Products', 'product_id', 0),
                    ('seller_id', 'Sellers', 'seller_id', 0)],
    'Payments': [('order_id', 'Orders', 'order_id', 0)],
    'Reviews': [('order_id', 'Orders', 'order_id', 0)],
}
MONEY_TOTALS = {
    ('Order Items', 'price'): Decimal('13591643.70'),
    ('Order Items', 'freight_value'): Decimal('2251909.54'),
    ('Payments', 'payment_value'): Decimal('16008872.12'),
}
SOURCES = {'olist_original', 'manual_supplement'}
MERGE_STATUS = {'both', 'left_only'}


def require(condition, message):
    """Unlike assert, this check still runs under python -O."""
    if not bool(condition):
        raise ValueError(message)


def read_schema():
    """Read documented proposed SQL types, then reconcile with metadata."""
    metadata = pd.read_csv(REPORTS / 'processed_schema_metadata.csv')
    pattern = re.compile(
        r'^\| (\d+) \| `([^`]+)` \| `([^`]+)` \| ([\d,]+) \| ([^|]+) \|'
    )
    records = []
    dataset = None
    for line in (REPORTS / 'processed_schema.md').read_text(encoding='utf-8-sig').splitlines():
        section = re.match(r'^### 3\.\d+ (.+)$', line)
        if section:
            dataset = section.group(1).strip()
        match = pattern.match(line)
        if match:
            pos, name, dtype, missing, sql_type = match.groups()
            records.append((dataset, int(pos), name, dtype,
                            int(missing.replace(',', '')), sql_type.strip()))
    fields = ['Dataset', 'Column_Position', 'Column_Name',
              'Pandas_Data_Type', 'Missing_Values']
    schema = pd.DataFrame(records, columns=fields + ['MySQL_Type'])
    require(len(schema) == len(metadata) == 194, 'Expected 194 documented columns')
    require(not schema.duplicated(['Dataset', 'Column_Name']).any(), 'Duplicate schema columns')
    left = schema[fields].sort_values(fields[:2]).reset_index(drop=True)
    right = metadata[fields].sort_values(fields[:2]).reset_index(drop=True)
    require(left.equals(right), 'Markdown schema and metadata CSV disagree')
    require(set(schema['Dataset']) == {t[0] for t in TABLES}, 'Unexpected dataset inventory')
    return schema


def profile_column(series, sql_type, expected_missing, label):
    """Check value representation, SQL type capacity and observed null counts."""
    missing = int(series.isna().sum())
    require(missing == expected_missing, f'{label}: missing count {missing}, expected {expected_missing}')
    values = series.dropna()
    result = {'Missing': missing, 'Max_Characters': None, 'Max_UTF8_Bytes': None,
              'Minimum': None, 'Maximum': None, 'Exact_Money_Total': None}
    if values.empty:
        return result

    if sql_type == 'BOOLEAN':
        # Includes nullable object-dtype Boolean columns from enrichment.
        require(values.isin(['True', 'False']).all(), f'{label}: invalid Boolean text')
    elif sql_type in {'INT', 'TINYINT'}:
        lo, hi = (-2147483648, 2147483647) if sql_type == 'INT' else (-128, 127)
        # Check unique lexical values with Decimal, avoiding float rounding.
        nums = [Decimal(str(v)) for v in values.unique()]
        require(all(n.is_finite() and lo <= n <= hi and n == n.to_integral_value()
                    for n in nums), f'{label}: non-integer or out of range for {sql_type}')
        result.update(Minimum=int(min(nums)), Maximum=int(max(nums)))
    elif sql_type == 'DOUBLE':
        nums = pd.to_numeric(values, errors='raise').to_numpy(dtype='float64')
        require(np.isfinite(nums).all(), f'{label}: non-finite DOUBLE')
        result.update(Minimum=float(nums.min()), Maximum=float(nums.max()))
    elif sql_type == 'DECIMAL(14,2)':
        # Decimal is constructed directly from the CSV string, never a float.
        nums = [Decimal(str(v)) for v in values]
        limit = Decimal('999999999999.99')
        cent = Decimal('0.01')
        require(all(n.is_finite() and abs(n) <= limit and n == n.quantize(cent)
                    for n in nums), f'{label}: does not fit DECIMAL(14,2) exactly')
        result.update(Minimum=str(min(nums)), Maximum=str(max(nums)),
                      Exact_Money_Total=str(sum(nums, Decimal(0)).quantize(cent)))
    elif sql_type == 'DATETIME':
        require(values.str.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}').all(),
                f'{label}: unexpected timestamp format')
        dates = pd.to_datetime(values, format='%Y-%m-%d %H:%M:%S', errors='raise')
        require(dates.notna().all() and dates.dt.year.between(1000, 9999).all(),
                f'{label}: invalid MySQL DATETIME')
        result.update(Minimum=str(dates.min()), Maximum=str(dates.max()))
    elif sql_type == 'TEXT' or re.fullmatch(r'(?:VAR)?CHAR\(\d+\)', sql_type):
        length = int(values.str.len().max())
        byte_length = int(values.str.encode('utf-8').str.len().max())
        result.update(Max_Characters=length, Max_UTF8_Bytes=byte_length)
        if sql_type == 'TEXT':
            require(byte_length <= 65535, f'{label}: exceeds TEXT byte capacity')
        else:
            capacity = int(re.search(r'\d+', sql_type).group())
            require(length <= capacity, f'{label}: exceeds {sql_type} character capacity')
            formats = {'CHAR(32)': r'[0-9a-fA-F]{32}', 'CHAR(5)': r'[0-9]{5}',
                       'CHAR(2)': r'[A-Z]{2}'}
            if sql_type in formats:
                require(values.str.fullmatch(formats[sql_type]).all(), f'{label}: invalid identifier/state format')
    else:
        raise ValueError(f'{label}: unhandled SQL type {sql_type}')
    return result


def check_domain_rules(name, frame):
    """Mirror the non-Boolean CHECK rules and key rules in our drafted DDL."""
    def number(col):
        return pd.to_numeric(frame[col], errors='raise')

    if name in {'Category Translation', 'Products'}:
        require(frame['translation_source'].dropna().isin(SOURCES).all(), f'{name}: invalid translation source')
    if name == 'Category Translation':
        require(frame['product_category_name_english'].is_unique, 'English category is not unique')
        require(frame['translation_source'].value_counts().to_dict() == {'olist_original': 71, 'manual_supplement': 2},
                'Unexpected category provenance counts')
    if name in {'Customers', 'Sellers', 'Products'}:
        col = 'category_merge_status' if name == 'Products' else 'geo_merge_status'
        require(frame[col].isin(MERGE_STATUS).all(), f'{name}: invalid merge status')
    if name == 'Geolocation ZIP Lookup':
        total, valid, suspicious = (number(c) for c in ['total_observations', 'valid_observations', 'suspicious_observations'])
        require(((total > 0) & (valid >= 0) & (suspicious >= 0) & (total == valid + suspicious)).all(),
                'ZIP lookup: observation count CHECK failed')
        for col in ['valid_coordinate_percentage', 'state_confidence_percentage',
                    'city_confidence_percentage', 'coordinate_support_percentage']:
            require(number(col).dropna().between(0, 100).all(), f'ZIP lookup: {col} out of range')
    if name == 'Orders':
        require(frame['customer_id'].is_unique, 'Orders.customer_id UNIQUE failed')
    if name == 'Order Items':
        require((number('price') > 0).all() and (number('freight_value') >= 0).all(), 'Order Items: financial CHECK failed')
    if name == 'Payments':
        require((number('payment_value') >= 0).all() and (number('payment_installments') >= 0).all(), 'Payments: financial CHECK failed')
        require((number('payment_sequential') > 0).all(), 'Payments: sequence CHECK failed')
    if name == 'Reviews':
        require(number('review_score').between(1, 5).all(), 'Reviews: score CHECK failed')


def main():
    schema = read_schema()
    profile = []
    parent_keys = {}
    total_rows = 0
    fk_count = 0
    print('MYSQL COMPATIBILITY PREFLIGHT — 10 TABLES')
    print('Schema documentation / metadata: 194 definitions matched')
    for name, filename, rows, cols in TABLES:
        print(f'\nChecking {name}...', flush=True)
        frame = pd.read_csv(DATA / filename, dtype='string', keep_default_na=False,
                            na_values=[''], encoding='utf-8', on_bad_lines='error')
        spec = schema.loc[schema['Dataset'].eq(name)].sort_values('Column_Position')
        require(frame.shape == (rows, cols), f'{name}: unexpected shape {frame.shape}')
        require(frame.columns.tolist() == spec['Column_Name'].tolist(), f'{name}: CSV column mismatch')
        for row in spec.itertuples(index=False):
            label = f'{name}.{row.Column_Name}'
            try:
                stats = profile_column(frame[row.Column_Name], row.MySQL_Type, row.Missing_Values, label)
            except (ValueError, InvalidOperation, OverflowError) as exc:
                raise ValueError(f'{label}: {exc}') from exc
            profile.append({'Dataset': name, 'Column': row.Column_Name,
                            'Pandas_Data_Type': row.Pandas_Data_Type, 'MySQL_Type': row.MySQL_Type,
                            'Proposed_Nullable': bool(row.Missing_Values), **stats})
            money_key = (name, row.Column_Name)
            if money_key in MONEY_TOTALS:
                total = Decimal(stats['Exact_Money_Total'])
                require(total == MONEY_TOTALS[money_key], f'{label}: unexpected exact monetary total {total}')
                print(f'  {row.Column_Name} total: BRL {total:,.2f}')

        # Parent identifiers are retained in sets; complete DataFrames are not.
        if name in KEYS:
            keys = KEYS[name]
            require(not frame[keys].isna().any().any(), f'{name}: NULL in primary key')
            # Canonicalize integer sequence key components for SQL uniqueness.
            key_frame = frame[keys].copy()
            for col in keys:
                if spec.loc[spec['Column_Name'].eq(col), 'MySQL_Type'].iloc[0] == 'INT':
                    key_frame[col] = pd.to_numeric(key_frame[col], errors='raise').astype('int64')
            require(not key_frame.duplicated().any(), f'{name}: duplicate primary key')
            if len(keys) == 1:
                parent_keys[(name, keys[0])] = set(frame[keys[0]])
        for child_col, parent, parent_col, expected_nulls in FKS.get(name, []):
            values = frame[child_col]
            require(int(values.isna().sum()) == expected_nulls, f'{name}.{child_col}: unexpected FK NULLs')
            require(values.dropna().isin(parent_keys[(parent, parent_col)]).all(), f'{name}.{child_col}: orphan FK')
            fk_count += 1
        check_domain_rules(name, frame)
        total_rows += len(frame)
        print(f'  PASS | {len(frame):,} rows | {cols} CSV columns | types, nulls, keys, domain rules')
        del frame
        if name in KEYS:
            del key_frame

    require(len(profile) == 194 and total_rows == 1308108 and fk_count == 10, 'Unexpected final totals')
    report = pd.DataFrame(profile)
    path = REPORTS / 'mysql_compatibility_profile.csv'
    report.to_csv(path, index=False, encoding='utf-8')
    print('\n' + '=' * 65)
    print('MYSQL COMPATIBILITY PREFLIGHT: PASSED')
    print(f'Tables: {len(TABLES)}/10')
    print(f'CSV columns: {len(profile)}/194')
    print(f'Rows: {total_rows:,}')
    print(f'Foreign key relationships: {fk_count}/10')
    print(f'Columns with missing values: {int(report["Proposed_Nullable"].sum())}')
    print('Monetary totals: 3/3 exact matches')
    print('Planned MySQL columns: 195 (including geolocation_id)')
    print(f'Profile saved: {path.relative_to(ROOT)}')
    print('No MySQL database or processed CSV was changed.')


if __name__ == '__main__':
    main()
