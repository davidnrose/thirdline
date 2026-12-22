import pandas as pd
from faker import Faker
import numpy as np
import random
from datetime import date, datetime
from dateutil.relativedelta import relativedelta



config = {
    "start_date": date(2025, 1, 1),
    "end_date": date(2025, 7, 1),
    "n_customers": 2_000,
    "terms": 0.27,
    "bad_debt": 0.1, 
}


# functions
# generate customer
# generate transactions

class Data: 
    def __init__(self, faker):
        self.faker = faker

    # generate fake companies
    def generate_companies(self, n_companies, start_date, end_date):

        # set variables to create the split of term types and bad debt
        terms_split = float(random.randint(15, 30)) / 100
        bad_debt_split = float(random.randint(8, 14)) /100

        records = []

        # format string dates to dates
        start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_date, "%Y-%m-%d").date()
        self.start_date = start_date
        self.end_date = end_date
        
        for _ in range(n_companies):
            record = {
                "unique_id": self.faker.uuid4(),
                "org_id": self.faker.company(),
                # INCLUDE REGION
                "payment_terms_code": random.choices([1, 2], weights=[terms_split, 1 - terms_split])[0],
                "bad_debt_flag": random.choices([1, 0], weights=[bad_debt_split, 1 - bad_debt_split])[0]
            }
            records.append(record)

        # compile into dataframe
        df = pd.DataFrame(records)

        # add date on which the bad debt flag was last modified
        df["bad_debt_last_modified"] = np.where(df["bad_debt_flag"] == 1, self.faker.date_between(start_date, end_date), np.nan)

        # add last modified date to a subset of those which do not currently have a last modified date
        sample = df.query("bad_debt_flag == 0").sample(frac=0.1, random_state=42).index
        fake_dates = []

        for _ in sample:
            fake_dates.append(self.faker.date_between(start_date, end_date))
        df.loc[sample, "bad_debt_flag_last_modified"] = fake_dates

        self.companies = df
        self.start_date = start_date
        self.end_date = end_date

        return df
    



    # based on the generated companies, create fake transactions
    def generate_transactions(self, max_txns_per_company=50):

        company_ids = self.companies.org_id

        transaction_records = []
        
        # define date range
        start_date = self.start_date - relativedelta(years=1)
        end_date = self.end_date

        for company_id in company_ids:
            # Determine how many transactions this specific company will have
            num_txns = random.randint(1, max_txns_per_company)

            rand_ = random.randint(1, 100)
            if rand_ <= 75:
                is_approved = True
            else: 
                is_approved = False
            
            for _ in range(num_txns):
                transaction = {
                    "txn_id": self.faker.uuid4(),
                    "org_id": company_id,  # Linking field
                    "txn_dt": self.faker.date_between(start_date=start_date, end_date=end_date),
                    "txn_am": round(random.uniform(10.0, 5000.0), 2),
                    "is_approved": is_approved
                }
                transaction_records.append(transaction)

        df = pd.DataFrame(transaction_records)

        # approve all transactions with payment code 1
        df = df.merge(self.companies[["org_id", "payment_terms_code"]].drop_duplicates(), on="org_id", how="inner")
        df["is_approved"] = np.where(
            df["payment_terms_code"] == 1, 1, df["is_approved"]
        )
        df = df.drop(columns="payment_terms_code")

        self.transactions = df

        return df
