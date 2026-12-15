import pandas as pd
import faker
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

class make_data: 

    def __init__(self, faker):
        self.faker = faker

    # generate fake companies
    def generate_companies(self, n_companies, start_date, end_date):

        # define date range
        start_date = date(2025, 1, 1)
        end_date = date(2025, 7, 31)
        
        for _ in range(n_companies):
            record = {
                "unique_id": fake.uuid4(),
                "org_id": fake.company(),
                # INCLUDE REGION
                "payment_terms_code": random.choices([1, 2], weights=[terms_split, 1 - terms_split])[0],
                "bad_debt_flag": random.choices([1, 0], weights=[bad_debt_split, 1 - bad_debt_split])[0]
            }
            records.append(record)

        # compile into dataframe
        df = pd.DataFrame(records)
        return df