from googleapiclient.discovery import build
from auth import get_credentials
import base64
from email.mime.text import MIMEText

def get_gmail_service():
    creds = get_credentials()
    return build('gmail', 'v1', credentials=creds)

# The AI disclaimer added to every outgoing email
DISCLAIMER = """

--
This message was sent by an experimental AI email assistant.
"""

def send_email(to, subject, body):
    service = get_gmail_service()
    
    # Always append the disclaimer
    full_body = body + DISCLAIMER
    
    # Create the email object
    message = MIMEText(full_body)
    message['to'] = to
    message['subject'] = subject
    
    # Encode it
    raw = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode()
    
    # Send it
    service.users().messages().send(
        userId='me',
        body={'raw': raw}
    ).execute()
    
    print(f"Email sent to {to}")

# Test it
if __name__ == "__main__":
    send_email(
        to="aryansali0808@gmail.com",
        subject="Test from AI Assistant",
        body="Hi, this is a test email from your AI assistant."
    )
