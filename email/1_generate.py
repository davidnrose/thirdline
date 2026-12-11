import pandas as pd
import numpy as np
import random
from datetime import timedelta, date, time
from zoneinfo import ZoneInfo
import os

from src.generating import generate_emails_from_df

# firstly, generate the clean details that will be used to make emails

# generate a timestamp between 2 timestamps

# generate all weekdays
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

period_start = "2025-01-01"
period_end = "2025-12-31"
email_dates = generate_weekdays(period_start, period_end)

# read in users file
users = pd.read_csv("users.csv")
# filter for approvers
approvers = users.query("is_approver == 1").copy()
# unpack to list
approver_names = approvers["name"].to_list()
approver_emails = approvers["email"].to_list()

# select recipient names and emails
to_1 = []
to_1_email = []
to_2 = []
to_2_email = []
for i in range(len(email_dates)):
    idx = random.randint(0, len(approvers) - 1)
    to_1.append(approver_names[idx])
    to_1_email.append(approver_emails[idx])

    idx2 = random.randint(0, len(approvers) - 1)
    while idx2 == idx:
        idx2 = random.randint(0, len(approvers) - 1)
    to_2.append(approver_names[idx2])
    to_2_email.append(approver_emails[idx2])


# select sender names and emails
non_approvers = users.query("is_approver == 0").copy()
non_approver_name = non_approvers["name"].to_list()
non_approver_email = non_approvers["email"].to_list()
sender = []
sender_email = []
for i in range(len(email_dates)):
    idx = random.randint(0, len(non_approvers) - 1)
    sender.append(non_approver_name[idx])
    sender_email.append(non_approver_email[idx])

# subjects
subject_lines = [
    "Daily Blotter Approval",
    "Request to approve Daily Blotter",
    "Please Approve",
    "For your approval",
    "Approval required",
    "Blotter Approval"
]

# body
body_lines = [
    "Please see attached for your approval",
    "Hi, \nI've attached the Daily Blotter report for your approval. Please respond if you are happy with this version.\nMany thanks.",
    "For approval"
]

subject = []
body = []
for i in range(len(email_dates)):
    subject.append(random.choice(subject_lines))
    body.append(random.choice(body_lines))

# compile into dataframe and write out to inspect
columns = ["From", "From Email", "Date", "To 1", "To 1 Email", "To 2", "To 2 Email", "Subject", "Body"]
df = pd.DataFrame(list(zip(sender, sender_email, email_dates, to_1, to_1_email, to_2, to_2_email, subject, body)), columns=columns)


# insert the exceptions
# missing emails
# missing approver
# late requests

n_missing_emails = 3
n_missing_approver_2 = 5

df_test = df.sample(n=(len(df) - n_missing_emails), random_state=1995).copy()
df_no_approver_2 = df_test.sample(n=n_missing_approver_2, random_state=1995).index
df_test.loc[df_no_approver_2, "To 2"] = ""
df_test.loc[df_no_approver_2, "To 2 Email"] = ""

# inject late requests
n_late_requests = 25
df_late = df_test.sample(n=n_late_requests, random_state=1995).index
df_test.loc[df_late, "Date"] = df["Date"] + pd.to_timedelta(90, unit="m")

# create datetimes for the replies
df_test["Approval 1 Date"] = df_test["Date"] + pd.to_timedelta(np.random.randint(1, 3601, size=len(df_test)), unit="s")
df_test["Approval 2 Date"] = df_test["Approval 1 Date"] + pd.to_timedelta(np.random.randint(1, 3601, size=len(df_test)), unit="s")

df_test.to_csv("emails_exceptions.csv", index=False)

# generate the email files
generate_emails_from_df(df_test)