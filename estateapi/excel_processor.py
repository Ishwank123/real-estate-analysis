import pandas as pd

def _find_column_by_keywords(cols, keywords):
    cols_lower = [c.lower() for c in cols]
    for kw in keywords:
        for i, c in enumerate(cols_lower):
            if kw in c:
                return cols[i]  # return original-cased col name
    return None

def get_yearly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """
    Robustly attempt to detect price and demand columns and return grouped means by year.
    """
    cols = df.columns.tolist()
    if "year" not in [c.lower() for c in cols]:
        return pd.DataFrame()

    # Keyword heuristics (order matters)
    price_keywords = ["price", "rate", "avg", "weighted average rate", "most prevailing rate", "value"]
    demand_keywords = ["demand", "sold", "sales", "units", "total units", "total sold", "total_sales", "total sold - igr"]

    # find candidate columns
    price_col = _find_column_by_keywords(cols, price_keywords)
    demand_col = _find_column_by_keywords(cols, demand_keywords)

    # If heuristics failed, pick first numeric columns (excluding year)
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    # exclude 'year' if it is numeric
    numeric_cols_no_year = [c for c in numeric_cols if str(c).lower() != "year"]

    if price_col is None and numeric_cols_no_year:
        # choose the numeric column with 'rate' or similar if present, else first numeric
        price_candidates = [c for c in numeric_cols_no_year if "rate" in c.lower() or "price" in c.lower() or "rate" in c.lower()]
        price_col = price_candidates[0] if price_candidates else numeric_cols_no_year[0]

    if demand_col is None:
        # prefer columns that sound like counts
        demand_candidates = [c for c in numeric_cols_no_year if any(k in c.lower() for k in ["sold", "units", "total", "sales"])]
        demand_col = demand_candidates[0] if demand_candidates else (numeric_cols_no_year[1] if len(numeric_cols_no_year) > 1 else numeric_cols_no_year[0] if numeric_cols_no_year else None)

    # If still None, return empty trends
    if price_col is None and demand_col is None:
        return pd.DataFrame()

    # build agg dict dynamically
    agg_dict = {}
    if price_col is not None:
        agg_dict["price"] = (price_col, "mean")
    if demand_col is not None:
        agg_dict["demand"] = (demand_col, "mean")

    # group by year using the actual year column name (case-insensitive match)
    year_col = None
    for c in cols:
        if str(c).lower() == "year":
            year_col = c
            break

    if year_col is None:
        return pd.DataFrame()

    agg = df.groupby(year_col).agg(**agg_dict).reset_index()

    # standardize names to 'year','price','demand'
    agg = agg.rename(columns={year_col: "year"})
    if "price" in agg.columns and agg["price"].dtype != float:
        try:
            agg["price"] = agg["price"].astype(float)
        except Exception:
            pass
    if "demand" in agg.columns and agg["demand"].dtype != float:
        try:
            agg["demand"] = agg["demand"].astype(float)
        except Exception:
            pass

    agg = agg.sort_values("year")
    # ensure price/demand columns exist
    if "price" not in agg.columns:
        agg["price"] = 0.0
    if "demand" not in agg.columns:
        agg["demand"] = 0.0

    return agg
