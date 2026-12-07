
import math
import pandas as pd

from pathlib import Path
from explain import load_context, practice_explanation

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"

TOLERANCE = 0.000001

results = []


def check(product_id, name, condition):

    results.append({
        "product_id": product_id,
        "validation": name,
        "status": "PASS" if condition else "FAIL"
    })


def close(a, b):

    return math.isclose(
        a, b,
        rel_tol=0,
        abs_tol=TOLERANCE
    )


products = pd.read_csv(
    OUTPUT_DIR / "product_cost_decomposition.csv",
    dtype={"product_id": str}
)

print("=" * 65)
print("RANDICOR EPIC - EXPLANATION VALIDATION")
print("=" * 65)

for _, product in products.iterrows():

    product_id = product["product_id"]

    context = load_context(product_id)
    explanation = practice_explanation(context)

    summary = context["cost_summary"]
    evidence = context["evidence_summary"]
    components = context["components"]

    start = len(results)

    # 1. Historical cost

    check(
        product_id,
        "Historical cost accuracy",
        close(
            summary["historical_total_myr"],
            product["old_total_myr"]
        )
    )

    # 2. Current cost

    check(
        product_id,
        "Current cost accuracy",
        close(
            summary["current_total_myr"],
            product["current_total_myr"]
        )
    )

    # 3. Net cost change

    check(
        product_id,
        "Net cost change accuracy",
        close(
            summary["total_cost_change_myr"],
            summary["current_total_myr"]
            - summary["historical_total_myr"]
        )
    )

    # 4. Percentage change

    expected_pct = (
        summary["total_cost_change_myr"]
        / summary["historical_total_myr"]
        * 100
    )

    check(
        product_id,
        "Percentage change accuracy",
        close(
            summary["cost_change_pct"],
            expected_pct
        )
    )

    # 5. Cost decomposition reconciliation

    reconstructed = (
        summary["supplier_price_effect_myr"]
        + summary["fx_effect_myr"]
        + summary["supplier_mix_effect_myr"]
        + summary["precision_residual_myr"]
    )

    check(
        product_id,
        "Cost decomposition reconciliation",
        close(
            reconstructed,
            summary["total_cost_change_myr"]
        )
    )

    # 6. Component coverage

    check(
        product_id,
        "Component coverage",
        len(components)
        == int(product["component_count"])
    )

    # 7. Component cost reconciliation

    check(
        product_id,
        "Component cost reconciliation",
        close(
            sum(
                c["cost_change_myr"]
                for c in components
            ),
            summary["total_cost_change_myr"]
        )
    )

    # 8. Supplier record coverage

    suppliers = [
        supplier
        for component in components
        for supplier in component["suppliers"]
    ]

    check(
        product_id,
        "Supplier record coverage",
        len(suppliers)
        == evidence["total_supplier_records"]
    )

    # 9. Weighted supplier contributions

    check(
        product_id,
        "Weighted supplier contributions",
        close(
            sum(
                s["weighted_price_effect_myr"]
                for s in suppliers
            ),
            summary["supplier_price_effect_myr"]
        )
        and close(
            sum(
                s["weighted_fx_effect_myr"]
                for s in suppliers
            ),
            summary["fx_effect_myr"]
        )
    )

    # 10. Evidence coverage

    changed = [
        s for s in suppliers
        if s["evidence_status"] != "NO_PRICE_CHANGE"
    ]

    usable = [
        s for s in changed
        if s["supplier_reported_reason"]
        and s["evidence_confidence"] in [
            "HIGH", "MEDIUM"
        ]
    ]

    coverage = (
        round(len(usable) / len(changed) * 100, 2)
        if changed else 0
    )

    check(
        product_id,
        "Evidence coverage accuracy",
        len(changed)
        == evidence["supplier_price_changes"]
        and len(usable)
        == evidence["usable_reasons"]
        and close(
            coverage,
            evidence["usable_reason_coverage_pct"]
        )
    )

    # 11. Unsupported reason exclusion

    check(
        product_id,
        "Unsupported reason exclusion",
        all(
            not s["supplier_reported_reason"]
            for s in suppliers
            if s["evidence_confidence"] not in [
                "HIGH", "MEDIUM"
            ]
        )
    )

    # 12. Evidence traceability

    check(
        product_id,
        "Evidence source traceability",
        all(
            s["evidence_source"]["file"]
            and s["evidence_source"]["sheet"]
            and s["evidence_source"]["row"]
            for s in usable
        )
    )

    # 13. Explanation structure

    sections = [
        "1. EXECUTIVE SUMMARY",
        "2. COST CHANGE BREAKDOWN",
        "3. TOP FIVE COMPONENT COST DRIVERS",
        "4. SUPPLIER-REPORTED EXPLANATIONS",
        "5. EVIDENCE LIMITATIONS",
        "6. RECOMMENDED PROCUREMENT ACTIONS"
    ]

    check(
        product_id,
        "Explanation structure",
        all(
            section in explanation
            for section in sections
        )
    )

    # 14. Report numerical accuracy

    expected_values = [
        f"Historical cost: RM "
        f"{summary['historical_total_myr']:.4f}",

        f"Current cost: RM "
        f"{summary['current_total_myr']:.4f}",

        f"Cost change: RM "
        f"{summary['total_cost_change_myr']:+.4f}",

        f"Percentage change: "
        f"{summary['cost_change_pct']:+.2f}%",

        f"Supplier price effect: RM "
        f"{summary['supplier_price_effect_myr']:+.4f}",

        f"Exchange rate effect: RM "
        f"{summary['fx_effect_myr']:+.4f}",

        f"Precision residual: RM "
        f"{summary['precision_residual_myr']:+.4f}"
    ]

    check(
        product_id,
        "Report numerical accuracy",
        all(
            value in explanation
            for value in expected_values
        )
    )

    # 15. Top five component ranking

    top_five = sorted(
        components,
        key=lambda c: abs(c["cost_change_myr"]),
        reverse=True
    )[:5]

    ranking_section = explanation.split(
        "3. TOP FIVE COMPONENT COST DRIVERS"
    )[1].split(
        "4. SUPPLIER-REPORTED EXPLANATIONS"
    )[0]

    actual_ids = [
        line.strip().split(": ", 1)[1]
        for line in ranking_section.splitlines()
        if line.strip().startswith("Material: ")
    ]

    expected_ids = [
        c["component_id"] for c in top_five
    ]

    check(
        product_id,
        "Top five component ranking",
        actual_ids == expected_ids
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


report = pd.DataFrame(results)

report.to_csv(
    OUTPUT_DIR / "explanation_validation.csv",
    index=False
)

passed = report["status"].eq("PASS").sum()
failed = report["status"].eq("FAIL").sum()

print("\n--- VALIDATION SUMMARY ---")
print(f"Products tested: {len(products)}")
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

print("\n[OK] explanation_validation.csv generated.")
print("=" * 65)

if failed:
    raise SystemExit(1)
