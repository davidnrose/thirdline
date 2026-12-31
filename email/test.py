from emails_2 import create_email_metadata
import pandas as pd
import numpy as np


pd.set_option("display.max_columns", None)

start_date = '2026-01-01'
end_date = '2026-12-31'

# load users file
users = pd.read_csv("users.csv")


dates = create_email_metadata(start_date, end_date, users)
print(dates)