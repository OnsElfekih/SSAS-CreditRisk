
from services.ssas_connection import execute_mdx

from queries.overview import (
    GLOBAL_KPI_QUERY,
    RISK_BY_AGE_QUERY,
    RISK_BY_DURATION_QUERY,
    RISK_BY_PURPOSE_QUERY,
    RISK_HEATMAP_QUERY,
)

queries = {
    "Global KPIs": GLOBAL_KPI_QUERY,
    "Risk by age": RISK_BY_AGE_QUERY,
    "Risk by duration": RISK_BY_DURATION_QUERY,
    "Risk by purpose": RISK_BY_PURPOSE_QUERY,
    "Risk heatmap": RISK_HEATMAP_QUERY,
}

success = 0

for name, query in queries.items():

    print("\n" + "=" * 70)
    print(name)
    print("=" * 70)

    try:
        df = execute_mdx(query)

        print("Rows:", len(df))
        print("Columns:", len(df.columns))
        print(df.to_string(index=False))

        if df.empty:
            print("FAILED: Empty result")
        else:
            print("SUCCESS")
            success += 1

    except Exception as error:
        print("FAILED:", error)

print("\n" + "=" * 70)
print(f"Validation: {success}/{len(queries)}")
print("=" * 70)
