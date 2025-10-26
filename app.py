# from flask import Flask, request, jsonify, redirect, session
# from database import Database
# from google.auth.transport.requests import Request
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart
# from flask_cors import CORS
# import os
# import csv
# import base64
# import time
# import smtplib
# import atexit
# from google_auth_oauthlib.flow import Flow
# from googleapiclient.discovery import build
# from apscheduler.schedulers.background import BackgroundScheduler
# from apscheduler.triggers.date import DateTrigger
# from datetime import datetime
# import json

# app = Flask(__name__)
# CORS(app)

# # Add secret key for session management
# app.secret_key = 'akshitha_mass_mailing_app_secret_key_2024_xyz123'

# os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'
# os.environ['OAUTHLIB_RELAX_TOKEN_SCOPE'] = '1'

# db = Database()

# # Google OAuth2 configuration
# CLIENT_SECRETS_FILE = "google_credentials.json"
# SCOPES = [
#     "openid",
#     "https://www.googleapis.com/auth/userinfo.email",
#     "https://www.googleapis.com/auth/userinfo.profile",
#     "https://www.googleapis.com/auth/gmail.send",
# ]
# REDIRECT_URI = "http://localhost:5000/callback"

# # Scheduler Setup - FIXED
# scheduler = BackgroundScheduler()
# scheduler.start()

# # Add shutdown hook to stop scheduler
# atexit.register(lambda: scheduler.shutdown())

# # Store completed jobs for notification
# completed_jobs = {}

# # Register User
# @app.route("/register", methods=["POST"])
# def register():
#     data = request.json
#     username = data.get("username")
#     email = data.get("email")
#     password = data.get("password")
#     status = data.get("status")
#     role = data.get("role")
#     response, status_code = db.register_user(username, email, password, status, role)
#     return jsonify(response), status_code

# # Login User
# @app.route("/login", methods=["POST"])
# def login():
#     data = request.json
#     email = data.get("email")
#     password = data.get("password")
#     role = data.get("role")
#     status = data.get("status")
#     result, status_code = db.verify_user(email, password, role, status)
#     return jsonify(result), status_code

# # Check if email is already verified
# @app.route("/check_verification/<email>", methods=["GET"])
# def check_verification(email):
#     try:
#         # Check if credentials exist for this email
#         final, credentials = db.get_credentials_from_db_for_gmail(email)
#         if credentials:
#             return jsonify({"verified": True}), 200
#         else:
#             return jsonify({"verified": False}), 200
#     except Exception as e:
#         return jsonify({"verified": False, "error": str(e)}), 500

# # Google OAuth Flow
# @app.route("/verify_email")
# def gmail_login():
#     flow = Flow.from_client_secrets_file(
#         CLIENT_SECRETS_FILE, 
#         scopes=SCOPES
#     )
#     flow.redirect_uri = REDIRECT_URI
#     authorization_url, state = flow.authorization_url(
#         access_type="offline",
#         include_granted_scopes="true",
#         prompt="consent"  # Force consent to show all permissions
#     )
#     session['oauth_state'] = state
#     return redirect(authorization_url)

# # Google OAuth Callback
# @app.route("/callback")
# def callback():
#     try:
#         flow = Flow.from_client_secrets_file(
#             CLIENT_SECRETS_FILE, 
#             scopes=SCOPES
#         )
#         flow.redirect_uri = REDIRECT_URI
        
#         authorization_response = request.url
#         flow.fetch_token(authorization_response=authorization_response)

#         credentials = flow.credentials
#         service = build("oauth2", "v2", credentials=credentials)
#         user_info = service.userinfo().get().execute()
        
#         user_email = user_info["email"]

#         # Store credentials in the database
#         db.store_credentials_for_gmail(user_email, credentials, "enabled", 0)

#         return redirect('http://localhost:8501/?page=send_mass_mail&verified=true')
    
#     except Exception as e:
#         print(f"OAuth Error: {str(e)}")
#         return redirect(f'http://localhost:8501/?page=email_verification&error={str(e)}')

# # Wrappers that keep your send_* functions unchanged but track completion
# def _run_gmail_job(job_id, sender_email, recipients, subject, body, cc, bcc):
#     try:
#         resp, code = send_gmail(sender_email, recipients, subject, body, cc, bcc)
#         status = "success" if code == 200 else "failed"
#         msg = resp.get("message", "Completed")
#     except Exception as e:
#         status, msg = "failed", f"Error: {e}"
#     completed_jobs[job_id] = {"status": status, "message": msg, "timestamp": datetime.now().isoformat()}

