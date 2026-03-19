from googleapiclient.discovery import build
from auth import get_credentials
import base64

def get_gmail_service():
    creds = get_credentials()
    service = build('gmail', 'v1', credentials=creds)
    return service

def decode_body(data):
    # Decode base64 encoded email body
    return base64.urlsafe_b64decode(data).decode('utf-8')

def extract_body(payload):
    # Structure 1 — body is directly in payload
    if 'data' in payload.get('body', {}):
        return decode_body(payload['body']['data'])
    
    # Structure 2 and 3 — body is inside parts
    if 'parts' in payload:
        for part in payload['parts']:
            
            # Structure 2 — plain text part found directly
            if part['mimeType'] == 'text/plain':
                if 'data' in part.get('body', {}):
                    return decode_body(part['body']['data'])
            
            # Structure 3 — parts inside parts (nested)
            if 'parts' in part:
                for nested_part in part['parts']:
                    if nested_part['mimeType'] == 'text/plain':
                        if 'data' in nested_part.get('body', {}):
                            return decode_body(nested_part['body']['data'])
    
    return ""  # Body not found in any structure

def get_unread_emails():
    service = get_gmail_service()
    
    results = service.users().messages().list(
        userId='me',
        labelIds=['INBOX'],
        q='is:unread'
    ).execute()
    
    messages = results.get('messages', [])
    emails = []
    
    for message in messages:
        msg = service.users().messages().get(
            userId='me',
            id=message['id'],
            format='full'
        ).execute()
        
        headers = msg['payload']['headers']
        
        subject = next(
            (h['value'] for h in headers if h['name'] == 'Subject'), 
            'No Subject'
        )
        sender = next(
            (h['value'] for h in headers if h['name'] == 'From'), 
            'Unknown Sender'
        )
        
        # Use the new extract_body function
        body = extract_body(msg['payload'])
        
        emails.append({
            'id': message['id'],
            'subject': subject,
            'sender': sender,
            'body': body
        })
    
    return emails

if __name__ == "__main__":
    emails = get_unread_emails()
    
    if not emails:
        print("No unread emails found.")
    else:
        for email in emails:
            print(f"From:    {email['sender']}")
            print(f"Subject: {email['subject']}")
            print(f"Body:    {email['body'][:200]}")
            print("---")