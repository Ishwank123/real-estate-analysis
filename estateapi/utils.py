def generate_summary(locality: str, df):
    """
    Produce a simple mock summary string. Replace this with an LLM call
    if you want better natural language.
    """
    name = (locality or "the selected area").title()
    if df is None or df.empty:
        return f"No data available for {name}."

    price_avg = None
    years = []
    try:
        if 'price' in df.columns:
            price_avg = df['price'].dropna().mean()
    except Exception:
        price_avg = None
    try:
        if 'year' in df.columns:
            years = sorted(df['year'].dropna().unique().tolist())
    except Exception:
        years = []

    price_part = f"Average price ≈ {price_avg:.2f}. " if price_avg is not None else ""
    years_part = f"Data covers years: {years}. " if years else ""

    return f"{name}: {price_part}{years_part}Trends computed from dataset. (Mock summary.)"