# def _run_smtp_job(job_id, sender_email, smtp_password, recipients, subject, body, cc, bcc, smtp_server, smtp_port):
#     try:
#         resp, code = send_smtp(sender_email, smtp_password, recipients, subject, body, cc, bcc, smtp_server, smtp_port)
#         status = "success" if code == 200 else "failed"
#         msg = resp.get("message", "Completed")
#     except Exception as e:
#         status, msg = "failed", f"Error: {e}"
#     completed_jobs[job_id] = {"status": status, "message": msg, "timestamp": datetime.now().isoformat()}

# # Send Mass Mail - schedule via wrappers and return job_id
# @app.route("/send_mass_mail", methods=["POST"])
# def send_mass_mail():
#     email_service = request.form.get("email_service")  # "Gmail" or "SMTP"
#     sender_email = request.form.get("sender_email")
#     subject = request.form.get("subject")
#     body = request.form.get("body")
#     csv_file = request.files.get("csv_file")
#     send_time = request.form.get("send_time")
#     cc = request.form.get("cc", "")
#     bcc = request.form.get("bcc", "")

#     smtp_password = request.form.get("smtp_password", "")
#     smtp_server = request.form.get("smtp_server", "smtp.gmail.com")
#     smtp_port = request.form.get("smtp_port", "587")

#     schedule_time = None
#     if send_time and send_time.strip():
#         try:
#             schedule_time = datetime.strptime(send_time.strip(), "%Y-%m-%d %H:%M:%S")
#             if schedule_time <= datetime.now():
#                 return jsonify({"error": "Schedule time must be in the future."}), 400
#         except ValueError:
#             return jsonify({"error": "Invalid date format. Use YYYY-MM-DD HH:MM:SS"}), 400

#     recipients = []
#     if csv_file:
#         try:
#             csv_file.seek(0)
#             csv_reader = csv.reader(csv_file.read().decode("utf-8").splitlines())
#             header = next(csv_reader, None)
#             if header and header and '@' in header[0]:
#                 recipients.append(header[0].strip())
#             for row in csv_reader:
#                 if row and row[0].strip():
#                     recipients.append(row[0].strip())
#         except Exception as e:
#             return jsonify({"error": f"Error processing CSV file: {e}"}), 400

#     if not recipients:
#         return jsonify({"error": "No recipients found in CSV file."}), 400

#     try:
#         if email_service == "Gmail":
#             if schedule_time:
#                 job_id = f"gmail_{int(time.time())}"
#                 scheduler.add_job(
#                     func=_run_gmail_job,
#                     trigger=DateTrigger(run_date=schedule_time),
#                     args=[job_id, sender_email, recipients, subject, body, cc, bcc],
#                     id=job_id,
#                     name=f"Gmail to {len(recipients)} recipients",
#                     misfire_grace_time=3600
#                 )
#                 return jsonify({
#                     "message": f"Email scheduled for {schedule_time.strftime('%Y-%m-%d %H:%M:%S')}",
#                     "job_id": job_id,
#                     "recipients_count": len(recipients)
#                 }), 202
#             else:
#                 resp, code = send_gmail(sender_email, recipients, subject, body, cc, bcc)
#                 return jsonify(resp), code

#         elif email_service == "SMTP":
#             if schedule_time:
#                 job_id = f"smtp_{int(time.time())}"
#                 scheduler.add_job(
#                     func=_run_smtp_job,
#                     trigger=DateTrigger(run_date=schedule_time),
#                     args=[job_id, sender_email, smtp_password, recipients, subject, body, cc, bcc, smtp_server, smtp_port],
#                     id=job_id,
#                     name=f"SMTP to {len(recipients)} recipients",
#                     misfire_grace_time=3600
#                 )
#                 return jsonify({
#                     "message": f"Email scheduled for {schedule_time.strftime('%Y-%m-%d %H:%M:%S')}",
#                     "job_id": job_id,
#                     "recipients_count": len(recipients)
#                 }), 202
#             else:
#                 resp, code = send_smtp(sender_email, smtp_password, recipients, subject, body, cc, bcc, smtp_server, smtp_port)
#                 return jsonify(resp), code
#         else:
#             return jsonify({"error": "Invalid email service selected."}), 400
#     except Exception as e:
#         return jsonify({"error": f"Error sending emails: {e}"}), 500

# # List only pending jobs (for cancel UI)
# @app.route("/scheduled_jobs", methods=["GET"])
# def get_scheduled_jobs():
#     jobs = []
#     now = datetime.now()
#     for job in scheduler.get_jobs():
#         if job.next_run_time and job.next_run_time > now:
#             jobs.append({
#                 "id": job.id,
#                 "name": job.name,
#                 "next_run_time": job.next_run_time.strftime("%Y-%m-%d %H:%M:%S"),
#             })
#     return jsonify({"jobs": jobs}), 200

