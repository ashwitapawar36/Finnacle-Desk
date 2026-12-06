"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern: E or e, followed by exactly three digits
STAFF_ID_PATTERN = re.compile(r"[Ee]\d{3}")


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    # Convert to uppercase for case-insensitive comparison
    found_ids_upper = [id.upper() for id in found_ids]
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is different from the asker's
    for found_id in found_ids_upper:
        if found_id != asker_id_upper:
            return {
                "title": "Access denied",
                "reason": f"You can only view your own expense claims and data. The request mentions {found_id}, which is not your employee ID.",
            }
    
    # No other employee's ID found
    return None
