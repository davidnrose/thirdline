from aspose.email_foss.msg import MapiMessage, PropertyId
import os
import numpy as np



# following code takes the dataframe and generates the .msg files
# function to create email header as text, which can be appended into the body of the main email object
def create_request_email(headers):

    text_email = f'''From: {headers["From"]} <{headers["From Email"]}>
Sent: {headers["Date"]}
To: {headers["To 1"]} <{headers["To 1 Email"]}>'''

    if headers["To 2"] != "":
        text_email += f'''; {headers["To 2"]} <{headers["To 2 Email"]}>'''

    text_email += f'''
Subject: {headers["Subject"]}\n
{headers["Body"]}
    '''

    return text_email


def create_first_approval(headers):

    text_email = f'''From: {headers["To 1"]} <{headers["To 1 Email"]}>
Sent: {headers["Approval 1 Date"]}
To: {headers["From"]} <{headers["From Email"]}>'''

    if headers["To 2"] != "":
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
    msg.set_property(PropertyId.MESSAGE_DELIVERY_TIME, headers["Approval 2 Date"])
    msg.add_recipient(display_name=headers["From"], email_address=headers["From Email"])
    if headers["To 2"] != "":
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