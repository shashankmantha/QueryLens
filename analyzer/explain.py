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