from emails import create_email_data, insert_exceptions, generate_emails_from_df
from pathlib import Path
import shutil

# set the start and end dates - the code will create an email approval chain for every weekday between these 2 dates
start_date = '2025-01-01'
end_date = '2026-12-31'

# generate a dataframe which contains the email metadata
email_metadata = create_email_data(start_date, end_date)

# insert exceptions into the metadata that will be caught with the test approach
email_metadata_exceptions = insert_exceptions(email_metadata,
                                              n_missing_emails=3,
                                              n_missing_approver_2=5,
                                              n_late_requests=25)

# check whether the data folder already exists and delete if so
dirpath = Path("data")
if dirpath.exists() and dirpath.is_dir(): 
    shutil.rmtree(dirpath)
    print("Data folder and contents deleted!")

# create all the email files from the metadata
generate_emails_from_df(email_metadata_exceptions)