# # Cancel a pending job
# @app.route("/cancel_job/<job_id>", methods=["DELETE"])
# def cancel_job(job_id):
#     try:
#         scheduler.remove_job(job_id)
#         return jsonify({"message": "Scheduled job cancelled"}), 200
#     except Exception as e:
#         return jsonify({"error": f"Failed to cancel: {e}"}), 404

# # Check status of a scheduled job (for top message)
# @app.route("/job_status/<job_id>", methods=["GET"])
# def job_status(job_id):
#     if job_id in completed_jobs:
#         return jsonify(completed_jobs[job_id]), 200
#     # still pending?
#     if any(j.id == job_id for j in scheduler.get_jobs()):
#         return jsonify({"status": "pending"}), 200
#     # finished but no record -> treat as success fallback
#     return jsonify({"status": "unknown"}), 200

# # Clear top notification
# @app.route("/clear_notification/<job_id>", methods=["DELETE"])
# def clear_notification(job_id):
#     if job_id in completed_jobs:
#         del completed_jobs[job_id]
#         return jsonify({"message": "Cleared"}), 200
#     return jsonify({"message": "No notification"}), 404

# # Send Gmail - UPDATED to track completion
# def send_gmail(sender_email, recipients, subject, body, cc="", bbc="", job_id=None):
#     final, credentials = db.get_credentials_from_db_for_gmail(sender_email)
    
#     if not credentials:
#         if job_id:
#             print(f"[Job {job_id}] Failed: User not authenticated")
#             completed_jobs[job_id] = {"status": "failed", "message": "User not authenticated"}
#         return {"message": "User not Authenticated or Email Disabled"}, 403
    
#     if credentials.expired and credentials.refresh_token:
#         try:
#             credentials.refresh(Request())
#             db.store_credentials_for_gmail(sender_email, credentials, "enabled", final)
#         except Exception as e:
#             if job_id:
#                 print(f"[Job {job_id}] Token refresh failed: {e}")
#                 completed_jobs[job_id] = {"status": "failed", "message": f"Token refresh failed: {e}"}
#             return {"message": f"Failed to refresh credentials: {str(e)}"}, 401
    
#     try:
#         service = build("gmail", "v1", credentials=credentials)
#         success_count = 0
        
#         for recipient in recipients:
#             message = create_message("me", recipient, subject, body, cc, bbc)
#             try:
#                 sent_message = service.users().messages().send(userId="me", body=message).execute()
#                 message_id = sent_message.get("id")
                
#                 status = "SENT"
#                 success_count += 1
#                 db.insert_email_status(recipient, "gmail", message_id, status)

#             except Exception as e:
#                 db.insert_email_status(recipient, "gmail", None, "FAILED")
#                 print(f"Failed to send to {recipient}: {e}")
        
#         db.put_delivery_score(sender_email, success_count)
        
#         if job_id:
#             print(f"[Job {job_id}] ✅ Completed: {success_count}/{len(recipients)} emails sent")
#             completed_jobs[job_id] = {
#                 "status": "success",
#                 "message": f"✅ Scheduled emails sent! {success_count}/{len(recipients)} delivered via Gmail",
#                 "timestamp": datetime.now().isoformat()
#             }
        
#         return {"message": f"Emails sent! {success_count}/{len(recipients)} delivered."}, 200
    
#     except Exception as e:
#         if job_id:
#             print(f"[Job {job_id}] ❌ Error: {e}")
#             completed_jobs[job_id] = {"status": "failed", "message": f"Failed: {str(e)}"}
#         return {"message": f"Failed to send email: {str(e)}"}, 400

# # Send SMTP - UPDATED to track completion
# def send_smtp(sender_email, password, recipients, subject, body, cc="", bcc="", smtp_server="smtp.gmail.com", smtp_port="587", job_id=None):
#     try:
#         server = smtplib.SMTP(smtp_server, int(smtp_port))
#         server.starttls()
#         server.login(sender_email, password)
        
#         success_count = 0
        
#         for recipient in recipients:
#             try:
#                 msg = MIMEMultipart()
#                 msg['From'] = sender_email
#                 msg['To'] = recipient
#                 msg['Subject'] = subject
                
#                 if cc:
#                     msg['Cc'] = cc
#                 if bcc:
#                     msg['Bbc'] = bbc
                
#                 msg.attach(MIMEText(body, 'plain'))
                
#                 server.send_message(msg)
#                 success_count += 1
#                 db.insert_email_status(recipient, "smtp", None, "SENT")
                
#             except Exception as e:
#                 db.insert_email_status(recipient, "smtp", None, "FAILED")
#                 print(f"Failed to send to {recipient}: {e}")
        
#         server.quit()
        
#         if job_id:
#             print(f"[Job {job_id}] ✅ Completed: {success_count}/{len(recipients)} emails sent via SMTP")
#             completed_jobs[job_id] = {
#                 "status": "success",
#                 "message": f"✅ Scheduled emails sent! {success_count}/{len(recipients)} delivered via SMTP",
#                 "timestamp": datetime.now().isoformat()
#             }
        
