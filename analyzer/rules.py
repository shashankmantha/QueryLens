def analyze_plan(plans):
    warnings = []
    suggestions = []

    for plan in plans:
        if plan["type"] == "ALL":
            warnings.append("Full table scan detected")
            suggestions.append("Consider adding an index")

        if plan["key"] is None:
            warnings.append("No index used")
            suggestions.append("Check indexed columns")

    return {
        "warnings": warnings,
        "suggestions": suggestions
    }