# estateapi/views.py
"""
RealEstateQueryView
- POST /api/query/
  Body: { "query": "Analyze Wakad", "filename": "optional/full/path/to/real_estate.xlsx" }

Features:
- If query == "__columns__" returns the loaded DataFrame's column names for debugging.
- Accepts optional `filename` to load Excel from a custom path.
- Uses heuristics to detect "price" and "demand" columns when exact names vary.
- Returns JSON: { summary, chart: {year, price, demand}, table }
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from pathlib import Path
from typing import Optional

# Import helpers from your excel_processor & utils modules
# (keep these modules as earlier in the project scaffold)
from .excel_processor import load_excel, filter_by_locality, get_yearly_trends as trends_from_processor
from .utils import generate_summary

# Local path to uploaded assignment PDF (kept as reference; not used by code)
# If you want to expose it somewhere, change accordingly.
ASSIGNMENT_PDF_PATH = "/mnt/data/Sigmavalue Full Stack Developer Assignment 2025.pdf"

# --- Defensive wrapper for trends: falls back to heuristics if the processor returns empty ---
def get_yearly_trends(df):
    """
    Try using trends_from_processor (the robust implementation in excel_processor.py).
    If that returns empty (or missing columns), try a final fallback that builds a
    'year','price','demand' DataFrame using heuristics.
    """
    try:
        agg = trends_from_processor(df)
        # if processor already returned a usable result, normalize and return
        if isinstance(agg, type(df)) and not agg.empty and "year" in agg.columns:
            # ensure columns exist
            if "price" not in agg.columns:
                agg["price"] = 0.0
            if "demand" not in agg.columns:
                agg["demand"] = 0.0
            agg = agg.rename(columns={agg.columns[0]: "year"}) if agg.columns[0].lower() != "year" else agg
            return agg
    except Exception:
        # ignore and fall back
        pass

    # Fallback heuristic (last resort)
    cols = [c.lower() for c in df.columns.tolist()]
    # find year col
    year_col = None
    for c in df.columns:
        if str(c).lower() == "year":
            year_col = c
            break
    if year_col is None:
        # try to find numeric column that looks like year
        numeric_cols = df.select_dtypes(include="number").columns.tolist()
        for c in numeric_cols:
            if 1900 < int(df[c].dropna().astype(int).median()) < 2100:
                year_col = c
                break
    if year_col is None:
        return df.head(0)  # empty DataFrame

    # heuristics for price/demand
    price_candidates = [c for c in df.columns if any(k in c.lower() for k in ("price", "rate", "value", "weighted"))]
    demand_candidates = [c for c in df.columns if any(k in c.lower() for k in ("sold", "sales", "units", "total", "demand"))]

    price_col = price_candidates[0] if price_candidates else None
    demand_col = demand_candidates[0] if demand_candidates else None

    # fallback to numeric columns excluding year
    numeric_cols = [c for c in df.select_dtypes(include="number").columns.tolist() if c != year_col]
    if price_col is None and numeric_cols:
        price_col = numeric_cols[0]
    if demand_col is None and len(numeric_cols) > 1:
        demand_col = numeric_cols[1] if numeric_cols[0] == price_col else numeric_cols[0]
    if demand_col is None and price_col is not None:
        demand_col = price_col  # both same if nothing else found

    agg_dict = {}
    if price_col is not None:
        agg_dict["price"] = (price_col, "mean")
    if demand_col is not None:
        agg_dict["demand"] = (demand_col, "mean")

    if not agg_dict:
        return df.head(0)

    agg = df.groupby(year_col).agg(**agg_dict).reset_index().rename(columns={year_col: "year"})
    # make sure numeric
    if "price" in agg.columns:
        try:
            agg["price"] = agg["price"].astype(float)
        except Exception:
            pass
    if "demand" in agg.columns:
        try:
            agg["demand"] = agg["demand"].astype(float)
        except Exception:
            pass

    if "price" not in agg.columns:
        agg["price"] = 0.0
    if "demand" not in agg.columns:
        agg["demand"] = 0.0

    return agg.sort_values("year")


class RealEstateQueryView(APIView):
    """
    POST /api/query/
    Body example:
    {
        "query": "Analyze Wakad",
        "filename": "C:\\path\\to\\real_estate.xlsx"   # optional
    }

    Special debug command:
    { "query": "__columns__" } -> returns the DataFrame column names loaded from Excel
    """

    def post(self, request):
        user_query = (request.data.get("query") or "").strip()
        filename = request.data.get("filename")  # optional: full path to an Excel file

        # Load Excel
        try:
            if filename:
                # allow passing a custom path (useful for testing)
                df = load_excel(filename)
            else:
                df = load_excel()  # default behavior: load real_estate.xlsx from project root
        except Exception as exc:
            return Response({"error": f"Failed to load Excel: {str(exc)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        # Debug helper: return column names when requested
        if user_query.lower() == "__columns__":
            return Response({"columns": df.columns.tolist()}, status=status.HTTP_200_OK)

        # crude extraction of locality from the query (keeps simple)
        text = user_query.lower()
        locality = ""
        tokens = ["analyze", "analysis of", "give me analysis of", "show", "show for", "compare"]
        for token in tokens:
            if token in text:
                locality = text.split(token)[-1].strip()
                break
        if not locality:
            parts = text.split()
            locality = parts[-1] if parts else ""

        locality = locality.strip().strip(".,?")

        # Filter by locality
        filtered = filter_by_locality(df, locality)

        # Get yearly trends (robust)
        try:
            trends_df = get_yearly_trends(filtered)
        except Exception as e:
            # As a last-ditch effort, return an informative error
            return Response({"error": f"Failed to compute trends: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        # Build chart JSON
        chart = {
            "year": trends_df["year"].tolist() if not trends_df.empty else [],
            "price": trends_df["price"].round(2).fillna(0).tolist() if not trends_df.empty else [],
            "demand": trends_df["demand"].round(2).fillna(0).tolist() if not trends_df.empty else []
        }

        # Build table
        table = filtered.to_dict(orient="records")

        # Generate summary (mock or call to LLM)
        summary = generate_summary(locality, filtered)

        return Response({
            "summary": summary,
            "chart": chart,
            "table": table
        }, status=status.HTTP_200_OK)
