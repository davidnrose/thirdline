import pandas as pd
import random
from datetime import datetime, date, time
from zoneinfo import ZoneInfo
import os

from aspose.email_foss.msg import MapiMessage, PropertyId

# firstly, generate the clean details that will be used to make emails

# generate all weekdays
def generate_weekdays(start_date, end_date):
    dates = pd.date_range(start=start_date, end=end_date, freq="B").date.tolist()
    dates = [datetime.combine(date, time(), tzinfo=ZoneInfo("Europe/London")) for date in dates]
    return dates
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
df.to_csv("emails.csv")




# following code takes the dataframe and generates the .msg files
# function to create email header as text, which can be appended into the body of the main email object
def create_request_email(headers):

    text_email = f'''From: {headers["From"]} <{headers["From Email"]}>
Sent: {headers["Date"]}
To: {headers["To 1"]} <{headers["To 1 Email"]}>'''

    if headers["To 2"]:
        text_email += f'''; {headers["To 2"]} <{headers["To 2 Email"]}>'''

    text_email += f'''
Subject: {headers["Subject"]}\n
{headers["Body"]}
    '''

    return text_email


def create_first_approval(headers):

    text_email = f'''From: {headers["To 1"]} <{headers["To 1 Email"]}>
Sent: {headers["Date"]}
To: {headers["From"]} <{headers["From Email"]}>'''

    if headers["To 2"]:
        text_email += f'''; {headers["To 2"]} <{headers["To 2 Email"]}>'''

    text_email += f'''Subject: Re: {headers["Subject"]}
\nApproved
'''

    return text_email



def create_email_object(headers, body):

    # initialise the message
    subject = f"Re: {headers["Subject"]}"
    msg = MapiMessage.create(subject, body, unicode_strings=True)

    # set email properties
    msg.set_property(PropertyId.SENDER_NAME, headers["To 2"])
    msg.set_property(PropertyId.SENDER_EMAIL_ADDRESS, headers["To 2 Email"])
    msg.set_property(PropertyId.MESSAGE_DELIVERY_TIME, headers["Date"])
    msg.add_recipient(display_name=headers["From"], email_address=headers["From Email"])
    if headers["To 2"]:
        msg.add_recipient(display_name=headers["To 1"], email_address=headers["To 1 Email"])

    return msg


def create_email_chain(headers):

    # create the body to append to the email chain
    request_email = create_request_email(headers)
    first_approval_email = create_first_approval(headers)
    chain_body = f"{first_approval_email}\n \n{request_email}"

    chain_body = f"I approve \nMany thanks\n \n{chain_body}"

    # create the email object
    msg = create_email_object(headers, chain_body)

    return msg



# example headers
headers = df.iloc[0].to_dict()

create_email_chain(headers)

# create location for writing out the data
os.makedirs("data", exist_ok=True)
for _, row in df.iterrows():
    headers = row.to_dict()
    msg = create_email_chain(headers)

    # create a filename
    filename = str(msg.subject)

    # check if the file already exists
    saved_files = [file for file in os.listdir("data")]
    saved_files = [file for file in saved_files if file.startswith(filename.replace(":", ""))]
    filenum = len(saved_files) + 1
    filepath = f"data/{filename} ({filenum}).msg"
    filepath = filepath.replace(":", "")

    # write out the msg file
    msg.save(filepath)
