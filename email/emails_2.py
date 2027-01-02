import pandas as pd
import numpy as np
import random
from tqdm import tqdm
from zoneinfo import ZoneInfo
from datetime import timedelta, time
from aspose.email_foss.msg import MapiMessage, PropertyId
from pathlib import Path
import shutil
import os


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

    # add the datetimes for the approval responses
    df["app1_datetime"] = df["request_dates"] + pd.to_timedelta(np.random.randint(1, 3601, size=n), unit="s")
    df["app2_datetime"] = df["app1_datetime"] + pd.to_timedelta(np.random.randint(1, 3601, size=n), unit="s")

    df["app_subject"] = "Re: " + df["requestor_subject"]

    app_body_lines = [
         "Approved",
         "I approve \nMany thanks",
         "Consider this my approval \nKind regards"
    ]

    df["app1_body"] = np.random.choice(app_body_lines, n)
    df["app2_body"] = np.random.choice(app_body_lines, n)


    return df


def create_email_chain_dict(df):

    chains = []

    for idx, row in df.iterrows():

        request = {
               "From": row["requestor_name"],
               "From email": row["requestor_email"],
               "Sent": row["request_dates"],
               "To": row["app1_name"] + "; " + row["app2_name"], 
               "To email": row["app1_email"] + "; " + row["app2_email"],
               "Subject": row["requestor_subject"],
               "Body": row["requestor_body"]
        }

        approval_1 = {
                "From": row["app1_name"],
                "From email": row["app1_email"],
                "Sent": row["app1_datetime"],
                "To": row["requestor_name"] + "; " + row["app2_name"],
                "To email": row["requestor_email"] + "; " + row["app2_email"],
                "Subject": row["app_subject"],
                "Body": row["app1_body"]
        }

        approval_2 = {
            "From": row["app2_name"],
            "From email": row["app2_email"],
            "Sent": row["app2_datetime"],
            "To": row["requestor_name"] + "; " + row["app1_name"],
            "To email": row["requestor_email"] + "; " + row["app1_email"],
            "Subject": row["app_subject"],
            "Body": row["app2_body"]
        }

        chain = {
             0: request, 
             1: approval_1,
             2: approval_2
        }

        chains.append(chain)

    return chains



# sample from the chains and delete some of them
def delete_n_chains(chains, n):
    np.random.seed(1995)
    idx = [i for i in range(len(chains))]
    idx_to_delete = np.random.choice(idx, n)

    return idx_to_delete








## ----------------------------------------------------------------------------------- ##
# functions to turn the dictionaries into message objects

# create the text to insert into the body of emails
def create_email_body(metadata):

    # split to email address
    to_names = metadata["To"].split("; ")
    to_emails = metadata["To"].split("; ")
    to = ""
    for n, e in zip(to_names, to_emails):
        to += n + " <" + e + ">; "
    to = to[:-2]


    body = f'''Sender: {metadata["From"]} <{metadata["From email"]}>
Sent on: {metadata["Sent"]}
To: {to}
Subject: {metadata["Subject"]}

{metadata["Body"]}
'''
    return body
     

# creates the email object
def create_email_object(chain):

    chain_rev = dict(sorted(chain.items(), key=lambda item: item[0], reverse=True))

    chain_body = []

    keys = list(chain_rev.keys())

    for key in keys[1:]:
        email = chain[key]
        chain_body.append(create_email_body(email))
    chain_body = "\n\n".join(chain_body)

    main_msg_metadata  = chain_rev[keys[0]]

    main_msg_body = main_msg_metadata["Body"] + "\n\n" + chain_body

    msg = MapiMessage.create(main_msg_metadata["Subject"], main_msg_body, unicode_strings=True)
    msg.set_property(PropertyId.SENDER_NAME, main_msg_metadata["From"])
    msg.set_property(PropertyId.SENDER_EMAIL_ADDRESS, main_msg_metadata["From email"])
    msg.set_property(PropertyId.MESSAGE_DELIVERY_TIME, main_msg_metadata["Sent"])

    recipient_names = main_msg_metadata["To"].split("; ")
    recipient_emails = main_msg_metadata["To email"].split("; ")
    for n, e in zip(recipient_names, recipient_emails):
        msg.add_recipient(display_name=n, email_address=e)

    return msg


# last function to iterate through dicts 
def create_all_emails_from_chains(chains):

    # check if location for creating data already exists, avoid creating loads of emails
    dirpath = Path("data")
    if dirpath.exists() and dirpath.is_dir():
        shutil.rmtree(dirpath)
        os.mkdir(dirpath)
    else:
        os.mkdir(dirpath)


    for chain in tqdm(chains):

        # create the message object
        msg = create_email_object(chain)

        # create the filename
        filename = str(msg.subject)

        # check if the file already exists
        saved_files = [file for file in os.listdir(dirpath)]
        saved_files = [file for file in saved_files if file.startswith(filename.replace(":", ""))]
        filenum = len(saved_files) + 1
        filepath = f"{dirpath}/{filename} ({filenum}).msg"
        filepath = filepath.replace(":", "")

        # write out the msg file
        msg.save(filepath)

     



