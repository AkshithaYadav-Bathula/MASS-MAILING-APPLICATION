import streamlit as st
import requests
import time
import pandas as pd
import altair as alt
import plotly.express as px
import pathlib
import re
from datetime import datetime

# Flask API URL
API_URL = "http://localhost:5000"

# Page config
st.set_page_config(
    page_title="Mass Mailing System",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
def load_custom_css():
    st.markdown("""
        <style>
        /* Main container styling */
        .main {
            padding: 2rem;
        }
        
        /* Card-like containers */
        .info-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 1.5rem;
            border-radius: 10px;
            color: white;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .metric-card {
            background: white;
            padding: 1.5rem;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.08);
            border-left: 4px solid #667eea;
        }
        
        /* Form sections */
        .form-section {
            background: #f8f9fa;
            padding: 1.5rem;
            border-radius: 8px;
            margin-bottom: 1rem;
            border: 1px solid #e9ecef;
        }
        
        /* Headers */
        .section-header {
            font-size: 1.2rem;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 1rem;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid #667eea;
        }
        
        /* Status badges */
        .status-badge {
            display: inline-block;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.875rem;
            font-weight: 500;
        }
        
        .badge-verified {
            background: #d4edda;
            color: #155724;
        }
        
        .badge-unverified {
            background: #fff3cd;
            color: #856404;
        }
        
        /* Button styling improvements */
        .stButton > button {
            border-radius: 6px;
            font-weight: 500;
            transition: all 0.3s ease;
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.15);
        }
        
        /* Hide streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        
        /* Sidebar styling */
        .css-1d391kg {
            background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
        }
        
        /* Input field styling */
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea {
            border-radius: 6px;
            border: 1px solid #ced4da;
        }
        
        .stTextInput > div > div > input:focus,
        .stTextArea > div > div > textarea:focus {
            border-color: #667eea;
            box-shadow: 0 0 0 0.2rem rgba(102, 126, 234, 0.25);
        }
        </style>
    """, unsafe_allow_html=True)

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_email" not in st.session_state:
    st.session_state.user_email = ""
if "page" not in st.session_state:
    st.session_state.page = "home"
if "email_verified" not in st.session_state:
    st.session_state.email_verified = False

def set_page(page_name):
    st.session_state.page = page_name

def check_email_verification(email):
    try:
        response = requests.get(f"{API_URL}/check_verification/{email}")
        if response.status_code == 200:
            return response.json().get("verified", False)
        return False
    except:
        return False

def show_home_page():
    st.markdown("<h1 style='color: #2c3e50;'>Mass Mailing System</h1>", unsafe_allow_html=True)
    
    if st.session_state.logged_in:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown(f"""
                <div class='info-card'>
                    <h3 style='margin: 0;'>Welcome back!</h3>
                    <p style='margin: 0.5rem 0 0 0;'>Logged in as: <strong>{st.session_state.user_email}</strong></p>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            if st.session_state.user_email:
                is_verified = check_email_verification(st.session_state.user_email)
                st.session_state.email_verified = is_verified
                
                status_class = "badge-verified" if is_verified else "badge-unverified"
                status_text = "Email Verified" if is_verified else "Email Not Verified"
                
                st.markdown(f"""
                    <div style='text-align: center; padding: 1rem;'>
                        <span class='status-badge {status_class}'>{status_text}</span>
                    </div>
                """, unsafe_allow_html=True)
                
                if not is_verified:
                    if st.button("Verify Email", type="primary", use_container_width=True, key="home_verify_email"):
                        set_page("email_verification")
                        st.rerun()
        
        st.markdown("---")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Send Mass Mail", type="primary", use_container_width=True, key="home_send_mail"):
                set_page("send_mass_mail")
                st.rerun()
        with col2:
            if st.button("Manage Templates", use_container_width=True, key="home_templates"):
                set_page("templates")
                st.rerun()
        with col3:
            if st.button("View Dashboard", use_container_width=True, key="home_dashboard"):
                set_page("dashboard")
                st.rerun()
    else:
        # Professional centered layout for login/register
        st.markdown("<p style='color: #6c757d; text-align: center; font-size: 1.1rem; margin: 2rem 0;'>Please login or register to access the mass mailing features.</p>", unsafe_allow_html=True)
        
        # Center the buttons with max width
        col_spacer1, col_main, col_spacer2 = st.columns([1, 2, 1])
        
        with col_main:
            st.markdown("<br>", unsafe_allow_html=True)
            
            if st.button("🔑 Login to Your Account", type="primary", use_container_width=True, key="home_login"):
                set_page("login")
                st.rerun()
            
            st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
            
            if st.button("✨ Create New Account", use_container_width=True, key="home_register"):
                set_page("register")
                st.rerun()
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # # Feature highlights
            # st.markdown("""
            #     <div style='background: #f8f9fa; padding: 2rem; border-radius: 10px; margin-top: 2rem;'>
            #         <h3 style='color: #2c3e50; text-align: center; margin-bottom: 1.5rem;'>✨ Key Features</h3>
            #         <div style='text-align: left;'>
            #             <p style='margin: 0.8rem 0;'><strong>📧 Multiple Email Services:</strong> Support for Gmail OAuth and SMTP</p>
            #             <p style='margin: 0.8rem 0;'><strong>📅 Schedule Emails:</strong> Send emails now or schedule for later</p>
            #             <p style='margin: 0.8rem 0;'><strong>📝 Template Management:</strong> Create and reuse email templates</p>
            #             <p style='margin: 0.8rem 0;'><strong>📊 Dashboard Analytics:</strong> Track your email campaigns</p>
            #         </div>
            #     </div>
            # """, unsafe_allow_html=True)

def show_register_page():
    st.markdown("<h1 style='color: #2c3e50;'>Create Account</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #6c757d;'>Fill in the details below to create your account</p>", unsafe_allow_html=True)

    def is_strong_password(password):
        if (len(password) >= 8 and
                re.search(r'[A-Z]', password) and
                re.search(r'\d', password) and
                re.search(r'[!@#$%^&*(),.?":{}|<>]', password)):
            return True
        return False

    def is_valid_email(email):
        if re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
            return True
        return False

    with st.form(key="register_form"):
        st.markdown("<div class='section-header'>Account Information</div>", unsafe_allow_html=True)
        
        username = st.text_input("Username", placeholder="Enter your username")
        email = st.text_input("Email Address", placeholder="your.email@example.com")
        password = st.text_input("Password", type="password", placeholder="Enter a strong password")
        
        st.caption("Password must be at least 8 characters with uppercase, number, and special character")

        col1, col2 = st.columns([1, 1])
        with col1:
            submit_button = st.form_submit_button(label="Create Account", type="primary", use_container_width=True)
        with col2:
            login_redirect = st.form_submit_button("Already have an account?", use_container_width=True)
    
    if login_redirect:
        set_page("login")
        st.rerun()
    
    if submit_button:
        email_error = ""
        password_error = ""
        
        if not is_valid_email(email):
            email_error = "Invalid email format. Please enter a valid email."
        
        if not is_strong_password(password):
            password_error = "Password must be at least 8 characters long and include at least one uppercase letter, one number, and one special character."
        
        if email_error:
            st.error(email_error)
        if password_error:
            st.error(password_error)

        if not email_error and not password_error and username:
            response = requests.post(f"{API_URL}/register", json={
                "username": username,
                "status": "enabled",
                "email": email,
                "password": password,
                "role": 0
            })
            if response.status_code == 200:
                st.success("Account created successfully! Redirecting to login...")
                time.sleep(1)
                set_page("login")
                st.rerun()
            elif response.status_code == 409:
                st.error("Username or email already exists!")
            else:
                st.error("Registration failed. Please try again.")
        elif not username:
            st.warning("Please fill in all fields.")

def show_login_page():
    st.markdown("<h1 style='color: #2c3e50;'>Login</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #6c757d;'>Enter your credentials to access your account</p>", unsafe_allow_html=True)

    with st.form(key="login_form"):
        st.markdown("<div class='section-header'>Login Credentials</div>", unsafe_allow_html=True)
        
        email = st.text_input("Email Address", placeholder="your.email@example.com")
        password = st.text_input("Password", type="password", placeholder="Enter your password")

        col1, col2 = st.columns([1, 1])
        with col1:
            submit_button = st.form_submit_button(label="Login", type="primary", use_container_width=True)
        with col2:
            register_redirect = st.form_submit_button("Create new account", use_container_width=True)
    
    if register_redirect:
        set_page("register")
        st.rerun()
    
    if submit_button:
        if email and password:
            response = requests.post(f"{API_URL}/login", json={
                "email": email,
                "password": password,
                "role": 0,
                "status": "enabled"
            })
            if response.status_code == 200:
                st.session_state.logged_in = True
                st.session_state.user_email = email
                st.session_state.email_verified = check_email_verification(email)
                st.success("Login successful! Redirecting...")
                time.sleep(1)
                set_page("home")
                st.rerun()
            else:
                st.error("Incorrect email or password.")
        else:
            st.warning("Please fill in both fields.")

def show_send_mass_mail_page():
    if not st.session_state.logged_in:
        st.warning("Please log in to access the Send Mass Mail feature.")
        if st.button("Go to Login", type="primary"):
            set_page("login")
            st.rerun()
        return
    
    st.markdown("<h1 style='color: #2c3e50;'>Send Mass Mail</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #6c757d;'>Compose and send emails to multiple recipients</p>", unsafe_allow_html=True)
    
    # Check for completed job notifications
    if 'last_job_id' in st.session_state:
        try:
            response = requests.get(f"{API_URL}/job_status/{st.session_state.last_job_id}")
            if response.status_code == 200:
                job_status = response.json()
                if job_status.get("status") == "success":
                    st.success(job_status.get("message", "Scheduled emails sent successfully."))
                    requests.delete(f"{API_URL}/clear_notification/{st.session_state.last_job_id}")
                    del st.session_state.last_job_id
                elif job_status.get("status") == "failed":
                    st.error(job_status.get("message", "Scheduled emails failed."))
                    requests.delete(f"{API_URL}/clear_notification/{st.session_state.last_job_id}")
                    del st.session_state.last_job_id
        except:
            pass

    # Show scheduled jobs with cancel at top (always visible)
    scheduled_jobs_error = None
    jobs = []
    
    try:
        response = requests.get(f"{API_URL}/scheduled_jobs", timeout=5)
        if response.status_code == 200:
            jobs = response.json().get("jobs", [])
        else:
            scheduled_jobs_error = f"Backend returned status {response.status_code}"
    except requests.exceptions.ConnectionError:
        scheduled_jobs_error = "Unable to connect to backend. Please ensure Flask is running: `python app.py`"
    except requests.exceptions.Timeout:
        scheduled_jobs_error = "Request timed out. Backend may be slow."
    except Exception as e:
        scheduled_jobs_error = f"Error: {str(e)}"
    
    # Always show the expander
    with st.expander(f"📅 Scheduled Emails ({len(jobs)})", expanded=len(jobs) > 0):
        if scheduled_jobs_error:
            st.error(f"❌ {scheduled_jobs_error}")
        elif not jobs:
            st.info("No scheduled emails at the moment.")
        else:
            st.caption("These emails are queued. You can cancel before the scheduled time.")
            for job in jobs:
                try:
                    scheduled_time = datetime.strptime(job['next_run_time'], "%Y-%m-%d %H:%M:%S")
                    remain = scheduled_time - datetime.now()
                    secs = max(int(remain.total_seconds()), 0)
                    h, rem = divmod(secs, 3600)
                    m, s = divmod(rem, 60)

                    col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                    with col1:
                        st.write(f"**{job['name']}**")
                    with col2:
                        st.write(f"📅 {job['next_run_time']}")
                    with col3:
                        if h > 0:
                            st.write(f"⏱️ {h}h {m}m {s}s remaining")
                        elif m > 0:
                            st.write(f"⏱️ {m}m {s}s remaining")
                        else:
                            st.write(f"⏱️ {s}s remaining")
                    with col4:
                        if st.button("❌ Cancel", key=f"cancel_{job['id']}", use_container_width=True):
                            cancel_response = requests.delete(f"{API_URL}/cancel_job/{job['id']}")
                            if cancel_response.status_code == 200:
                                st.success("✅ Job cancelled successfully!")
                                time.sleep(0.5)
                                st.rerun()
                            else:
                                st.error("❌ Failed to cancel job.")
                except Exception as job_error:
                    st.error(f"Error displaying job: {job_error}")
            
            # Auto-refresh only when jobs exist
            st.caption("🔄 Auto-refreshing every 5 seconds...")
            time.sleep(5)
            st.rerun()

    st.markdown("---")
    
    # Template Selection Sidebar
    with st.sidebar:
        st.markdown("### Quick Templates")
        try:
            template_response = requests.get(f"{API_URL}/get_templates")
            if template_response.status_code == 200:
                templates = template_response.json()
                
                if templates:
                    template_names = ["None"] + [t['name'] for t in templates]
                    selected_template_name = st.selectbox("Select Template", template_names, key="sidebar_template_select")
                    
                    if selected_template_name != "None":
                        selected_template = next((t for t in templates if t['name'] == selected_template_name), None)
                        if selected_template and st.button("Load Template", type="primary", use_container_width=True, key="sidebar_load_template"):
                            st.session_state.selected_template = selected_template
                            st.rerun()
                else:
                    st.info("No templates available")
                    if st.button("Create Template", key="sidebar_create_template"):
                        set_page("templates")
                        st.rerun()
        except Exception as e:
            st.error(f"Error loading templates: {e}")
    
    # Main Form
    st.markdown("<div class='section-header'>Email Configuration</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        send_option = st.selectbox("Email Service", ["Gmail (OAuth)", "SMTP"])
        sender_email = st.text_input("Sender Email", value=st.session_state.user_email)
        
        smtp_password = ""
        smtp_server = "smtp.gmail.com"
        smtp_port = "587"
        
        if send_option == "SMTP":
            smtp_password = st.text_input("SMTP Password", type="password", 
                                           help="For Gmail, use App Password from Google Account Security settings")
            
            with st.expander("Advanced SMTP Settings"):
                smtp_server = st.text_input("SMTP Server", value="smtp.gmail.com")
                smtp_port = st.text_input("SMTP Port", value="587")
        
        elif send_option == "Gmail (OAuth)":
            if not st.session_state.email_verified:
                st.warning("Your Gmail account is not verified. Please verify to use Gmail OAuth.")
                if st.button("Verify Gmail", type="primary"):
                    set_page("email_verification")
                    st.rerun()
            else:
                st.success("✅ Gmail verified and ready")
    
    with col2:
        selected_template = st.session_state.get("selected_template", None)
        
        if selected_template:
            st.info(f"📝 Using template: {selected_template['name']}")
            if st.button("Clear Template", use_container_width=True, key="clear_template_btn"):
                st.session_state.selected_template = None
                st.rerun()
            
            subject = st.text_input("Email Subject", value=selected_template['subject'])
            body = st.text_area("Email Body", value=selected_template['body'], height=200)
        else:
            subject = st.text_input("Email Subject", placeholder="Enter email subject")
            body = st.text_area("Email Body", height=200, placeholder="Compose your email message here...")
    
    st.markdown("---")
    st.markdown("<div class='section-header'>Recipients & Options</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        csv_file = st.file_uploader("Upload Recipients CSV", type=["csv"], 
                                     help="CSV file should contain email addresses in the first column")
    
    with col2:
        with st.expander("Additional Options"):
            cc = st.text_input("CC (comma-separated)")
            bcc = st.text_input("BCC (comma-separated)")
            
            # Schedule option with minute-precise UI
            schedule_email = st.checkbox("📅 Schedule Email")
            send_time = ""
            if schedule_email:
                col_date, col_hour, col_minute = st.columns([2, 1, 1])
                with col_date:
                    schedule_date = st.date_input("Date", min_value=datetime.now().date())
                with col_hour:
                    schedule_hour = st.number_input("Hour (0-23)", min_value=0, max_value=23, value=datetime.now().hour)
                with col_minute:
                    schedule_minute = st.number_input("Minute (0-59)", min_value=0, max_value=59, value=datetime.now().minute)
                
                # Combine date and time with precise minutes
                send_time = f"{schedule_date} {schedule_hour:02d}:{schedule_minute:02d}:00"
                st.caption(f"✅ Will send at: {send_time}")
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.empty()
    
    with col2:
        if st.button("👁️ Preview", use_container_width=True, key="preview_email_btn"):
            with st.expander("Email Preview", expanded=True):
                st.markdown(f"**From:** {sender_email}")
                st.markdown(f"**Subject:** {subject}")
                if schedule_email:
                    st.markdown(f"**📅 Scheduled:** {send_time}")
                st.markdown("**Body:**")
                st.text_area("", value=body, height=150, disabled=True, label_visibility="collapsed")
    
    with col3:
        send_button_text = "📅 Schedule" if schedule_email else "📧 Send Now"
        if st.button(send_button_text, type="primary", use_container_width=True, key="send_emails_btn"):
            if send_option == "SMTP" and not smtp_password:
                st.error("❌ SMTP password is required for SMTP service.")
            elif not sender_email or not subject or not body or not csv_file:
                st.error("❌ Please fill in all required fields and upload a CSV file.")
            else:
                with st.spinner("Processing..."):
                    files = {"csv_file": csv_file}
                    data = {
                        "email_service": "SMTP" if send_option == "SMTP" else "Gmail",
                        "sender_email": sender_email,
                        "subject": subject,
                        "body": body,
                        "cc": cc,
                        "bcc": bcc,
                        "send_time": send_time,
                        "smtp_password": smtp_password,
                        "smtp_server": smtp_server,
                        "smtp_port": smtp_port
                    }
                    
                    response = requests.post(f"{API_URL}/send_mass_mail", data=data, files=files)
                    
                    if response.status_code == 200:
                        st.success("✅ " + response.json().get("message", "Emails sent successfully!"))
                        st.session_state.selected_template = None
                    elif response.status_code == 202:
                        result = response.json()
                        st.success(f"✅ {result.get('message')}")
                        st.info(f"📧 {result.get('recipients_count')} recipients will receive the email")
                        st.caption("You can cancel from the Scheduled Emails section above.")
                        st.session_state.last_job_id = result.get('job_id')
                        st.session_state.selected_template = None
                        time.sleep(2)
                        st.rerun()
                    else:
                        st.error("❌ " + response.json().get("error", "Failed to send emails."))

def show_dashboard_page():
    if not st.session_state.logged_in:
        st.warning("Please log in to access the Dashboard.")
        return
    
    st.markdown("<h1 style='color: #2c3e50;'>📊 Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #6c757d;'>Overview of your email campaigns and statistics</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    try:
        response = requests.get(f"{API_URL}/dashboard_statistics")
        if response.status_code == 200:
            stats = response.json()
            
            # Top Metrics Row
            st.markdown("### 📈 Overview")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                    <div class='metric-card'>
                        <h4 style='color: #6c757d; margin: 0; font-size: 0.9rem;'>👥 Total Users</h4>
                        <h2 style='color: #667eea; margin: 0.5rem 0 0 0;'>{stats.get("total_users", 0)}</h2>
                    </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                    <div class='metric-card'>
                        <h4 style='color: #6c757d; margin: 0; font-size: 0.9rem;'>📝 Templates</h4>
                        <h2 style='color: #667eea; margin: 0.5rem 0 0 0;'>{stats.get("total_templates", 0)}</h2>
                    </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                    <div class='metric-card'>
                        <h4 style='color: #6c757d; margin: 0; font-size: 0.9rem;'>📧 Total Emails</h4>
                        <h2 style='color: #667eea; margin: 0.5rem 0 0 0;'>{stats.get("total_emails_sent", 0)}</h2>
                    </div>
                """, unsafe_allow_html=True)
            
            with col4:
                st.markdown(f"""
                    <div class='metric-card'>
                        <h4 style='color: #6c757d; margin: 0; font-size: 0.9rem;'>✅ Verified Emails</h4>
                        <h2 style='color: #667eea; margin: 0.5rem 0 0 0;'>{stats.get("verified_emails", 0)}</h2>
                    </div>
                """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Email Status Breakdown
            st.markdown("### 📬 Email Delivery Statistics")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                    <div class='metric-card' style='border-left-color: #28a745;'>
                        <h4 style='color: #6c757d; margin: 0; font-size: 0.9rem;'>✅ Sent Successfully</h4>
                        <h2 style='color: #28a745; margin: 0.5rem 0 0 0;'>{stats.get("sent_count", 0)}</h2>
                    </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                    <div class='metric-card' style='border-left-color: #17a2b8;'>
                        <h4 style='color: #6c757d; margin: 0; font-size: 0.9rem;'>📨 Delivered</h4>
                        <h2 style='color: #17a2b8; margin: 0.5rem 0 0 0;'>{stats.get("delivered_count", 0)}</h2>
                    </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                    <div class='metric-card' style='border-left-color: #dc3545;'>
                        <h4 style='color: #6c757d; margin: 0; font-size: 0.9rem;'>❌ Failed</h4>
                        <h2 style='color: #dc3545; margin: 0.5rem 0 0 0;'>{stats.get("failed_count", 0)}</h2>
                    </div>
                """, unsafe_allow_html=True)
            
            with col4:
                st.markdown(f"""
                    <div class='metric-card' style='border-left-color: #ffc107;'>
                        <h4 style='color: #6c757d; margin: 0; font-size: 0.9rem;'>⚠️ Spammed</h4>
                        <h2 style='color: #ffc107; margin: 0.5rem 0 0 0;'>{stats.get("spammed_count", 0)}</h2>
                    </div>
                """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Success Rate
            success_rate = stats.get("success_rate", 0)
            st.markdown("### 🎯 Success Rate")
            
            # Progress bar for success rate
            st.progress(success_rate / 100)
            st.markdown(f"""
                <div style='text-align: center; font-size: 2rem; color: #667eea; font-weight: bold; margin: 1rem 0;'>
                    {success_rate}% Success Rate
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Charts Section
            st.markdown("### 📊 Visual Analytics")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Pie chart for email status distribution
                email_data = pd.DataFrame({
                    'Status': ['Sent', 'Failed', 'Spammed'],
                    'Count': [
                        stats.get("sent_count", 0),
                        stats.get("failed_count", 0),
                        stats.get("spammed_count", 0)
                    ]
                })
                
                if email_data['Count'].sum() > 0:
                    fig = px.pie(
                        email_data, 
                        values='Count', 
                        names='Status',
                        title='Email Status Distribution',
                        color='Status',
                        color_discrete_map={
                            'Sent': '#28a745',
                            'Failed': '#dc3545',
                            'Spammed': '#ffc107'
                        }
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No email data available yet. Send some emails to see analytics!")
            
            with col2:
                # Bar chart for email counts
                if email_data['Count'].sum() > 0:
                    fig = px.bar(
                        email_data,
                        x='Status',
                        y='Count',
                        title='Email Status Counts',
                        color='Status',
                        color_discrete_map={
                            'Sent': '#28a745',
                            'Failed': '#dc3545',
                            'Spammed': '#ffc107'
                        }
                    )
                    fig.update_layout(showlegend=False)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No email data available yet.")
            
            st.markdown("---")
            
            # Quick Actions
            st.markdown("### ⚡ Quick Actions")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("📧 Send New Email", type="primary", use_container_width=True, key="dash_send_mail"):
                    set_page("send_mass_mail")
                    st.rerun()
            
            with col2:
                if st.button("📝 Create Template", use_container_width=True, key="dash_create_template"):
                    set_page("templates")
                    st.rerun()
            
            with col3:
                if st.button("✅ Verify Email", use_container_width=True, key="dash_verify_email"):
                    set_page("email_verification")
                    st.rerun()
            
        else:
            st.error("❌ Failed to load dashboard statistics.")
            st.info("Make sure the Flask backend is running: `python app.py`")
    
    except requests.exceptions.ConnectionError:
        st.error("❌ Unable to connect to backend. Please ensure Flask is running.")
        st.code("python app.py", language="bash")
    except Exception as e:
        st.error(f"❌ Error loading dashboard: {e}")

def email_verification_page():
    if not st.session_state.logged_in:
        st.warning("Please log in to access Email Verification.")
        return
    
    st.markdown("<h1 style='color: #2c3e50;'>Email Verification</h1>", unsafe_allow_html=True)
    
    user_email = st.session_state.user_email
    is_verified = check_email_verification(user_email)
    st.session_state.email_verified = is_verified
    
    if is_verified:
        st.success(f"Your email ({user_email}) is verified!")
        st.info("You can now send mass emails using Gmail OAuth.")
        if st.button("Go to Send Mass Mail", type="primary", key="verify_goto_send"):
            set_page("send_mass_mail")
            st.rerun()
        return
    
    st.markdown("""
        To verify your Gmail account and enable email sending features, 
        authenticate your Gmail account via Google OAuth by clicking the button below.
    """)
    
    st.markdown("---")
    
    if st.button("Verify Gmail Account", type="primary", use_container_width=True, key="verify_gmail_btn"):
        st.write("Redirecting to Google OAuth...")
        st.markdown(
            f'<meta http-equiv="refresh" content="0; url={API_URL}/verify_email">',
            unsafe_allow_html=True
        )

def show_template_management_page():
    if not st.session_state.logged_in:
        st.warning("Please log in to access Template Management.")
        return
    
    st.markdown("<h1 style='color: #2c3e50;'>Email Template Management</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #6c757d;'>Create and manage reusable email templates</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    col1, col2, col3 = st.columns([2, 1, 1])
    with col2:
        if st.button("Load Default Templates", use_container_width=True, key="load_default_templates"):
            response = requests.post(f"{API_URL}/initialize_templates")
            if response.status_code == 200:
                st.success("Default templates loaded successfully!")
                time.sleep(1)
                st.rerun()
            else:
                st.error("Failed to load default templates.")
    
    with col3:
        if st.button("Go to Send Mail", type="primary", use_container_width=True, key="template_goto_send"):
            set_page("send_mass_mail")
            st.rerun()
    
    st.markdown("---")
    
    tab1, tab2 = st.tabs(["Create New Template", "Manage Templates"])
    
    with tab1:
        st.markdown("<div class='section-header'>Create New Email Template</div>", unsafe_allow_html=True)
        
        category = st.selectbox("Template Category", 
                                ["Festival Greetings", "Official/Business", "Marketing", "Event Invitations", "Other"])
        
        with st.form("create_template_form"):
            template_name = st.text_input("Template Name", placeholder="e.g., Diwali Greeting 2025")
            template_subject = st.text_input("Email Subject", placeholder="e.g., Happy Diwali!")
            template_body = st.text_area("Email Body", height=250, 
                                         placeholder="Compose your template here...\n\nAvailable placeholders:\n- [Name]\n- [Date]\n- [Company]")
            
            col_submit, col_preview = st.columns([1, 1])
            
            with col_submit:
                submit = st.form_submit_button("Create Template", type="primary", use_container_width=True)
            
            with col_preview:
                preview = st.form_submit_button("Preview", use_container_width=True)
            
            if preview:
                st.markdown("### Preview")
                st.markdown(f"**Name:** {template_name}")
                st.markdown(f"**Category:** {category}")
                st.markdown(f"**Subject:** {template_subject}")
                st.markdown("**Body:**")
                st.text_area("", value=template_body, height=150, disabled=True, label_visibility="collapsed")
            
            if submit:
                if template_name and template_subject and template_body:
                    full_name = f"[{category}] {template_name}"
                    
                    response = requests.post(f"{API_URL}/create_template", json={
                        "name": full_name,
                        "subject": template_subject,
                        "body": template_body
                    })
                    if response.status_code == 201:
                        st.success("Template created successfully!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error(response.json().get("error", "Failed to create template"))
                else:
                    st.warning("Please fill in all fields.")
    
    with tab2:
        st.markdown("<div class='section-header'>Manage Existing Templates</div>", unsafe_allow_html=True)
        
        search_term = st.text_input("Search Templates", placeholder="Filter by name or subject...")
        
        try:
            response = requests.get(f"{API_URL}/get_templates")
            if response.status_code == 200:
                templates = response.json()
                
                if search_term:
                    templates = [t for t in templates if search_term.lower() in t['name'].lower() 
                                 or search_term.lower() in t['subject'].lower()]
                
                if not templates:
                    st.info("No templates found. Create one or load default templates!")
                else:
                    st.caption(f"Found {len(templates)} template(s)")
                    
                    for template in templates:
                        with st.expander(f"{template['name']}", expanded=False):
                            st.markdown(f"**Subject:** {template['subject']}")
                            st.text_area("Body:", value=template['body'], height=120, disabled=True, key=f"body_{template['id']}", label_visibility="collapsed")
                            
                            col1, col2, col3 = st.columns([1, 1, 1])
                            
                            with col1:
                                if st.button("Edit", key=f"edit_{template['id']}", use_container_width=True):
                                    st.session_state[f"edit_mode_{template['id']}"] = True
                                    st.rerun()
                            
                            with col2:
                                if st.button("Use in Email", key=f"send_{template['id']}", type="primary", use_container_width=True):
                                    st.session_state.selected_template = template
                                    set_page("send_mass_mail")
                                    st.rerun()
                            
                            with col3:
                                if st.button("Delete", key=f"delete_{template['id']}", use_container_width=True):
                                    delete_response = requests.delete(f"{API_URL}/delete_template/{template['id']}")
                                    if delete_response.status_code == 200:
                                        st.success("Template deleted!")
                                        time.sleep(1)
                                        st.rerun()
                                    else:
                                        st.error("Failed to delete template")
                            
                            if st.session_state.get(f"edit_mode_{template['id']}", False):
                                st.markdown("---")
                                st.markdown("### Edit Template")
                                with st.form(f"edit_form_{template['id']}"):
                                    new_subject = st.text_input("New Subject", value=template['subject'])
                                    new_body = st.text_area("New Body", value=template['body'], height=200)
                                    
                                    col_save, col_cancel = st.columns(2)
                                    with col_save:
                                        save = st.form_submit_button("Save Changes", type="primary", use_container_width=True)
                                    with col_cancel:
                                        cancel = st.form_submit_button("Cancel", use_container_width=True)
                                    
                                    if save:
                                        update_response = requests.put(
                                            f"{API_URL}/update_template/{template['id']}",
                                            json={"subject": new_subject, "body": new_body}
                                        )
                                        if update_response.status_code == 200:
                                            st.success("Template updated!")
                                            st.session_state[f"edit_mode_{template['id']}"] = False
                                            time.sleep(1)
                                            st.rerun()
                                        else:
                                            st.error("Failed to update template")
                                    
                                    if cancel:
                                        st.session_state[f"edit_mode_{template['id']}"] = False
                                        st.rerun()
            else:
                st.error("Failed to fetch templates")
        except Exception as e:
            st.error(f"Error: {e}")

# Load custom CSS
load_custom_css()

# Page mapping
pages = {
    "home": show_home_page,
    "register": show_register_page,
    "login": show_login_page,
    "send_mass_mail": show_send_mass_mail_page,
    "dashboard": show_dashboard_page,
    "email_verification": email_verification_page,
    "templates": show_template_management_page,
}

# Sidebar navigation
with st.sidebar:
    st.markdown("### Navigation")
    
    if st.session_state.logged_in:
        if st.button("Home", use_container_width=True, key="sidebar_home"):
            set_page("home")
            st.rerun()
        if st.button("Send Mass Mail", use_container_width=True, key="sidebar_send_mail"):
            set_page("send_mass_mail")
            st.rerun()
        if st.button("Templates", use_container_width=True, key="sidebar_templates"):
            set_page("templates")
            st.rerun()
        if st.button("Verify Email", use_container_width=True, key="sidebar_verify"):
            set_page("email_verification")
            st.rerun()
        if st.button("Dashboard", use_container_width=True, key="sidebar_dashboard"):
            set_page("dashboard")
            st.rerun()
        
        st.markdown("---")
        if st.button("Logout", use_container_width=True, key="sidebar_logout"):
            st.session_state.logged_in = False
            st.session_state.user_email = ""
            st.session_state.email_verified = False
            set_page("home")
            st.rerun()
    else:
        if st.button("Home", use_container_width=True, key="sidebar_home_guest"):
            set_page("home")
            st.rerun()
        if st.button("Register", use_container_width=True, key="sidebar_register"):
            set_page("register")
            st.rerun()
        if st.button("Login", use_container_width=True, key="sidebar_login"):
            set_page("login")
            st.rerun()

# Display the selected page
current_page = st.session_state.page
if current_page in pages:
    pages[current_page]()
else:
    show_home_page()