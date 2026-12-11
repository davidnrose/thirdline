import extract_msg
import re
from email.parser import Parser
from email import policy

import pandas as pd

from src.parsing import extract_chain


# construct a table, into which details of emails will be inserted
columns = [
    "chain_id",
    "sequence",
    "from",
    "sent",
    "to",
    "cc",
    "subject"
    "body",
    "attachment_name"
]
emails = pd.DataFrame(columns=columns)


# can loop this and append to the main dataframe - choose which fields to extract from the text
fields = ["From", "Sent", "To", "Cc", "Subject"]
chain = extract_chain("Re BCB Complaints RCA evaluation with Gen AI .msg", fields)
print(chain)


