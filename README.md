# Automated Email Forwarder

This application automatically forwards emails sent to specific aliases (e.g., `you+alias@gmail.com`) to their mapped personal destination emails. It features a simple web dashboard to manage mappings and a permanent background worker that checks for unread emails every 60 seconds.

## Prerequisites

Before running this application, your PC must have installed:
1. **Python 3.9+** (Make sure to check "Add Python to PATH" during installation)

## Installation & Setup

1. **Open a Terminal** (Command Prompt or PowerShell) and navigate to this folder.
2. **Install the required libraries** by running:
   ```bash
   pip install -r requirements.txt
   ```
3. **Start the application** by running:
   ```bash
   python app.py
   ```
   *(Keep this terminal window open! If you close it, the background email-checker will stop).*

## Using the Dashboard

Once the app is running in your terminal, open your web browser and go to:
👉 **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

You will see the configuration dashboard where you can add accounts and mappings.

### How to Add a User Account
To allow the script to read and forward emails on behalf of a Gmail account, you must enter their credentials. Because of Google's security policies, **you cannot use your normal password**.

**Step 1: Enable IMAP on the Gmail Account**
1. Open Gmail -> Settings (Gear Icon) -> **See All Settings**.
2. Click the **Forwarding and POP/IMAP** tab.
3. If IMAP is disabled, select **Enable IMAP** and click **Save Changes** at the bottom.

**Step 2: Generate an App Password**
1. Go to your [Google Account Security Settings](https://myaccount.google.com/security).
2. Ensure **2-Step Verification** is turned ON.
3. Click here to go to the App Passwords page: [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).
4. Select "Mail" and "Windows Computer", then click **Generate**.
5. Copy the 16-letter code inside the yellow box.

**Step 3: Enter Credentials on the Dashboard**
1. Type the main Gmail Address.
2. Paste the 16-letter App Password you just generated.
3. Enter your Alias Mapping list in strict JSON format.

## Creating the JSON Mapping

Your "Alias Mapping" decides where incoming emails go. The format must be valid JSON:
```json
{
  "project.member1@company.ai": "personal1@gmail.com",
  "project.member2@company.ai": "personal2@gmail.com"
}
```

## How It Works in the Background
Every 60 seconds, the app logs into all registered accounts via IMAP behind the scenes.
- It finds all **UNREAD** emails.
- It checks if the `To:` address matches an alias in the JSON mapping.
- If it matches, it automatically securely forwards the email via SMTP to the target address, carrying over the body and attachments, and marks the original email as **READ** so it isn't forwarded twice.
- You can watch the "Recent Activity Logs" magically update on the Web Dashboard whenever an email is successfully forwarded or skipped.

## Docker Deployment (Optional)
If you want to host this on a virtual machine or cloud server instead of running it on a local PC, you can use Docker.
```bash
docker-compose up -d --build
```
