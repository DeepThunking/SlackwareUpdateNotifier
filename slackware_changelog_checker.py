import requests
import os
import subprocess

# --- Configuration ---
CHANGELOG_URL = "https://ftp.osuosl.org/pub/slackware/slackware64-current/ChangeLog.txt"
LOCAL_FILE = "/home/andrew/Scripts/last_changelog_check.txt"

def get_latest_entry(content, num_lines=10):
    """Extracts the first few lines of the changelog to represent the latest entry."""
    blocks = content.split('+--------------------------+')
    if len(blocks) > 1:
        latest_block = next((b.strip() for b in blocks if b.strip()), '')
        return latest_block
    return '\n'.join(content.splitlines()[:num_lines])

def send_kde_notification(title, message):
    try:
        subprocess.run(['notify-send', title, message], check=True)
    except FileNotFoundError:
        print("Error: notify-send command not found. Ensure it is installed.")
    except subprocess.CalledProcessError as e:
        print(f"Error sending notification: {e}")

def check_for_updates():
    try:
        response = requests.get(CHANGELOG_URL)
        response.raise_for_status()
        new_content = response.text

        new_entry = get_latest_entry(new_content)

        old_entry = ""
        if os.path.exists(LOCAL_FILE):
            with open(LOCAL_FILE, 'r') as f:
                old_entry = f.read()

        if new_entry != old_entry:
            print("Changelog update detected!")
            
            title = "Slackware-current Update!"
            message = "New entry detected in ChangeLog.txt. Check the details."
            
            snippet = new_entry.splitlines()[0] if new_entry else "Check details online."
            full_message = f"{message}\n\nSnippet: {snippet}"
            
            send_kde_notification(title, full_message)
            
            with open(LOCAL_FILE, 'w') as f:
                f.write(new_entry)
        else:
            print("No new updates detected.")

    except requests.exceptions.RequestException as e:
        print(f"Error fetching changelog: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    check_for_updates()