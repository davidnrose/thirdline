import pandas as pd
import numpy as np
import random
from datetime import timedelta, date, time
from zoneinfo import ZoneInfo
import os
from aspose.email_foss.msg import MapiMessage, PropertyId

#------------------------------------------------------------------------------------------#


# following code takes the dataframe and generates the .msg files
# function to create email header as text, which can be appended into the body of the main email object
def create_request_email(headers):

    text_email = f'''Sender: {headers["From"]} <{headers["From Email"]}>
Sent on: {headers["Date"]}
To: {headers["To 1"]} <{headers["To 1 Email"]}>'''

    if headers["To 2"] != "":
        text_email += f'''; {headers["To 2"]} <{headers["To 2 Email"]}>'''

    text_email += f'''
\nSubject: {headers["Subject"]}\n
{headers["Body"]}
    '''

    return text_email


def create_first_approval(headers):

    text_email = f'''
Sender: {headers["To 1"]} <{headers["To 1 Email"]}>
Sent on: {headers["Approval 1 Date"]}
To: {headers["From"]} <{headers["From Email"]}>'''

    if headers["To 2"] != "":
        text_email += f'''; {headers["To 2"]} <{headers["To 2 Email"]}>'''

    text_email += f'''\nSubject: Re: {headers["Subject"]}
\nApproved
'''

    return text_email



def create_email_object(headers, body, single_approver=False):

    # initialise the message
    subject = f'Re: {headers["Subject"]}'
    msg = MapiMessage.create(subject, body, unicode_strings=True)

    if not single_approver: 
        # set email properties
        msg.set_property(PropertyId.SENDER_NAME, headers["To 2"])
        msg.set_property(PropertyId.SENDER_EMAIL_ADDRESS, headers["To 2 Email"])
        msg.set_property(PropertyId.MESSAGE_DELIVERY_TIME, headers["Approval 2 Date"])
        msg.add_recipient(display_name=headers["From"], email_address=headers["From Email"])
        if headers["To 2"] != "":
            msg.add_recipient(display_name=headers["To 1"], email_address=headers["To 1 Email"])
    else: 
        msg.set_property(PropertyId.SENDER_NAME, headers["To 1"])
        msg.set_property(PropertyId.SENDER_EMAIL_ADDRESS, headers["To 1 Email"])
        msg.set_property(PropertyId.MESSAGE_DELIVERY_TIME, headers["Approval 1 Date"])
        msg.add_recipient(display_name=headers["From"], email_address=headers["From Email"])
        msg.add_recipient(display_name=headers["To 2"], email_address=headers["To 2 Email"])

    return msg


def create_email_chain(headers):

    # create the body to append to the email chain, if second approver name is missing, then create shorter chain
    if headers["To 2"] == "":
        print(headers["To 2"])
        print(type(headers["To 2"]))
        request_email = create_request_email(headers)
        chain_body = f"I approve \nMany thanks\n \n{request_email}"

        # create the email object
        msg = create_email_object(headers, chain_body, single_approver=True)
        return msg

    else: 
        request_email = create_request_email(headers)
        first_approval_email = create_first_approval(headers)
        chain_body = f"{first_approval_email}\n \n{request_email}"
        chain_body = f"I approve \nMany thanks\n \n{chain_body}"

        # create the email object
        msg = create_email_object(headers, chain_body)
        return msg


# function to compile and write out the emails
def generate_emails_from_df(df, output_dir="data"):

    # create location for writing out the data
    os.makedirs(output_dir, exist_ok=True)
    for _, row in df.iterrows():
        headers = row.to_dict()
        msg = create_email_chain(headers)

        # create a filename
        filename = str(msg.subject)

        # check if the file already exists
        saved_files = [file for file in os.listdir(output_dir)]
        saved_files = [file for file in saved_files if file.startswith(filename.replace(":", ""))]
        filenum = len(saved_files) + 1
        filepath = f"{output_dir}/{filename} ({filenum}).msg"
        filepath = filepath.replace(":", "")

        # write out the msg file
        msg.save(filepath)

#------------------------------------------------------------------------------------------#
# following functions generate the metadata, from which emails can be created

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

def create_email_data(start_date, end_date): 

    # generate the email dates
    email_dates = generate_weekdays(start_date=start_date, end_date=end_date)

    # read in users file
    try: 
        users = pd.read_csv("users.csv")
    except:
        raise Exception("No file called user.csv!")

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

    return df


def insert_exceptions(
        df,
        n_missing_emails=3,
        n_missing_approver_2=5,
        n_non_approver=13,
        n_late_requests=25,

):

    # delete some of the emails
    df_test = df.sample(n=(len(df) - n_missing_emails), random_state=1995).copy()

    # delete approver 2 for some of the emails
    df_no_approver_2 = df_test.sample(n=n_missing_approver_2, random_state=1995).index
    df_test.loc[df_no_approver_2, "To 2"] = ""
    df_test.loc[df_no_approver_2, "To 2 Email"] = ""

    # insert wrong approver for n chains
    df_non_approver = df_test[~df_test.index.isin(df_no_approver_2)].copy()
    df_non_approver = df_non_approver.sample(n=n_non_approver, random_state=1995).index

    # read in users file
    try: 
        users = pd.read_csv("users.csv")
    except:
        raise Exception("No file called user.csv!")

    # get non-approvers
    non_approvers = users.query("is_approver == 0").copy()

    # sample non approvers
    non_approver_name = list(non_approvers.sample(n=n_non_approver, replace=True, random_state=1995)["name"])
    non_approver_email = list(non_approvers.sample(n=n_non_approver, replace=True, random_state=1995)["email"])

    df_test.loc[df_non_approver, "To 1"] = non_approver_name
    df_test.loc[df_non_approver, "To 1 Email"] = non_approver_email

    # inject late requests
    df_late = df_test.sample(n=n_late_requests, random_state=1995).index
    df_test.loc[df_late, "Date"] = df["Date"] + pd.to_timedelta(90, unit="m")

    # create datetimes for the replies
    df_test["Approval 1 Date"] = df_test["Date"] + pd.to_timedelta(np.random.randint(1, 3601, size=len(df_test)), unit="s")
    df_test["Approval 2 Date"] = df_test["Approval 1 Date"] + pd.to_timedelta(np.random.randint(1, 3601, size=len(df_test)), unit="s")

    return df_test
