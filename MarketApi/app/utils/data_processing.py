import pandas as pd

df_market = pd.read_csv("data/dataset.csv")
df_market["month"] = pd.to_datetime(df_market["month"])

df_market["year"] = df_market["month"].dt.year
df_market["month_num"] = df_market["month"].dt.month
df_market["month_str"] = df_market["month"].dt.strftime("%Y-%m")

def get_trends(level="yearly", year=None, categories=None):
    df = df_market

    if year:
        df = df[df["year"] == int(year)]

    if categories:
        df = df[df["product_category"].isin(categories)]

    if level == "yearly":
        grouped = (
            df.groupby(["year", "product_category"])["revenue"]
            .sum()
            .unstack(fill_value=0)
            .reset_index()
        )

    elif level == "monthly":
        grouped = (
            df.groupby(["month_str", "product_category"])["revenue"]
            .sum()
            .unstack(fill_value=0)
            .reset_index()
        )

    return grouped.to_dict(orient="records")