#         return {"message": f"Emails sent via SMTP! {success_count}/{len(recipients)} delivered."}, 200
        
#     except Exception as e:
#         if job_id:
#             print(f"[Job {job_id}] ❌ SMTP Error: {e}")
#             completed_jobs[job_id] = {"status": "failed", "message": f"SMTP Error: {str(e)}"}
#         return {"message": f"SMTP Error: {str(e)}"}, 400

# # Create Message
# def create_message(sender, to, subject, body, cc="", bcc=""):
#     message = MIMEText(body)
#     message["to"] = to
#     message["from"] = sender
#     message["subject"] = subject
#     if cc:
#         message["cc"] = cc
#     if bcc:
#         message["bcc"] = bbc
#     raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
#     return {"raw": raw_message}

# # Initialize Default Templates
# @app.route("/initialize_templates", methods=["POST"])
# def initialize_templates():
#     try:
#         default_templates = [
#             {
#                 "name": "Diwali Festival Greeting",
#                 "subject": "🪔 Happy Diwali! Wishing You Joy and Prosperity 🪔",
#                 "body": """Dear [Name],

# Wishing you and your family a very Happy Diwali! May this festival of lights bring joy, prosperity, and success to your life.

# May the divine light of Diwali spread into your life peace, prosperity, happiness, and good health.

# Warm regards,
# [Your Name]"""
#             },
#             {
#                 "name": "Christmas Festival Greeting",
#                 "subject": "🎄 Merry Christmas and Happy Holidays! 🎅",
#                 "body": """Dear [Name],

# Wishing you a Merry Christmas and a Happy New Year! May this festive season bring you joy, peace, and happiness.

# May your holidays be filled with laughter, love, and warmth.

# Best wishes,
# [Your Name]"""
#             },
#             {
#                 "name": "New Year Greeting",
#                 "subject": "🎉 Happy New Year 2025! 🎊",
#                 "body": """Dear [Name],

# Happy New Year! Wishing you a year filled with success, happiness, and prosperity.

# May all your dreams come true in 2025!

# Warm regards,
# [Your Name]"""
#             },
#             {
#                 "name": "Official Meeting Invitation",
#                 "subject": "Invitation to Official Meeting - [Date]",
#                 "body": """Dear [Name],

# You are cordially invited to attend an official meeting scheduled on [Date] at [Time] in [Location/Online Link].

# Agenda:
# 1. [Topic 1]
# 2. [Topic 2]
# 3. [Topic 3]

# Please confirm your attendance at your earliest convenience.

# Best regards,
# [Your Name]
# [Your Position]"""
#             },
#             {
#                 "name": "Product Launch Announcement",
#                 "subject": "🚀 Exciting News: New Product Launch!",
#                 "body": """Dear [Name],

# We are thrilled to announce the launch of our latest product: [Product Name]!

# Key Features:
# ✨ [Feature 1]
# ✨ [Feature 2]
# ✨ [Feature 3]

# Visit our website to learn more and get exclusive early-bird offers.

# Thank you for your continued support!

# Best regards,
# [Your Company Name]"""
#             },
#             {
#                 "name": "Job Interview Invitation",
#                 "subject": "Interview Invitation - [Position] at [Company]",
#                 "body": """Dear [Name],

# Thank you for applying for the position of [Position] at [Company Name].

# We are pleased to invite you for an interview on [Date] at [Time].

# Location: [Address/Online Meeting Link]

# Please bring the following documents:
# - Resume
# - ID Proof
# - Educational Certificates

# We look forward to meeting you!

# Best regards,
# HR Team
# [Company Name]"""
#             }
#         ]
        
#         for template in default_templates:
#             db.create_email_template(template["name"], template["subject"], template["body"])
        
#         return jsonify({"message": "Default templates initialized successfully!"}), 200
#     except Exception as e:
#         return jsonify({"error": str(e)}), 500

# # Delete User
# @app.route("/delete_user/<user_id>", methods=["DELETE"])
# def delete_user(user_id):
#     result, status_code = db.delete_user(user_id)
#     return jsonify(result), status_code

# # Update User Status
# @app.route("/update_user_status/<user_id>", methods=["PUT"])
# def update_user_status(user_id):
#     data = request.json
#     status = data.get("status")
#     if status not in ["enabled", "disabled"]:
#         return jsonify({"error": "Invalid status"}), 400
#     result, status_code = db.update_user_status(user_id, status)
#     return jsonify(result), status_code

# # Create Template
# @app.route("/create_template", methods=["POST"])
# def create_template():
#     data = request.get_json()
#     name = data.get('name')
#     subject = data.get('subject')
#     body = data.get('body')

