from make_data import Data
from faker import Faker

fake = Faker()
data = Data(fake)


# generate companies
df_companies = data.generate_companies(n_companies=2675, start_date="2025-07-31", end_date="2026-06-30")

# generate transactions
df_transactions = data.generate_transactions()

