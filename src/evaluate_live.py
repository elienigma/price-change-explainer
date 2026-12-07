
import re
import math
import pandas as pd

from pathlib import Path
from explain import load_context

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"
REPORT_DIR = OUTPUT_DIR / "explanations"

results = []


def check(product_id, name, condition):

    results.append({
        "product_id": product_id,
        "validation": name,
        "status": "PASS" if condition else "FAIL"
    })


def contains_number(text, expected, tolerance):

    numbers = re.findall(
        r"[-+]?\d[\d,]*(?:\.\d+)?",
        text
    )

    for value in numbers:

        try:

            actual = float(
                value.replace(",", "")
            )

            if math.isclose(
                actual,
                expected,
                rel_tol=0,
                abs_tol=tolerance
            ):
                return True

        except ValueError:
            continue

    return False


def get_section(text, start, end=None):

    pattern = (
        rf"(?im)^\s*#*\s*{start}\.\s+"
    )

    match = re.search(pattern, text)

    if not match:
        return ""

    remaining = text[match.end():]

    if end is not None:

        end_pattern = (
            rf"(?im)^\s*#*\s*{end}\.\s+"
        )

        end_match = re.search(
            end_pattern, remaining
        )

        if end_match:
            return remaining[:end_match.start()]

    return remaining


def evaluate_report(path):

    product_id = path.stem.split("_")[0]

    context = load_context(product_id)

    summary = context["cost_summary"]
    evidence = context["evidence_summary"]

    text = path.read_text(
        encoding="utf-8"
    )

    executive = get_section(text, 1, 2)
    breakdown = get_section(text, 2, 3)
    drivers = get_section(text, 3, 4)
    reasons = get_section(text, 4, 5)
    limitations = get_section(text, 5, 6)
    recommendations = get_section(text, 6)

    start = len(results)

    # 1. Product identification

    check(
        product_id,
        "Product identification",
        context["product_name"].lower()
        in executive.lower()
    )

    # 2. Historical cost

    check(
        product_id,
        "Historical cost present",
        contains_number(
            executive,
            summary["historical_total_myr"],
            0.00005
        )
    )

    # 3. Current cost

    check(
        product_id,
        "Current cost present",
        contains_number(
            executive,
            summary["current_total_myr"],
            0.00005
        )
    )

    # 4. Net cost change

    check(
        product_id,
        "Net cost change present",
        contains_number(
            executive,
            summary["total_cost_change_myr"],
            0.00005
        )
    )

    # 5. Percentage change

    check(
        product_id,
        "Percentage change present",
        contains_number(
            executive,
            summary["cost_change_pct"],
            0.0051
        )
    )

    # 6. Supplier price effect

    check(
        product_id,
        "Supplier price effect present",
        contains_number(
            breakdown,
            summary["supplier_price_effect_myr"],
            0.00005
        )
    )

    # 7. FX effect

    check(
        product_id,
        "FX effect present",
        contains_number(
            breakdown,
            summary["fx_effect_myr"],
            0.00005
        )
    )

    # 8. Precision residual

    check(
        product_id,
        "Precision residual present",
        contains_number(
            breakdown,
            summary["precision_residual_myr"],
            0.00005
        )
    )

    # 9. Supplier mix effect

    check(
        product_id,
        "Supplier mix effect present",
        contains_number(
            breakdown,
            summary["supplier_mix_effect_myr"],
            0.00005
        )
    )

    # 10. Evidence coverage

    check(
        product_id,
        "Evidence coverage present",
        contains_number(
            limitations,
            evidence["usable_reason_coverage_pct"],
            0.0051
        )
    )

    # 11. Usable reasons

    check(
        product_id,
        "Usable reason count present",
        contains_number(
            limitations,
            evidence["usable_reasons"],
            0
        )
    )

    # 12. Unsupported records

    check(
        product_id,
        "Unsupported record count present",
        contains_number(
            limitations,
            evidence["unsupported_records"],
            0
        )
    )

    # 13. Top five component names

    top_five = sorted(
        context["components"],
        key=lambda c: abs(c["cost_change_myr"]),
        reverse=True
    )[:5]

    component_aliases = {
        "100004": ["PC Transparent Lid"]
    }

    check(
        product_id,
        "Top five component names present",
        all(
            any(
                name.lower() in drivers.lower()
                for name in (
                    [c["description"]]
                    + component_aliases.get(
                        c["component_id"], []
                    )
                )
            )
            for c in top_five
        )
    )

    # 14. Top five component cost changes

    check(
        product_id,
        "Top five cost changes present",
        all(
            contains_number(
                drivers,
                c["cost_change_myr"],
                0.00005
            )
            for c in top_five
        )
    )

    # 15. Report structure

    check(
        product_id,
        "Six required sections present",
        all([
            executive,
            breakdown,
            drivers,
            reasons,
            limitations,
            recommendations
        ])
    )

    # 16. Evidence source filenames

    suppliers = [
        supplier
        for component in context["components"]
        for supplier in component["suppliers"]
    ]

    known_files = {
        s["evidence_source"]["file"].lower()
        for s in suppliers
        if s["evidence_source"]["file"]
    }

    cited_files = set(
        name.lower()
        for name in re.findall(
            r"PriceList_[A-Za-z0-9_.-]+\.xlsx",
            text,
            flags=re.IGNORECASE
        )
    )

    check(
        product_id,
        "Cited evidence filenames recognized",
        bool(cited_files)
        and cited_files.issubset(known_files)
    )

    # 17. Evidence uncertainty disclosure

    check(
        product_id,
        "Evidence uncertainty disclosed",
        "supplier" in reasons.lower()
        and any(
            phrase in reasons.lower()
            for phrase in [
                "not proven",
                "not verified causes",
                "not independently",
                "not established"
            ]
        )
    )

    # 18. Price mismatch disclosure

    mismatch_exists = any(
        s["evidence_status"] == "PRICE_MISMATCH"
        for s in suppliers
    )

    check(
        product_id,
        "Price mismatch disclosed when applicable",
        not mismatch_exists
        or "mismatch" in text.lower()
    )

    product_results = results[start:]

    passed = sum(
        r["status"] == "PASS"
        for r in product_results
    )

    print(
        f"{product_id} | "
        f"{context['product_name']} | "
        f"{passed}/{len(product_results)} passed"
    )


print("=" * 65)
print("RANDICOR EPIC - LIVE AI EVALUATION")
print("=" * 65)

reports = sorted(
    REPORT_DIR.glob("*_openai.txt")
)

if not reports:

    raise RuntimeError(
        "No live AI reports found."
    )

for path in reports:

    evaluate_report(path)

report = pd.DataFrame(results)

report.to_csv(
    OUTPUT_DIR / "live_ai_evaluation.csv",
    index=False
)

passed = report["status"].eq("PASS").sum()
failed = report["status"].eq("FAIL").sum()

print("\n--- EVALUATION SUMMARY ---")
print(f"Live reports tested: {len(reports)}")
print(f"Total checks: {len(report)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

print(
    f"Pass rate: "
    f"{passed / len(report) * 100:.2f}%"
)

if failed:

    print("\n--- FAILED CHECKS ---")

    print(
        report[
            report["status"] == "FAIL"
        ].to_string(index=False)
    )

print("\n[OK] live_ai_evaluation.csv generated.")
print("=" * 65)

if failed:
    raise SystemExit(1)
