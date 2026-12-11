import re
import extract_msg
import pandas as pd



# split the body of the message, to return each message in the chain
def split_message(body):
    messages_body = re.split("\nFrom: ", body)[1:]
    messages_body = ["From: " + msg for msg in messages_body]
    return messages_body


# function to extract the email details
def extract_msg_details(body, fields):

    def try_extract(body, field):
        try:
            pattern = rf"{field}: (.*?)\n"
            value = re.search(pattern, body).group(1)
            return value
        except:
            return None
#
    row = []
    for field in fields:
        row.append(try_extract(body, field))

    row.append(body)

    return row


# extract the details of an email chain to a pandas dataframe
def extract_chain(msg_filename, fields):
    # create temporary dataframe to store the information of the email chain
    temp = pd.DataFrame(columns=["from", "sent", "to", "cc", "subject", "body"])

    # read in the message
    msg = extract_msg.Message(msg_filename)

    # insert the details from the first message into the table
    sender = msg.sender
    sent = msg.date
    to = msg.to
    cc = msg.cc
    subject = msg.subject
    body = msg.body

    # insert the first email as a row
    row = [sender, sent, to, cc, subject, body]
    temp.loc[len(temp)] = row

    # extract the remainder of the emails by splitting
    messages_body = split_message(body)

    # iterate through the messages and append to the table
    for msg in messages_body:
        row = extract_msg_details(msg, fields)
        temp.loc[len(temp)] = row

    # add sequence for the email to maintain the order
    seq = [i for i in range(len(temp))]
    temp["seq"] = seq

    return temp