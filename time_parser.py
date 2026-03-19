import anthropic
from dotenv import load_dotenv
import os
import json
import dateparser
import pytz
from datetime import datetime, timedelta

load_dotenv()

client = anthropic.Anthropic(
    api_key=os.getenv('ANTHROPIC_API_KEY')
)

# Default timezone — change this to your timezone
DEFAULT_TIMEZONE = 'Asia/Kolkata'

def parse_time_slots(email_body, sender_timezone=DEFAULT_TIMEZONE):
    """
    Takes a free-form email body and extracts
    structured time slots from it.
    """

    # Get today's date so AI knows what "this week" means
    today = datetime.now().strftime('%A, %B %d %Y')

    prompt = f"""
You are a time slot extraction assistant.
Today's date is: {today}

Read this email and extract ALL time slots the person mentioned.
Convert vague expressions into specific time ranges.

Rules:
- "morning" means 09:00 to 12:00
- "afternoon" means 12:00 to 17:00
- "evening" means 17:00 to 20:00
- "after 2pm" means 14:00 to 18:00
- "before noon" means 09:00 to 12:00
- "anytime" on a day means 09:00 to 18:00
- If no specific end time, assume 1 hour slot
- Use 24 hour format
- All times in {sender_timezone} timezone

Email:
{email_body}

Reply in this EXACT JSON format, nothing else:
{{
  "slots": [
    {{
      "day": "Wednesday",
      "date": "2024-03-20",
      "start_time": "14:00",
      "end_time": "18:00",
      "timezone": "{sender_timezone}",
      "original_text": "Wednesday after 2pm"
    }},
    {{
      "day": "Thursday",
      "date": "2024-03-21",
      "start_time": "09:00",
      "end_time": "12:00",
      "timezone": "{sender_timezone}",
      "original_text": "Thursday morning before noon"
    }}
  ],
  "unavailable": ["Friday"],
  "notes": "any special conditions mentioned"
}}
"""

    response = client.messages.create(
        model='claude-haiku-4-5-20251001',
        max_tokens=1000,
        messages=[
            {'role': 'user', 'content': prompt}
        ]
    )

    text = response.content[0].text.strip()

    # Clean markdown if present
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    text = text.strip()

    result = json.loads(text)
    return result


def convert_to_utc(slot):
    """
    Converts a time slot from local timezone to UTC.
    This is important when participants are in different timezones.
    """
    tz = pytz.timezone(slot['timezone'])

    # Parse the date and time
    start_str = f"{slot['date']} {slot['start_time']}"
    end_str   = f"{slot['date']} {slot['end_time']}"

    # Create datetime objects in local timezone
    start_local = tz.localize(
        datetime.strptime(start_str, '%Y-%m-%d %H:%M')
    )
    end_local = tz.localize(
        datetime.strptime(end_str, '%Y-%m-%d %H:%M')
    )

    # Convert to UTC
    start_utc = start_local.astimezone(pytz.utc)
    end_utc   = end_local.astimezone(pytz.utc)

    return {
        'day':        slot['day'],
        'date':       slot['date'],
        'start_utc':  start_utc.strftime('%Y-%m-%d %H:%M UTC'),
        'end_utc':    end_utc.strftime('%Y-%m-%d %H:%M UTC'),
        'start_local': slot['start_time'],
        'end_local':   slot['end_time'],
        'timezone':   slot['timezone'],
        'original_text': slot['original_text']
    }


def extract_and_normalize_slots(email_body, 
                                 sender_timezone=DEFAULT_TIMEZONE):
    """
    Main function — extracts slots AND converts to UTC.
    This is what the rest of your system will call.
    """
    # Step 1 — extract slots using AI
    parsed = parse_time_slots(email_body, sender_timezone)

    # Step 2 — convert each slot to UTC
    normalized_slots = []
    for slot in parsed['slots']:
        try:
            utc_slot = convert_to_utc(slot)
            normalized_slots.append(utc_slot)
        except Exception as e:
            print(f"Could not convert slot {slot}: {e}")
            continue

    return {
        'slots':       normalized_slots,
        'unavailable': parsed.get('unavailable', []),
        'notes':       parsed.get('notes', '')
    }


# Test it
if __name__ == "__main__":

    print("=== TEST 1: Rahul's Reply ===")
    result = extract_and_normalize_slots(
        email_body="Hi, I am free on Wednesday after 2pm or Thursday morning before noon. Friday doesn't work for me.",
    )
    print(f"Available slots: {len(result['slots'])}")
    for slot in result['slots']:
        print(f"  {slot['day']}: {slot['start_local']} - {slot['end_local']} IST")
        print(f"  UTC: {slot['start_utc']} - {slot['end_utc']}")
        print(f"  Original: '{slot['original_text']}'")
        print()
    print(f"Unavailable: {result['unavailable']}")
    print()

    print("=== TEST 2: Ananya's Reply ===")
    result = extract_and_normalize_slots(
        email_body="Thursday works for me, preferably morning. Wednesday I'm in back to backs all day.",
    )
    print(f"Available slots: {len(result['slots'])}")
    for slot in result['slots']:
        print(f"  {slot['day']}: {slot['start_local']} - {slot['end_local']} IST")
        print()
    print(f"Unavailable: {result['unavailable']}")
    print()

    print("=== TEST 3: Vague Reply ===")
    result = extract_and_normalize_slots(
        email_body="I'm pretty flexible, anytime works for me next week except Monday.",
    )
    print(f"Available slots: {len(result['slots'])}")
    for slot in result['slots']:
        print(f"  {slot['day']}: {slot['start_local']} - {slot['end_local']} IST")
        print()
    print(f"Unavailable: {result['unavailable']}")
    print()

    print("=== TEST 4: Specific Times ===")
    result = extract_and_normalize_slots(
        email_body="I can do Wednesday 3pm to 5pm or Friday at 10am.",
    )
    print(f"Available slots: {len(result['slots'])}")
    for slot in result['slots']:
        print(f"  {slot['day']}: {slot['start_local']} - {slot['end_local']} IST")
        print()