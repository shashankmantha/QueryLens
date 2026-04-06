def format_report(plans, analysis):
    lines = []

    lines.append("QueryLens Report")
    lines.append("----------------")

    for plan in plans:
        lines.append(f"Table: {plan['table']}")
        lines.append(f"Access Type: {plan['type']}")
        lines.append(f"Rows Examined: {plan['rows']}")
        lines.append("")

    lines.append("Warnings")
    lines.append("--------")
    for w in analysis["warnings"]:
        lines.append(f"- {w}")

    lines.append("\nSuggestions")
    lines.append("-----------")
    for s in analysis["suggestions"]:
        lines.append(f"- {s}")

    return "\n".join(lines)
