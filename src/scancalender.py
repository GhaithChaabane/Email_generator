import datetime
import os.path
import json

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

def check_calendar_availability(day: str= None) -> str:
    """Check calendar availability for a given day."""

    SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]

    creds = None
    if os.path.exists("email_api_credentials/calender_token.json"):
      creds = Credentials.from_authorized_user_file("email_api_credentials/calender_token.json", SCOPES)
    if not creds or not creds.valid:
      if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
      else:
        flow = InstalledAppFlow.from_client_secrets_file(
            "email_api_credentials/credentials.json", SCOPES
        )
        creds = flow.run_local_server(port=0)
      with open("email_api_credentials/calender_token.json", "w") as token:
        token.write(creds.to_json())

    try:
      service = build("calendar", "v3", credentials=creds)

      # Call the Calendar API
      now = datetime.datetime.now(tz=datetime.timezone.utc)

      start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
      end_of_day = start_of_day + datetime.timedelta(days=1)
      print("Getting the events of today")
      events_result = (
          service.events()
          .list(
              calendarId="primary",
              timeMin=start_of_day.isoformat(),
              timeMax=end_of_day.isoformat(),
              singleEvents=True,
              orderBy="startTime",
          )
          .execute()
      )
      events = events_result.get("items", [])

      if not events:
        print("No upcoming events found.")
        return

      # Prints the start and end of the day events
      for event in events:
        start = event["start"].get("dateTime", event["start"].get("date"))
        print(start, event["summary"])

    except HttpError as error:
      print(f"An error occurred: {error}")

    
    with open("data/calender_events.json", "w", encoding="utf-8") as f:
              json.dump(events, f, ensure_ascii=False, indent=2)


    return events

if __name__=="__main__":
   check_calendar_availability()