#     if not name or not subject or not body:
#         return jsonify({"error": "All fields (name, subject, body) are required!"}), 400
    
#     result, status_code = db.create_email_template(name, subject, body)
#     return jsonify(result), status_code

# # Delete Template
# @app.route('/delete_template/<int:template_id>', methods=['DELETE'])
# def delete_template(template_id):
#     try:
#         result, status_code = db.delete_email_template(template_id)
#         return jsonify(result), status_code
#     except Exception as e:
#         return jsonify({"error": str(e)}), 500

# # Update Template
# @app.route('/update_template/<int:template_id>', methods=['PUT'])
# def update_template(template_id):
#     data = request.get_json()
#     subject = data.get('subject')
#     body = data.get('body')

#     if not (subject or body):
#         return jsonify({"error": "At least one field (subject, body) must be provided!"}), 400
    
#     result, status_code = db.update_email_template(template_id, subject, body)
#     return jsonify(result), status_code

# # Get Templates
# @app.route('/get_templates', methods=['GET'])
# def get_templates():
#     try:
#         response = db.get_email_templates()
#         return jsonify(response), 200
#     except Exception as e:
#         return jsonify({"error": str(e)}), 500

# # Dashboard Statistics
# @app.route("/dashboard_statistics", methods=["GET"])
# def dashboard_statistics():
#     stats = db.get_dashboard_statistics()
#     return jsonify(stats), 200

# # OAuth Emails
# @app.route("/oauth_emails", methods=["GET"])
# def oauth_emails():
#     try:
#         emails = db.get_oauth_emails()
#         return jsonify(emails), 200
#     except Exception as e:
#         return jsonify({"error": str(e)}), 500

# if __name__ == "__main__":
#     app.run(port=5000, debug=True)
from flask import Flask, request, jsonify, redirect, session
from database import Database
from google.auth.transport.requests import Request
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask_cors import CORS
import os
import csv
import base64
import time
import smtplib
import atexit
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.date import DateTrigger
from datetime import datetime
import json

app = Flask(__name__)
CORS(app)

app.secret_key = 'akshitha_mass_mailing_app_secret_key_2024_xyz123'

os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'
os.environ['OAUTHLIB_RELAX_TOKEN_SCOPE'] = '1'

db = Database()

CLIENT_SECRETS_FILE = "google_credentials.json"
SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/gmail.send",
]
REDIRECT_URI = "http://localhost:5000/callback"

scheduler = BackgroundScheduler()
scheduler.start()

atexit.register(lambda: scheduler.shutdown())

completed_jobs = {}

@app.route("/register", methods=["POST"])
def register():
    data = request.json
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    status = data.get("status")
    role = data.get("role")
    response, status_code = db.register_user(username, email, password, status, role)
    return jsonify(response), status_code

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")
    role = data.get("role")
    status = data.get("status")
    result, status_code = db.verify_user(email, password, role, status)
    return jsonify(result), status_code

@app.route("/check_verification/<email>", methods=["GET"])
def check_verification(email):
    try:
        final, credentials = db.get_credentials_from_db_for_gmail(email)
        if credentials:
            return jsonify({"verified": True}), 200
        else:
            return jsonify({"verified": False}), 200
    except Exception as e:
        return jsonify({"verified": False, "error": str(e)}), 500

@app.route("/verify_email")
def gmail_login():
    flow = Flow.from_client_secrets_file(
        CLIENT_SECRETS_FILE, 
        scopes=SCOPES
    )
    flow.redirect_uri = REDIRECT_URI
    authorization_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent"
    )
    session['oauth_state'] = state
    return redirect(authorization_url)

@app.route("/callback")
def callback():
    try:
        flow = Flow.from_client_secrets_file(
            CLIENT_SECRETS_FILE, 
            scopes=SCOPES
        )
        flow.redirect_uri = REDIRECT_URI
        
        authorization_response = request.url
        flow.fetch_token(authorization_response=authorization_response)

        credentials = flow.credentials
        service = build("oauth2", "v2", credentials=credentials)
        user_info = service.userinfo().get().execute()
        
        user_email = user_info["email"]

        db.store_credentials_for_gmail(user_email, credentials, "enabled", 0)

        return redirect('http://localhost:8501/?page=send_mass_mail&verified=true')
    
    except Exception as e:
        print(f"OAuth Error: {str(e)}")
        return redirect(f'http://localhost:8501/?page=email_verification&error={str(e)}')

def _run_gmail_job(job_id, sender_email, recipients, subject, body, cc, bcc):
    try:
        resp, code = send_gmail(sender_email, recipients, subject, body, cc, bcc, job_id)
        status = "success" if code == 200 else "failed"
        msg = resp.get("message", "Completed")
    except Exception as e:
        status, msg = "failed", f"Error: {e}"
    completed_jobs[job_id] = {"status": status, "message": msg, "timestamp": datetime.now().isoformat()}

