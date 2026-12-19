def transform(df):
    """T: clean the data, then total the sales per city."""
    df = df.drop_duplicates().copy()   # copy(): this function works on its own table
    df["produk"] = df["produk"].fillna("Lainnya")
    df["kota"] = df["kota"].str.strip().str.title()
    df["total"] = df["jumlah"] * df["harga"]
    return df.groupby("kota")["total"].sum()
