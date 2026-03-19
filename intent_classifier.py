import anthropic
from dotenv import load_dotenv
import os
import json

load_dotenv()

client = anthropic.Anthropic(
    api_key=os.getenv('ANTHROPIC_API_KEY')
)

def classify_email(subject, sender, body):

    prompt = f"""
You are an AI email assistant. Read the email below and classify it.

Email Details:
- From: {sender}
- Subject: {subject}
- Body: {body}

Classify this email into EXACTLY ONE of these categories:

1. SCHEDULING_REQUEST — someone wants to schedule a new meeting
   Example: "Can we meet this week?", "Please schedule a call"

2. AVAILABILITY_REPLY — someone is sharing their free time slots
   Example: "I'm free Thursday 3pm", "Monday after 2pm works for me"

3. UPDATE_REQUEST — someone wants a status update on a topic
   Example: "What's the latest on Project X?", "Any updates?"

4. IRRELEVANT — anything else, spam, wrong email, auto-replies
   Example: "What's the wifi password?", "Out of office reply"

Also extract:
- participant_names: list of people mentioned (empty list if none)
- topic: what the meeting or update is about (null if unclear)

Reply in this EXACT JSON format, nothing else, no extra text:
{{
  "intent": "SCHEDULING_REQUEST",
  "confidence": "high",
  "participant_names": ["Rahul", "Ananya", "Dev"],
  "topic": "sprint planning meeting",
  "reasoning": "one line explanation of why you chose this"
}}
"""

    response = client.messages.create(
        model='claude-haiku-4-5-20251001',
        max_tokens=500,
        messages=[
            {'role': 'user', 'content': prompt}
        ]
    )

    # Get the text response
    text = response.content[0].text.strip()

    # Clean response — remove markdown if present
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    text = text.strip()

    # Parse JSON
    result = json.loads(text)
    return result


# Test it
if __name__ == "__main__":

    print("=== TEST 1: Scheduling Request ===")
    result = classify_email(
        subject="Team meeting this week",
        sender="priya@gmail.com",
        body="Hi, can you please schedule a 1 hour sprint planning meeting between me, Rahul, Dev and Ananya sometime this week?"
    )
    print(f"Intent:       {result['intent']}")
    print(f"Confidence:   {result['confidence']}")
    print(f"Participants: {result['participant_names']}")
    print(f"Topic:        {result['topic']}")
    print(f"Reasoning:    {result['reasoning']}")
    print()

    print("=== TEST 2: Availability Reply ===")
    result = classify_email(
        subject="Re: Team meeting this week",
        sender="rahul@gmail.com",
        body="Hi, I am free on Wednesday after 2pm or Thursday morning before noon. Friday doesn't work for me."
    )
    print(f"Intent:       {result['intent']}")
    print(f"Confidence:   {result['confidence']}")
    print(f"Participants: {result['participant_names']}")
    print(f"Topic:        {result['topic']}")
    print(f"Reasoning:    {result['reasoning']}")
    print()

    print("=== TEST 3: Update Request ===")
    result = classify_email(
        subject="Q2 Roadmap status",
        sender="sara@gmail.com",
        body="Hey, what is the current status of the Q2 roadmap discussion? Any decisions made so far?"
    )
    print(f"Intent:       {result['intent']}")
    print(f"Confidence:   {result['confidence']}")
    print(f"Participants: {result['participant_names']}")
    print(f"Topic:        {result['topic']}")
    print(f"Reasoning:    {result['reasoning']}")
    print()

    print("=== TEST 4: Irrelevant ===")
    result = classify_email(
        subject="Wifi password",
        sender="someone@gmail.com",
        body="Hey what is the wifi password for the office?"
    )
    print(f"Intent:       {result['intent']}")
    print(f"Confidence:   {result['confidence']}")
    print(f"Participants: {result['participant_names']}")
    print(f"Topic:        {result['topic']}")
    print(f"Reasoning:    {result['reasoning']}")
    print()

    print("=== TEST 5: Auto Reply ===")
    result = classify_email(
        subject="Out of office: Re: Team meeting",
        sender="dev@gmail.com",
        body="I am out of office until March 25th. This is an automated reply."
    )
    print(f"Intent:       {result['intent']}")
    print(f"Confidence:   {result['confidence']}")
    print(f"Participants: {result['participant_names']}")
    print(f"Topic:        {result['topic']}")
    print(f"Reasoning:    {result['reasoning']}")