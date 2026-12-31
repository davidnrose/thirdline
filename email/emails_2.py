import pandas as pd
import numpy as np
import random
from zoneinfo import ZoneInfo
from datetime import timedelta, time



# felper fuction to generate all the weekdays, for which we then create the email metadata
def generate_weekdays(start_date, end_date):
    dates = pd.date_range(start=start_date, end=end_date, freq="B").date.tolist()

    date_times = []
    for date in dates:
        start = pd.Timestamp.combine(date, time(8, 3, 0))
        end = pd.Timestamp.combine(date, time(10, 0, 0))
        seconds = random.uniform(0, (end - start).total_seconds())
        date_time = start + timedelta(seconds=seconds)
        date_time = date_time.replace(tzinfo=ZoneInfo("Europe/London"))
        date_times.append(date_time)

    return date_times


def sample_non_equal_pairs(pool, n, rng=None):
        rng = rng or random
        if len(set(pool)) < 2 and n > 0:
            raise ValueError("Need at least 2 distinct values in pool.")

        # Precompute allowed candidates per unique value (handles duplicates in pool)
        unique_vals = list(set(pool))
        candidates = {
            val: [x for x in pool if x != val]
            for val in unique_vals
        }

        list_a = rng.choices(pool, k=n)
        list_b = [rng.choice(candidates[x]) for x in list_a]
        return list_a, list_b


def create_email_metadata(start_date, end_date, users):

    # generate the weekdays
    request_dates = generate_weekdays(start_date, end_date)
    n = len(request_dates)

    # dataframe to store the lists created
    df = pd.DataFrame(request_dates, columns=["request_dates"])


    # get requestors and approvers
    user_requestors = users.query("is_approver == 0").copy()
    user_approvers = users.query("is_approver == 1").copy()

    # create list of requestors
    df["requestor_name"] = user_requestors.sample(n=n, replace=True)["name"].to_list()
    df["requestor_email"] = user_requestors.sample(n=n, replace=True)["email"].to_list()

    # define some values for subject and body of the request
    subject_lines = [
        "Daily Blotter Approval",
        "Request to approve Daily Blotter",
        "Please Approve",
        "For your approval",
        "Approval required",
        "Blotter Approval"
    ]

    body_lines = [
        "Please see attached for your approval",
        "Hi, \nI've attached the Daily Blotter report for your approval. Please respond if you are happy with this version.\nMany thanks.",
        "For approval"
    ]

    df["requestor_subject"] = np.random.choice(subject_lines, n)
    df["requestor_body"] = np.random.choice(body_lines, n)


    # create approval responses, making sure that they are different names
    app1_name, app2_name = sample_non_equal_pairs(user_approvers["name"].to_list(), n=n)
    df["app1_name"] = app1_name
    df["app2_name"] = app2_name

    # return the email addresses for the corresponding approvers
    email_by_name = dict(
        zip(
            user_approvers["name"],
            user_approvers["email"],
        )
    )

    df["app1_email"] = [email_by_name[name] for name in app1_name]
    df["app2_email"] = [email_by_name[name] for name in app2_name]



    return df





