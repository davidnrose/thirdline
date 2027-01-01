from emails_2 import create_email_metadata, create_email_chain_dict, create_email_object
import pandas as pd
import numpy as np


pd.set_option("display.max_columns", None)

start_date = '2026-01-01'
end_date = '2026-12-31'

# load users file
users = pd.read_csv("users.csv")

# implement functions
metadata = create_email_metadata(start_date, end_date, users)
chains = create_email_chain_dict(metadata)



email_obj = create_email_object(chains[0])
print(email_obj)