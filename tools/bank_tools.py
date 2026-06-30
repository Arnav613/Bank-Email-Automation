import json
import os
from typing import Annotated
from pydantic import Field
from agent_framework import tool

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# Load once at import time -- fine for a 20-customer mock dataset.
# In production this would be a DB call per request instead.
with open(os.path.join(DATA_DIR, "customers_crm.json")) as f:
    _CRM_DATA = json.load(f)

with open(os.path.join(DATA_DIR, "customers_casa.json")) as f:
    _CASA_DATA = json.load(f)

# Index by account number for O(1) lookup
_CRM_BY_ACCOUNT = {c["account_number"]: c for c in _CRM_DATA}
_CASA_BY_ACCOUNT = {c["account_number"]: c for c in _CASA_DATA}


@tool
def get_crm_record(
    account_number: Annotated[str, Field(description="The bank account number, e.g. 'SB-00412'")]
) -> dict:
    """
    Fetch the CRM record for a customer given their account number.

    Returns customer profile data: name, branch, relationship manager,
    KYC status, linked products, and last logged complaint.
    """
    record = _CRM_BY_ACCOUNT.get(account_number)
    if record is None:
        return {"error": f"No CRM record found for account {account_number}"}
    return record


@tool
def get_casa_statement(
    account_number: Annotated[str, Field(description="The bank account number, e.g. 'SB-00412'")]
) -> dict:
    """
    Fetch the CASA (Current/Savings Account) statement for a customer.

    Returns current balance, average monthly balance, last interest
    credited, charges, and the last 10 transactions.
    """
    record = _CASA_BY_ACCOUNT.get(account_number)
    if record is None:
        return {"error": f"No CASA statement found for account {account_number}"}
    return record


if __name__ == "__main__":
    print("=== CRM Test ===")
    print(json.dumps(get_crm_record.func("SB-00412"), indent=2))

    print("\n=== CASA Test ===")
    print(json.dumps(get_casa_statement.func("SB-00412"), indent=2))

    print("\n=== Error Case Test ===")
    print(get_crm_record.func("SB-99999"))