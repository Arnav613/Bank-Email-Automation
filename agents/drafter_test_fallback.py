import os
import sys
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from tools.bank_tools import get_crm_record, get_casa_statement
from agents.drafter import draft_response

# Simulate an email where account number is wrong/missing
fake_email = """
Hi, can you tell me my account balance? I don't have my account number handy.
- Someone
"""

# .func(...) unwraps the underlying plain function from the @tool-wrapped FunctionTool
crm = get_crm_record.func("SB-99999")
casa = get_casa_statement.func("SB-99999")

reply = draft_response(fake_email, "balance_enquiry", crm, casa)
print(reply)