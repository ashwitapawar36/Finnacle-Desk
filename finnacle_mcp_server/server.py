"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """No inputs: the model cannot name an employee."""
    pass


def _read_expense_claims() -> list[dict]:
    """Read all expense claims from data/expense_claims.csv.
    
    Returns a list of dictionaries, one per claim, with all CSV columns.
    Raises an error if the file is missing or malformed.
    """
    import csv
    from pathlib import Path
    
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    try:
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return list(reader)
    except FileNotFoundError:
        logger.error("expense_claims.csv not found at %s", csv_path)
        raise
    except Exception as e:
        logger.error("Error reading expense_claims.csv: %s", e)
        raise


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Takes no input. Returns a JSON list of expense claims for the calling employee,
    ordered newest first by submission date. Each claim has these fields:
    - claim_id: the claim identifier (e.g. EXP-0033)
    - employee_id: who filed the claim (e.g. E017)
    - expense_date: when the expense occurred, YYYY-MM-DD format
    - vendor: where the money was spent
    - category: expense type (meal, local_conveyance, client_entertainment, etc.)
    - amount: cost in rupees, as a number
    - status: approved, pending, or rejected
    - submitted_on: when the claim was filed, YYYY-MM-DD format
    
    Returns an empty list [] if the employee has no claims.
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    if asker_id is None:
        raise ValueError("No asker specified")
    
    # Read all claims and filter to only this employee's claims
    all_claims = _read_expense_claims()
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Sort newest first: by submitted_on descending, then expense_date descending
    # Convert dates to tuples for sorting, then negate for descending order
    def sort_key(claim):
        # Parse dates as strings in YYYY-MM-DD format, which sort correctly
        return (claim["submitted_on"], claim["expense_date"])
    
    my_claims.sort(key=sort_key, reverse=True)
    
    # Return as JSON
    return json.dumps(my_claims, ensure_ascii=False)
