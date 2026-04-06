# main.py
import argparse
from analyzer.db import run_explain
from analyzer.explain import parse_explain
from analyzer.rules import analyze_plan
from analyzer.formatter import format_report


def validate_query(query: str):
    if not query or not query.strip().lower().startswith("select"):
        raise ValueError("Only non-empty SELECT queries are allowed.")


def main():
    parser = argparse.ArgumentParser(description="QueryLens - MySQL Query Analyzer")
    parser.add_argument("--query", type=str, help="SQL query to analyze")

    args = parser.parse_args()

    query = args.query
    validate_query(query)

    raw_rows = run_explain(query)
    plans = parse_explain(raw_rows)

    analysis = analyze_plan(plans)
    report = format_report(plans, analysis)

    print(report)


if __name__ == "__main__":
    main()


# analyzer/db.py
import mysql.connector


def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="password",
        database="querylens"
    )


def run_explain(query: str):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("EXPLAIN " + query)
    rows = cursor.fetchall()

    conn.close()
    return rows


# analyzer/explain.py

def parse_explain(rows):
    plans = []

    for row in rows:
        plan = {
            "table": row[2],
            "type": row[3],
            "possible_keys": row[4],
            "key": row[5],
            "rows": row[6],
            "extra": row[7] if len(row) > 7 else ""
        }
        plans.append(plan)

    return plans


# analyzer/rules.py

def analyze_plan(plans):
    warnings = []
    suggestions = []

    for plan in plans:
        # Rule 1: Full table scan
        if plan["type"] == "ALL":
            warnings.append("Full table scan detected")
            suggestions.append("Consider adding an index on WHERE columns")

        # Rule 2: No index used
        if plan["key"] is None:
            warnings.append("No index used")
            suggestions.append("Check if relevant columns are indexed")

        # Rule 3: Large row scan
        if plan["rows"] and plan["rows"] > 1000:
            warnings.append("Large number of rows scanned")
            suggestions.append("Add filters or indexes to reduce scanned rows")

        # Rule 4: Filesort
        if plan["extra"] and "Using filesort" in plan["extra"]:
            warnings.append("Filesort operation detected")
            suggestions.append("Consider indexing ORDER BY columns")

        # Rule 5: Temporary table
        if plan["extra"] and "Using temporary" in plan["extra"]:
            warnings.append("Temporary table used")
            suggestions.append("Review GROUP BY or DISTINCT usage")

        # Rule 6: Index not selected
        if plan["possible_keys"] and plan["key"] is None:
            warnings.append("Index available but not used")
            suggestions.append("Investigate query structure or selectivity")

    return {
        "warnings": list(set(warnings)),
        "suggestions": list(set(suggestions))
    }


# analyzer/formatter.py

def format_report(plans, analysis):
    lines = []

    lines.append("QueryLens Report")
    lines.append("----------------\n")

    for plan in plans:
        lines.append(f"Table: {plan['table']}")
        lines.append(f"Access Type: {plan['type']}")
        lines.append(f"Rows Examined: {plan['rows']}\n")

    lines.append("Warnings")
    lines.append("--------")
    for w in analysis["warnings"]:
        lines.append(f"- {w}")

    lines.append("\nSuggestions")
    lines.append("-----------")
    for s in analysis["suggestions"]:
        lines.append(f"- {s}")

    return "\n".join(lines)
