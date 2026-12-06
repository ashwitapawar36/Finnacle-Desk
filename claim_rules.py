"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import datetime
from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Parse expense_date from string to date object
    expense_date = datetime.date.fromisoformat(claim["expense_date"])
    
    # Step 3: Build set of (normalized_vendor, date) pairs for duplicate detection
    def normalize_vendor(vendor):
        """Normalize vendor by lowercasing and collapsing whitespace."""
        return " ".join(vendor.strip().lower().split())
    
    earlier_set = set()
    for ec in earlier_claims:
        norm_vendor = normalize_vendor(ec["vendor"])
        ec_date = datetime.date.fromisoformat(ec["expense_date"])
        earlier_set.add((norm_vendor, ec_date))
    
    # Step 4: Initialize checks list
    checks = []
    
    # Step 5: FIN-001 check — meal limit for grade
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    amount = claim["amount"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}",
            "passed": fin001_passed
        })
    else:
        # No known limit for this grade
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": f"grade {grade or '(empty)'}: no limit found",
            "passed": False
        })
        fin001_passed = False
    
    # Step 6: FIN-003 check — 30-day deadline
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    checks.append({
        "rule_id": "FIN-003",
        "name": "Submission deadline",
        "checked": f"{age_days} days old, limit {max_age_days} days",
        "passed": fin003_passed
    })
    
    # Step 7: FIN-008 check — duplicate detection
    claim_vendor = claim["vendor"]
    norm_claim_vendor = normalize_vendor(claim_vendor)
    
    if norm_claim_vendor:  # Only check if vendor is not empty
        is_duplicate = (norm_claim_vendor, expense_date) in earlier_set
        checks.append({
            "rule_id": "FIN-008",
            "name": "Duplicate claim",
            "checked": f"vendor '{claim_vendor}' on {expense_date}",
            "passed": not is_duplicate
        })
        fin008_passed = not is_duplicate
    else:
        # Empty vendor can't be a duplicate
        checks.append({
            "rule_id": "FIN-008",
            "name": "Duplicate claim",
            "checked": "vendor is empty: cannot determine duplicate",
            "passed": True
        })
        fin008_passed = True
    
    # Step 8: Determine decision and decided_by
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        decision = "manager_review"
        decided_by = ""
    else:
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 9: Return result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
