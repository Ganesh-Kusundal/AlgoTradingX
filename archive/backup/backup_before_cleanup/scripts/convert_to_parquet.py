#!/usr/bin/python3
# -*- coding: utf-8 -*-
# scripts/convert_to_parquet.py

import os
from pathlib import Path
import pandas as pd

data_dir = Path('data')
parquet_dir = Path('data/parquet')
parquet_dir.mkdir(exist_ok=True)

for csv_file in data_dir.glob('*_minute.csv'):
    df = pd.read_csv(csv_file)
    # Standardize columns if needed
    if 'date' in df.columns:
        df = df.rename(columns={'date': 'datetime'})
    df['datetime'] = pd.to_datetime(df['datetime'])
    parquet_file = parquet_dir / csv_file.with_suffix('.parquet').name
    df.to_parquet(parquet_file, index=False)
    print(f"Converted {csv_file.name} to {parquet_file.name}")