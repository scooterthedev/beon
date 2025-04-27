import os
import schedule
import time
from datetime import datetime, timedelta
import pytz
from github import Github
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from dotenv import load_dotenv

load_dotenv()

github_token = os.getenv('GITHUB_TOKEN')
github_client = Github(github_token)
slack_token = os.getenv('SLACK_BOT_TOKEN')
slack_client = WebClient(token=slack_token)

def get_todays_commits(username):
    est = pytz.timezone('US/Eastern')
    now = datetime.now(est)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    user = github_client.get_user(username)
    events = user.get_events()
    
    for event in events:
        if event.type == 'PushEvent':
            event_time = event.created_at.replace(tzinfo=pytz.UTC).astimezone(est)
            if event_time >= today_start:
                return True
    return False

def send_slack_reminder():
    username = os.getenv('GITHUB_USERNAME')
    channel = os.getenv('SLACK_CHANNEL')
    
    if not get_todays_commits(username):
        try:
            message = f"You haven't made any GitHub commits today! GET ON THE GRIND to have at least one commit every day!"
            slack_client.chat_postMessage(
                channel=channel,
                text=message
            )
        except SlackApiError as e:
            print(f"Error sending message: {e}")

def main():
    schedule.every().day.at("18:00").do(send_slack_reminder)
    
    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == "__main__":
    main() 