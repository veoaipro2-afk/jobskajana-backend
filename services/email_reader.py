import os
import imaplib
import email
from email.header import decode_header
from typing import List, Dict
from datetime import datetime


def read_gmail_emails(max_emails: int = 10) -> List[Dict]:
    email_address = os.getenv("GMAIL_ADDRESS")
    app_password = os.getenv("GMAIL_APP_PASSWORD")
    
    if not email_address or not app_password:
        return []
    
    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(email_address, app_password)
        mail.select("inbox")
        
        status, data = mail.search(None, "ALL")
        email_ids = data[0].split()
        
        emails = []
        for email_id in email_ids[-max_emails:]:
            status, msg_data = mail.fetch(email_id, "(RFC822)")
            msg = email.message_from_bytes(msg_data[0][1])
            
            subject = msg["Subject"] or ""
            from_addr = msg["From"] or ""
            
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        body = part.get_payload(decode=True).decode()
                        break
            else:
                body = msg.get_payload(decode=True).decode() or ""
            
            date_str = msg["Date"] or ""
            
            emails.append({
                "from_address": from_addr,
                "subject": subject,
                "body": body[:500],
                "date": date_str
            })
        
        mail.close()
        mail.logout()
        return emails
        
    except Exception as e:
        print(f"Email Read Error: {e}")
        return []


def send_application_email(to: str, subject: str, body: str) -> bool:
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    
    email_address = os.getenv("GMAIL_ADDRESS")
    app_password = os.getenv("GMAIL_APP_PASSWORD")
    
    if not email_address or not app_password:
        return False
    
    try:
        msg = MIMEMultipart()
        msg["From"] = email_address
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))
        
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(email_address, app_password)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Email Send Error: {e}")
        return False