def _run_smtp_job(job_id, sender_email, smtp_password, recipients, subject, body, cc, bcc, smtp_server, smtp_port):
    try:
        resp, code = send_smtp(sender_email, smtp_password, recipients, subject, body, cc, bcc, smtp_server, smtp_port, job_id)
        status = "success" if code == 200 else "failed"
        msg = resp.get("message", "Completed")
    except Exception as e:
        status, msg = "failed", f"Error: {e}"
    completed_jobs[job_id] = {"status": status, "message": msg, "timestamp": datetime.now().isoformat()}

@app.route("/send_mass_mail", methods=["POST"])
def send_mass_mail():
    email_service = request.form.get("email_service")
    sender_email = request.form.get("sender_email")
    subject = request.form.get("subject")
    body = request.form.get("body")
    csv_file = request.files.get("csv_file")
    send_time = request.form.get("send_time")
    cc = request.form.get("cc", "")
    bcc = request.form.get("bcc", "")

    smtp_password = request.form.get("smtp_password", "")
    smtp_server = request.form.get("smtp_server", "smtp.gmail.com")
    smtp_port = request.form.get("smtp_port", "587")

    schedule_time = None
    if send_time and send_time.strip():
        try:
            schedule_time = datetime.strptime(send_time.strip(), "%Y-%m-%d %H:%M:%S")
            if schedule_time <= datetime.now():
                return jsonify({"error": "Schedule time must be in the future."}), 400
        except ValueError:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD HH:MM:SS"}), 400

    recipients = []
    if csv_file:
        try:
            csv_file.seek(0)
            csv_reader = csv.reader(csv_file.read().decode("utf-8").splitlines())
            header = next(csv_reader, None)
            if header and header and '@' in header[0]:
                recipients.append(header[0].strip())
            for row in csv_reader:
                if row and row[0].strip():
                    recipients.append(row[0].strip())
        except Exception as e:
            return jsonify({"error": f"Error processing CSV file: {e}"}), 400

    if not recipients:
        return jsonify({"error": "No recipients found in CSV file."}), 400

    try:
        if email_service == "Gmail":
            if schedule_time:
                job_id = f"gmail_{int(time.time())}"
                scheduler.add_job(
                    func=_run_gmail_job,
                    trigger=DateTrigger(run_date=schedule_time),
                    args=[job_id, sender_email, recipients, subject, body, cc, bcc],
                    id=job_id,
                    name=f"Gmail to {len(recipients)} recipients",
                    misfire_grace_time=3600
                )
                return jsonify({
                    "message": f"Email scheduled for {schedule_time.strftime('%Y-%m-%d %H:%M:%S')}",
                    "job_id": job_id,
                    "recipients_count": len(recipients)
                }), 202
            else:
                resp, code = send_gmail(sender_email, recipients, subject, body, cc, bcc)
                return jsonify(resp), code

        elif email_service == "SMTP":
            if schedule_time:
                job_id = f"smtp_{int(time.time())}"
                scheduler.add_job(
                    func=_run_smtp_job,
                    trigger=DateTrigger(run_date=schedule_time),
                    args=[job_id, sender_email, smtp_password, recipients, subject, body, cc, bcc, smtp_server, smtp_port],
                    id=job_id,
                    name=f"SMTP to {len(recipients)} recipients",
                    misfire_grace_time=3600
                )
                return jsonify({
                    "message": f"Email scheduled for {schedule_time.strftime('%Y-%m-%d %H:%M:%S')}",
                    "job_id": job_id,
                    "recipients_count": len(recipients)
                }), 202
            else:
                resp, code = send_smtp(sender_email, smtp_password, recipients, subject, body, cc, bcc, smtp_server, smtp_port)
                return jsonify(resp), code
        else:
            return jsonify({"error": "Invalid email service selected."}), 400
    except Exception as e:
        return jsonify({"error": f"Error sending emails: {e}"}), 500

@app.route("/scheduled_jobs", methods=["GET"])
def get_scheduled_jobs():
    jobs = []
    # Get ALL jobs from scheduler, not just future ones
    for job in scheduler.get_jobs():
        jobs.append({
            "id": job.id,
            "name": job.name,
            "next_run_time": job.next_run_time.strftime("%Y-%m-%d %H:%M:%S") if job.next_run_time else "N/A",
        })
    return jsonify({"jobs": jobs}), 200

