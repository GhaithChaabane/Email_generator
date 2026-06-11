import os.path
from data_preprocess import clean_email_text, decoded_html
import json 

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import base64

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]



def get_header(headers, name):
    header= next(
        (h["value"] for h in headers if h["name"].lower() == name.lower()),
        ""
    )
    return clean_email_text(header)

def extract_body(payload):
    # Simple text email
    if payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(
            payload["body"]["data"]
        ).decode("utf-8", errors="ignore")

    # Multipart email
    if "parts" in payload:
        for part in payload["parts"]:
            if part.get("mimeType") == "text/plain":
                data = part["body"].get("data")
                if data:

                    extracted_data= base64.urlsafe_b64decode(
                        data
                    ).decode("utf-8", errors="ignore")
                    return clean_email_text(extracted_data)


        # Fallback to HTML if no text/plain found
        for part in payload["parts"]:
            if part.get("mimeType") == "text/html":
                data = part["body"].get("data")
                if data:
                    html=base64.urlsafe_b64decode(
                        data
                    ).decode("utf-8", errors="ignore")
                    data=decoded_html(html)
                    return data

    return ""




def extract_emails():
  """Shows basic usage of the Gmail API.
  """
  
  creds = None
  # The file token.json stores the user's access and refresh tokens, and is
  # created automatically when the authorization flow completes for the first
  # time.
  if os.path.exists("email_api_credentials/email_read_token.json"):
    creds = Credentials.from_authorized_user_file("email_api_credentials/email_read_token.json", SCOPES)
  # If there are no (valid) credentials available, let the user log in.
  if not creds or not creds.valid:
    if creds and creds.expired and creds.refresh_token:
      creds.refresh(Request())
    else:
      flow = InstalledAppFlow.from_client_secrets_file(
          "email_api_credentials/credentials.json", SCOPES
      )
      creds = flow.run_local_server(port=0)
    # Save the credentials for the next run
    with open("email_api_credentials/email_read_token.json", "w") as token:
      token.write(creds.to_json())

  try:
    # Call the Gmail API
    service = build("gmail", "v1", credentials=creds)
    results = service.users().messages().list(
        userId="me",
        q="newer_than:1d"
    ).execute()
    
    
    extracted_emails=[]

    for m in results["messages"]:
        message_id = m["id"]
        msg = service.users().messages().get(
            userId="me",
            id=message_id,
            format="full"
        ).execute()

        headers = msg["payload"]["headers"]

        subject = get_header(headers, "Subject")
        sender = get_header(headers, "From")
        body = extract_body(msg["payload"])
        extracted_emails.append({"subject":subject,
        "sender":sender,
        "body":body,
        "id":message_id
        })


  except HttpError as error:
    # TODO(developer) - Handle errors from gmail API.
    print(f"An error occurred: {error}")

  with open("data/preprocceed_emails.json", "w", encoding="utf-8") as f:
              json.dump(extracted_emails, f, ensure_ascii=False, indent=2)

  return extracted_emails


if __name__=="__main__":
    extract_emails()