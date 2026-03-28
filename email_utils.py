import imaplib
import smtplib
import email
from email.message import EmailMessage
from email.policy import default
import json
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def process_emails_for_user(user_email, app_password, mapping_json_str):
    run_logs = []
    try:
        mapping = json.loads(mapping_json_str)
    except Exception as e:
        msg = f"Failed to parse mapping for {user_email}: {e}"
        logging.error(msg)
        run_logs.append(("ERROR", msg))
        return run_logs

    if not mapping:
        return run_logs

    try:
        # Connect to IMAP
        imap = imaplib.IMAP4_SSL("imap.gmail.com")
        imap.login(user_email, app_password)
        imap.select("inbox")

        # Search for unread emails
        status, messages = imap.search(None, "UNSEEN")
        if status != "OK":
            msg = f"Failed to search emails for {user_email}"
            logging.error(msg)
            run_logs.append(("ERROR", msg))
            return run_logs

        email_ids = messages[0].split()
        if not email_ids:
            logging.info(f"No new emails for {user_email}")
            imap.logout()
            return run_logs

        # Connect to SMTP for forwarding
        smtp = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        smtp.login(user_email, app_password)

        for e_id in email_ids:
            res, msg_data = imap.fetch(e_id, "(RFC822)")
            if res != "OK":
                continue

            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    # Parse the raw email bytes
                    msg = email.message_from_bytes(response_part[1], policy=default)
                    
                    to_header = msg.get("To", "")
                    
                    # Clean and extract just the email address if formatted like "Name <email@domain.com>"
                    # Basic extraction, mapping should ideally match exactly or substring
                    target_forward = None
                    for alias, target in mapping.items():
                        if alias.lower() in to_header.lower():
                            target_forward = target
                            break

                    if target_forward:
                        msg_log = f"Forwarding email sent to {to_header} -> {target_forward}"
                        logging.info(msg_log)
                        
                        # Strip headers we want to replace
                        del msg['To']
                        del msg['From']
                        del msg['Reply-To']
                        del msg['Return-Path']
                        del msg['Delivered-To']

                        msg['To'] = target_forward
                        # We must send FROM the authenticated user
                        msg['From'] = user_email 
                        
                        # Add a flag to indicate it was auto-forwarded
                        original_subject = msg.get('Subject', '')
                        if 'Subject' in msg:
                            del msg['Subject']
                        msg['Subject'] = f"FWD: {original_subject}"
                        
                        try:
                            smtp.send_message(msg)
                            # Mark as seen in IMAP
                            imap.store(e_id, '+FLAGS', '\\Seen')
                            logging.info(f"Successfully forwarded to {target_forward}")
                            run_logs.append(("FORWARDED", msg_log))
                        except Exception as e:
                            err_msg = f"Failed to forward email for {user_email} to {target_forward}: {e}"
                            logging.error(err_msg)
                            run_logs.append(("ERROR", err_msg))
                    else:
                        skip_msg = f"Skipped email to {to_header}. No mapping found."
                        logging.info(skip_msg)
                        run_logs.append(("SKIPPED", skip_msg))
                        # We do not mark as seen if it wasn't for an alias, so normal email client can see it unread,
                        # OR we could mark it seen. Depending on preference. 
                        # We'll leave it unseen if it didn't match an alias so the normal owner can still read it.

        smtp.quit()
        imap.close()
        imap.logout()

    except Exception as e:
        err_msg = f"Error processing emails for {user_email}: {e}"
        logging.error(err_msg)
        run_logs.append(("ERROR", err_msg))

    return run_logs