@app.route("/cancel_job/<job_id>", methods=["DELETE"])
def cancel_job(job_id):
    try:
        scheduler.remove_job(job_id)
        return jsonify({"message": "Scheduled job cancelled"}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to cancel: {e}"}), 404

@app.route("/job_status/<job_id>", methods=["GET"])
def job_status(job_id):
    if job_id in completed_jobs:
        return jsonify(completed_jobs[job_id]), 200
    if any(j.id == job_id for j in scheduler.get_jobs()):
        return jsonify({"status": "pending"}), 200
    return jsonify({"status": "unknown"}), 200

@app.route("/clear_notification/<job_id>", methods=["DELETE"])
def clear_notification(job_id):
    if job_id in completed_jobs:
        del completed_jobs[job_id]
        return jsonify({"message": "Cleared"}), 200
    return jsonify({"message": "No notification"}), 404

def send_gmail(sender_email, recipients, subject, body, cc="", bbc="", job_id=None):
    final, credentials = db.get_credentials_from_db_for_gmail(sender_email)
    
    if not credentials:
        if job_id:
            print(f"[Job {job_id}] Failed: User not authenticated")
            completed_jobs[job_id] = {"status": "failed", "message": "User not authenticated"}
        return {"message": "User not Authenticated or Email Disabled"}, 403
    
    if credentials.expired and credentials.refresh_token:
        try:
            credentials.refresh(Request())
            db.store_credentials_for_gmail(sender_email, credentials, "enabled", final)
        except Exception as e:
            if job_id:
                print(f"[Job {job_id}] Token refresh failed: {e}")
                completed_jobs[job_id] = {"status": "failed", "message": f"Token refresh failed: {e}"}
            return {"message": f"Failed to refresh credentials: {str(e)}"}, 401
    
    try:
        service = build("gmail", "v1", credentials=credentials)
        success_count = 0
        
        for recipient in recipients:
            message = create_message("me", recipient, subject, body, cc, bbc)
            try:
                sent_message = service.users().messages().send(userId="me", body=message).execute()
                message_id = sent_message.get("id")
                
                status = "SENT"
                success_count += 1
                db.insert_email_status(recipient, "gmail", message_id, status)

            except Exception as e:
                db.insert_email_status(recipient, "gmail", None, "FAILED")
                print(f"Failed to send to {recipient}: {e}")
        
        db.put_delivery_score(sender_email, success_count)
        
        if job_id:
            print(f"[Job {job_id}] ✅ Completed: {success_count}/{len(recipients)} emails sent")
            completed_jobs[job_id] = {
                "status": "success",
                "message": f"✅ Scheduled emails sent! {success_count}/{len(recipients)} delivered via Gmail",
                "timestamp": datetime.now().isoformat()
            }
        
        return {"message": f"Emails sent! {success_count}/{len(recipients)} delivered."}, 200
    
    except Exception as e:
        if job_id:
            print(f"[Job {job_id}] ❌ Error: {e}")
            completed_jobs[job_id] = {"status": "failed", "message": f"Failed: {str(e)}"}
        return {"message": f"Failed to send email: {str(e)}"}, 400

def send_smtp(sender_email, password, recipients, subject, body, cc="", bcc="", smtp_server="smtp.gmail.com", smtp_port="587", job_id=None):
    try:
        server = smtplib.SMTP(smtp_server, int(smtp_port))
        server.starttls()
        server.login(sender_email, password)
        
        success_count = 0
        
        for recipient in recipients:
            try:
                msg = MIMEMultipart()
                msg['From'] = sender_email
                msg['To'] = recipient
                msg['Subject'] = subject
                
                if cc:
                    msg['Cc'] = cc
                if bcc:
                    msg['Bbc'] = bcc
                
                msg.attach(MIMEText(body, 'plain'))
                
                server.send_message(msg)
                success_count += 1
                db.insert_email_status(recipient, "smtp", None, "SENT")
                
            except Exception as e:
                db.insert_email_status(recipient, "smtp", None, "FAILED")
                print(f"Failed to send to {recipient}: {e}")
        
        server.quit()
        
        if job_id:
            print(f"[Job {job_id}] ✅ Completed: {success_count}/{len(recipients)} emails sent via SMTP")
            completed_jobs[job_id] = {
                "status": "success",
                "message": f"✅ Scheduled emails sent! {success_count}/{len(recipients)} delivered via SMTP",
                "timestamp": datetime.now().isoformat()
            }
        
        return {"message": f"Emails sent via SMTP! {success_count}/{len(recipients)} delivered."}, 200
        
    except Exception as e:
        if job_id:
            print(f"[Job {job_id}] ❌ SMTP Error: {e}")
            completed_jobs[job_id] = {"status": "failed", "message": f"SMTP Error: {str(e)}"}
        return {"message": f"SMTP Error: {str(e)}"}, 400

def create_message(sender, to, subject, body, cc="", bcc=""):
    message = MIMEText(body)
    message["to"] = to
    message["from"] = sender
    message["subject"] = subject
    if cc:
        message["cc"] = cc
    if bcc:
        message["bcc"] = bcc
    raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
    return {"raw": raw_message}

@app.route("/initialize_templates", methods=["POST"])
def initialize_templates():
    try:
        default_templates = [
            {
                "name": "Diwali Festival Greeting",
                "subject": "🪔 Happy Diwali! Wishing You Joy and Prosperity 🪔",
                "body": """Dear [Name],

Wishing you and your family a very Happy Diwali! May this festival of lights bring joy, prosperity, and success to your life.

May the divine light of Diwali spread into your life peace, prosperity, happiness, and good health.

Warm regards,
[Your Name]"""
            },
            {
                "name": "Christmas Festival Greeting",
                "subject": "🎄 Merry Christmas and Happy Holidays! 🎅",
                "body": """Dear [Name],

Wishing you a Merry Christmas and a Happy New Year! May this festive season bring you joy, peace, and happiness.

May your holidays be filled with laughter, love, and warmth.

Best wishes,
[Your Name]"""
            },
            {
                "name": "New Year Greeting",
                "subject": "🎉 Happy New Year 2025! 🎊",
                "body": """Dear [Name],

Happy New Year! Wishing you a year filled with success, happiness, and prosperity.

May all your dreams come true in 2025!

Warm regards,
[Your Name]"""
            },
            {
                "name": "Official Meeting Invitation",
                "subject": "Invitation to Official Meeting - [Date]",
                "body": """Dear [Name],

You are cordially invited to attend an official meeting scheduled on [Date] at [Time] in [Location/Online Link].

Agenda:
1. [Topic 1]
2. [Topic 2]
3. [Topic 3]

Please confirm your attendance at your earliest convenience.

Best regards,
[Your Name]
[Your Position]"""
            },
            {
                "name": "Product Launch Announcement",
                "subject": "🚀 Exciting News: New Product Launch!",
                "body": """Dear [Name],

We are thrilled to announce the launch of our latest product: [Product Name]!

Key Features:
✨ [Feature 1]
✨ [Feature 2]
✨ [Feature 3]

Visit our website to learn more and get exclusive early-bird offers.

Thank you for your continued support!

Best regards,
[Your Company Name]"""
            },
            {
                "name": "Job Interview Invitation",
                "subject": "Interview Invitation - [Position] at [Company]",
                "body": """Dear [Name],

Thank you for applying for the position of [Position] at [Company Name].

We are pleased to invite you for an interview on [Date] at [Time].

Location: [Address/Online Meeting Link]

Please bring the following documents:
- Resume
- ID Proof
- Educational Certificates

We look forward to meeting you!

Best regards,
HR Team
[Company Name]"""
            }
        ]
        
        for template in default_templates:
            db.create_email_template(template["name"], template["subject"], template["body"])
        
        return jsonify({"message": "Default templates initialized successfully!"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/delete_user/<user_id>", methods=["DELETE"])
def delete_user(user_id):
    result, status_code = db.delete_user(user_id)
    return jsonify(result), status_code

@app.route("/update_user_status/<user_id>", methods=["PUT"])
def update_user_status(user_id):
    data = request.json
    status = data.get("status")
    if status not in ["enabled", "disabled"]:
        return jsonify({"error": "Invalid status"}), 400
    result, status_code = db.update_user_status(user_id, status)
    return jsonify(result), status_code

@app.route("/create_template", methods=["POST"])
def create_template():
    data = request.get_json()
    name = data.get('name')
    subject = data.get('subject')
    body = data.get('body')

    if not name or not subject or not body:
        return jsonify({"error": "All fields (name, subject, body) are required!"}), 400
    
    result, status_code = db.create_email_template(name, subject, body)
    return jsonify(result), status_code

@app.route('/delete_template/<int:template_id>', methods=['DELETE'])
def delete_template(template_id):
    try:
        result, status_code = db.delete_email_template(template_id)
        return jsonify(result), status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/update_template/<int:template_id>', methods=['PUT'])
def update_template(template_id):
    data = request.get_json()
    subject = data.get('subject')
    body = data.get('body')

    if not (subject or body):
        return jsonify({"error": "At least one field (subject, body) must be provided!"}), 400
    
    result, status_code = db.update_email_template(template_id, subject, body)
    return jsonify(result), status_code

@app.route('/get_templates', methods=['GET'])
def get_templates():
    try:
        response = db.get_email_templates()
        return jsonify(response), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/dashboard_statistics", methods=["GET"])
def dashboard_statistics():
    stats = db.get_dashboard_statistics()
    return jsonify(stats), 200

@app.route("/oauth_emails", methods=["GET"])
def oauth_emails():
    try:
        emails = db.get_oauth_emails()
        return jsonify(emails), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(port=5000, debug=True)