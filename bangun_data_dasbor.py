"""Membangun data.json dan produk.json untuk Dasbor Ulasan Tokopedia dari CSV ulasan.

Pemakaian:
    python bangun_data_dasbor.py tokopedia_product_reviews_2025.csv folder_keluaran

Kolom wajib pada CSV: review_date, product_id, product_name, product_category,
product_price, sold_count, shop_id, rating.
Data diagregasi (kategori x bulan x kuintil harga x bintang) agar dasbor ringan dimuat.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

WAJIB = ['review_date', 'product_id', 'product_name', 'product_category',
         'product_price', 'sold_count', 'shop_id', 'rating']


def main(csv_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    raw = pd.read_csv(csv_path)
    hilang = [c for c in WAJIB if c not in raw.columns]
    if hilang:
        sys.exit(f'Kolom wajib tidak ada: {hilang}')

    raw = raw.dropna(subset=['rating', 'review_date', 'product_category']).copy()
    raw['rating'] = raw['rating'].astype(int)
    raw = raw[raw['rating'].between(1, 5)]
    raw['d'] = pd.to_datetime(raw['review_date'], errors='coerce')
    raw = raw.dropna(subset=['d'])
    raw['y'] = raw['d'].dt.year
    raw['m'] = raw['d'].dt.year * 12 + raw['d'].dt.month - 1

    kategori = sorted(raw['product_category'].unique())
    cidx = {c: i for i, c in enumerate(kategori)}
    raw['c'] = raw['product_category'].map(cidx)

    # kuintil harga dari seluruh data; batas disimpan agar label tidak salah
    edges = [float(x) for x in np.quantile(raw['product_price'], [.2, .4, .6, .8])]
    raw['q'] = np.searchsorted(edges, raw['product_price'], side='left')

    def kolom(df, kunci):
        t = df.groupby(kunci + ['rating']).size().unstack('rating', fill_value=0)
        t = t.reindex(columns=[1, 2, 3, 4, 5], fill_value=0).reset_index()
        return t[kunci + [1, 2, 3, 4, 5]].astype(int).values.tolist()

    pr = raw.groupby('product_id').agg(
        name=('product_name', 'first'), c=('c', 'first'), q=('q', 'first'),
        price=('product_price', 'first'), sold=('sold_count', 'first'),
        shop=('shop_id', 'first')).reset_index()
    pidx = {p: i for i, p in enumerate(pr['product_id'])}
    raw['pi'] = raw['product_id'].map(pidx)

    def label(v):
        return f'Rp{v/1000:g} rb'.replace('.', ',')
    kuintil = [f'≤ {label(edges[0])}'] + \
              [f'{label(edges[i])}-{label(edges[i+1])}' for i in range(3)] + \
              [f'> {label(edges[3])}']

    data = {
        'meta': {'sumber': os.path.basename(csv_path), 'baris': int(len(raw)),
                 'tanggal_min': str(raw['d'].min().date()),
                 'tanggal_maks': str(raw['d'].max().date()),
                 'dibuat': str(pd.Timestamp.today().date()),
                 'm_epoch': 'bulan = tahun*12 + (bulan-1)'},
        'kategori': kategori, 'kuintil_harga': kuintil,
        'cube': kolom(raw, ['c', 'm', 'q']),
    }
    produk = {
        'produk': [[int(r.product_id), str(r.name)[:70], int(r.c), int(r.q), int(r.price),
                    int(r.sold), int(r.shop)] for r in pr.itertuples()],
        'produk_tahun': kolom(raw, ['pi', 'y']),
    }
    json.dump(data, open(os.path.join(out_dir, 'data.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    json.dump(produk, open(os.path.join(out_dir, 'produk.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print(f"Selesai: {len(raw):,} ulasan, {len(kategori)} kategori, {len(pr):,} produk, "
          f"data sampai {data['meta']['tanggal_maks']}")


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
