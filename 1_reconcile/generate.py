import pandas as pd
from faker import Faker
import numpy as np
import random
from datetime import date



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

class make: 
    def __init__(self, faker):
        self.faker = faker

    # generate fake companies
    def generate_companies(self, n_companies, start_date, end_date):

        # set variables to create the split of term types and bad debt
        terms_split = float(random.randint(15, 30)) / 100
        bad_debt_split = float(random.randint(8, 14)) /100

        records = []



        # define date range
        start_date = date(2025, 1, 1)
        end_date = date(2025, 7, 31)
        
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
            fake_dates.append(self.faker.date_between(date(2025, 1, 1), date(2025, 7, 31)))
        df.loc[sample, "bad_debt_flag_last_modified"] = fake_dates




        return df
