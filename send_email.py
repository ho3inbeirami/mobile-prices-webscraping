import pandas as pd
import smtplib
import io
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication


def email(to: list, cc: list, bcc: list, subject: str, file, filetype: str,
          message: str, filename: str):
    # Create a multipart message
    msg = MIMEMultipart()
    msg["Subject"] = subject
    msg["From"] = "data@behin.plus"
    msg['To'] = ", ".join(to)
    msg['Cc'] = ", ".join(cc)
    msg['Bcc'] = ", ".join(bcc)

    if filetype == 'pdf':
        # Open the pdf file in binary mode and read its content
        with open(file, "rb") as f:
            pdf_content = f.read()

        # Create a MIMEApplication with the pdf content and the subtype "pdf"
        pdf_attachment = MIMEApplication(pdf_content, _subtype="pdf")

        # Add a header to the MIMEApplication with the filename
        # and the disposition "attachment"
        pdf_attachment.add_header("Content-Disposition", "attachment",
                                  filename=filename)

        # Attach the MIMEApplication object to your message
        msg.attach(pdf_attachment)
    elif filetype == 'xlsx':
        # Create a binary stream
        buffer = io.BytesIO()

        # Write the dataframe to the stream
        with pd.ExcelWriter(buffer) as writer:
            file.to_excel(writer, index=False)

        # Seek to the beginning of the stream
        buffer.seek(0)

        # Attach the stream as a file
        attachment = MIMEApplication(buffer.read(), _subtype="xlsx")
        attachment.add_header("Content-Disposition", "attachment",
                              filename=f'{filename}.xlsx')
        msg.attach(attachment)

    # Add some text to the message
    text = MIMEText(message)
    msg.attach(text)

    # Send the message via SMTP server
    server = smtplib.SMTP("mail.behin.plus", 587)
    server.starttls()
    server.login("data@behin.plus", "~n5$P}q7i9Fs")
    server.send_message(msg, from_addr="data@behin.plus",
                        to_addrs=to + cc + bcc)
    server.quit()
