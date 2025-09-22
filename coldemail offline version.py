import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import requests
import json
import csv
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
import threading
import time

class ColdEmailGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Cold Email Generator")
        self.root.geometry("900x600")
        self.root.configure(bg="#E3F2FD")
        
        # Constants
        self.APP_NAME = "ColdEmailGenerator"
        self.VERSION = "3.0"
        
        # LLM Studio API configuration - updated for LLM Studio compatibility
        self.LLM_API_BASE_URL = "http://127.0.0.1:1234"
        
        # Timeout settings - significantly increased
        self.API_TIMEOUT = 120  # 2 minutes for API calls
        self.CONNECTION_TIMEOUT = 30  # 30 seconds for connection test
        self.MAX_RETRIES = 3  # Number of retries for failed requests
        
        # Setup UI elements
        self.setup_styles()
        self.create_notebook()
        self.create_main_frame()
        self.create_settings_frame()
        self.create_about_frame()
    
    def setup_styles(self):
        style = ttk.Style()
        style.configure("TFrame", background="#E3F2FD")
        style.configure("TLabel", font=("Arial", 12, "bold"), background="#E3F2FD", foreground="#0D47A1")
        style.configure("TButton", font=("Arial", 10, "bold"), padding=5)
        style.configure("TEntry", font=("Arial", 10), padding=5)
        style.configure("TCombobox", font=("Arial", 10), padding=5)
        style.configure("TNotebook.Tab", font=("Arial", 11, "bold"), padding=[10, 5])
        style.configure("Header.TLabel", font=("Arial", 14, "bold"), background="#E3F2FD", foreground="#0D47A1")
    
    def create_notebook(self):
        self.notebook = ttk.Notebook(self.root)
        self.main_frame = ttk.Frame(self.notebook, style="TFrame")
        self.settings_frame = ttk.Frame(self.notebook, style="TFrame")
        self.about_frame = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(self.main_frame, text="Email Generator")
        self.notebook.add(self.settings_frame, text="Settings")
        self.notebook.add(self.about_frame, text="About Us")
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)
    
    def create_main_frame(self):
        # Sender info
        sender_label = ttk.Label(self.main_frame, text="Sender Email:", style="TLabel")
        sender_label.grid(row=0, column=0, sticky='w', pady=5, padx=10)
        self.sender_entry = ttk.Entry(self.main_frame, width=50, style="TEntry")
        self.sender_entry.grid(row=0, column=1, pady=5, padx=10)
        
        password_label = ttk.Label(self.main_frame, text="Password:", style="TLabel")
        password_label.grid(row=1, column=0, sticky='w', pady=5, padx=10)
        self.password_entry = ttk.Entry(self.main_frame, width=50, show="*", style="TEntry")
        self.password_entry.grid(row=1, column=1, pady=5, padx=10)
        
        self.toggle_btn = ttk.Button(self.main_frame, text="Show", command=self.toggle_password)
        self.toggle_btn.grid(row=1, column=2, padx=5, pady=5, sticky='w')
        
        recipient_label = ttk.Label(self.main_frame, text="Recipient Email(s):", style="TLabel")
        recipient_label.grid(row=2, column=0, sticky='w', pady=5, padx=10)
        self.recipient_entry = ttk.Entry(self.main_frame, width=50, style="TEntry")
        self.recipient_entry.grid(row=2, column=1, pady=5, padx=10)
        
        load_csv_btn = ttk.Button(self.main_frame, text="Load from CSV", command=self.load_csv)
        load_csv_btn.grid(row=2, column=2, padx=5, pady=5, sticky='w')
        
        subject_label = ttk.Label(self.main_frame, text="Subject:", style="TLabel")
        subject_label.grid(row=3, column=0, sticky='w', pady=5, padx=10)
        self.subject_entry = ttk.Entry(self.main_frame, width=50, style="TEntry")
        self.subject_entry.grid(row=3, column=1, pady=5, padx=10)
        
        requirements_label = ttk.Label(self.main_frame, text="Job/Company Requirements:", style="TLabel")
        requirements_label.grid(row=4, column=0, sticky='w', pady=5, padx=10)
        self.requirements_entry = ttk.Entry(self.main_frame, width=50, style="TEntry")
        self.requirements_entry.grid(row=4, column=1, pady=5, padx=10)
        
        tone_label = ttk.Label(self.main_frame, text="Tone:", style="TLabel")
        tone_label.grid(row=5, column=0, sticky='w', pady=5, padx=10)
        self.tone_var = tk.StringVar(value="formal")
        tone_menu = ttk.Combobox(self.main_frame, textvariable=self.tone_var, 
                               values=["formal", "friendly", "persuasive", "professional", "enthusiastic"],
                               state="readonly")
        tone_menu.grid(row=5, column=1, pady=5, padx=10, sticky='ew')
        
        length_label = ttk.Label(self.main_frame, text="Length:", style="TLabel")
        length_label.grid(row=6, column=0, sticky='w', pady=5, padx=10)
        self.length_var = tk.StringVar(value="medium")
        length_menu = ttk.Combobox(self.main_frame, textvariable=self.length_var, 
                                 values=["short", "medium", "detailed"],
                                 state="readonly")
        length_menu.grid(row=6, column=1, pady=5, padx=10, sticky='ew')
        
        generate_btn = ttk.Button(self.main_frame, text="Generate Email", command=self.generate_email)
        generate_btn.grid(row=7, column=1, pady=10, padx=10, sticky='ew')
        
        body_label = ttk.Label(self.main_frame, text="Email Body:", style="TLabel")
        body_label.grid(row=8, column=0, sticky='nw', pady=5, padx=10)
        self.body_text = scrolledtext.ScrolledText(self.main_frame, width=60, height=10, wrap=tk.WORD, font=("Arial", 10))
        self.body_text.grid(row=8, column=1, pady=5, padx=10, sticky='ew')
        
        # Button to load resume
        load_resume_btn = ttk.Button(self.main_frame, text="Load Resume (PDF)", command=self.load_resume)
        load_resume_btn.grid(row=9, column=0, pady=5, padx=10, sticky='ew')
        
        # Button to send email
        send_btn = ttk.Button(self.main_frame, text="Send Email", command=self.send_email)
        send_btn.grid(row=9, column=1, pady=10, padx=10, sticky='ew')
        
        # Progress bar for long operations
        self.progress = ttk.Progressbar(self.main_frame, mode='indeterminate')
        self.progress.grid(row=10, column=0, columnspan=3, sticky='ew', pady=2)
        
        # Status bar at the bottom
        self.status_var = tk.StringVar()
        status_bar = ttk.Label(self.main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=11, column=0, columnspan=3, sticky='ew', pady=5)
        self.status_var.set("Ready")
        
        # Configure grid for resizing
        self.main_frame.columnconfigure(1, weight=1)
        self.main_frame.rowconfigure(8, weight=1)
    
    def create_settings_frame(self):
        # API settings
        api_frame = ttk.LabelFrame(self.settings_frame, text="API Settings")
        api_frame.pack(fill="x", padx=10, pady=10)
        
        api_url_label = ttk.Label(api_frame, text="LLM Studio API URL:")
        api_url_label.grid(row=0, column=0, sticky="w", padx=10, pady=5)
        self.api_url_entry = ttk.Entry(api_frame, width=40)
        self.api_url_entry.grid(row=0, column=1, pady=5)
        self.api_url_entry.insert(0, self.LLM_API_BASE_URL)
        
        # API method selection
        method_label = ttk.Label(api_frame, text="API Method:")
        method_label.grid(row=1, column=0, sticky="w", padx=10, pady=5)
        self.api_method_var = tk.StringVar(value="completions")
        method_menu = ttk.Combobox(api_frame, textvariable=self.api_method_var,
                                 values=["completions", "chat/completions", "generate"],
                                 state="readonly", width=37)
        method_menu.grid(row=1, column=1, pady=5)
        
        model_label = ttk.Label(api_frame, text="Model Name:")
        model_label.grid(row=2, column=0, sticky="w", padx=10, pady=5)
        self.model_entry = ttk.Entry(api_frame, width=40)
        self.model_entry.grid(row=2, column=1, pady=5)
        self.model_entry.insert(0, "local-model")
        
        # Timeout settings
        timeout_label = ttk.Label(api_frame, text="API Timeout (seconds):")
        timeout_label.grid(row=3, column=0, sticky="w", padx=10, pady=5)
        self.timeout_entry = ttk.Entry(api_frame, width=10)
        self.timeout_entry.grid(row=3, column=1, pady=5, sticky="w")
        self.timeout_entry.insert(0, str(self.API_TIMEOUT))
        
        test_api_btn = ttk.Button(api_frame, text="Test Connection", command=self.test_api_connection)
        test_api_btn.grid(row=4, column=1, pady=5, sticky="w")
        
        # SMTP settings
        smtp_frame = ttk.LabelFrame(self.settings_frame, text="SMTP Settings")
        smtp_frame.pack(fill="x", padx=10, pady=10)
        
        smtp_server_label = ttk.Label(smtp_frame, text="SMTP Server:")
        smtp_server_label.grid(row=0, column=0, sticky="w", padx=10, pady=5)
        self.smtp_server_entry = ttk.Entry(smtp_frame, width=40)
        self.smtp_server_entry.grid(row=0, column=1, pady=5)
        self.smtp_server_entry.insert(0, "smtp.gmail.com")  # Default value
        
        smtp_port_label = ttk.Label(smtp_frame, text="SMTP Port:")
        smtp_port_label.grid(row=1, column=0, sticky="w", padx=10, pady=5)
        self.smtp_port_entry = ttk.Entry(smtp_frame, width=10)
        self.smtp_port_entry.grid(row=1, column=1, pady=5, sticky="w")
        self.smtp_port_entry.insert(0, "587")  # Default value
        
        save_settings_btn = ttk.Button(self.settings_frame, text="Save Settings", command=self.save_settings)
        save_settings_btn.pack(pady=10)
    
    def create_about_frame(self):
        about_title_label = ttk.Label(self.about_frame, text="Cold Email Generator v3.0", style="Header.TLabel")
        about_title_label.pack(pady=10)
        
        about_dev_label = ttk.Label(self.about_frame, 
                                  text="Developed by: Chirag Solanki, Charinee Pandaw, Ayushi Tailor",
                                  font=("Arial", 12), background="#E3F2FD")
        about_dev_label.pack(pady=5)
        
        desc_text = ("Cold Email Generator is a professional tool designed to help job seekers and "
                   "professionals craft personalized cold emails. The application uses offline AI to generate "
                   "tailored email content based on your requirements and preferences.")
        
        about_desc_label = ttk.Label(self.about_frame, text=desc_text, 
                                   wraplength=600, justify=tk.CENTER,
                                   font=("Arial", 10), background="#E3F2FD")
        about_desc_label.pack(pady=10)
        
        features_frame = ttk.LabelFrame(self.about_frame, text="Key Features")
        features_frame.pack(padx=20, pady=10, fill="x")
        
        features = [
            "Offline AI-powered email content generation",
            "Multiple tone and style options",
            "Resume attachment capability",
            "Bulk email sending with CSV import",
            "Enhanced timeout handling for slow connections"
        ]
        
        for i, feature in enumerate(features):
            ttk.Label(features_frame, text=f"• {feature}",
                    background="#E3F2FD").pack(anchor="w", padx=20, pady=2)
    
    def show_progress(self):
        """Show progress bar for long operations"""
        self.progress.start(10)
    
    def hide_progress(self):
        """Hide progress bar"""
        self.progress.stop()
    
    def update_status_with_dots(self, base_message, duration=0):
        """Update status with animated dots to show progress"""
        if duration == 0:
            self.status_var.set(base_message)
            return
            
        def animate():
            for i in range(duration * 4):  # Update every 0.25 seconds
                dots = "." * (i % 4)
                self.status_var.set(f"{base_message}{dots}")
                self.root.update()
                time.sleep(0.25)
        
        threading.Thread(target=animate, daemon=True).start()
    
    def toggle_password(self):
        """Toggle password visibility"""
        if self.password_entry.cget('show') == '*':
            self.password_entry.config(show='')
            self.toggle_btn.config(text='Hide')
        else:
            self.password_entry.config(show='*')
            self.toggle_btn.config(text='Show')
    
    def load_csv(self):
        """Load recipient emails from CSV file"""
        path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if not path:
            return
        
        try:
            with open(path, newline='', encoding='utf-8') as f:
                reader = csv.reader(f)
                emails = []
                for row in reader:
                    if row and '@' in row[0]:  # Basic validation for email format
                        emails.append(row[0].strip())
            
            if emails:
                existing = self.recipient_entry.get().strip()
                all_emails = (existing + ", " if existing else "") + ", ".join(emails)
                self.recipient_entry.delete(0, tk.END)
                self.recipient_entry.insert(0, all_emails)
                self.status_var.set(f"Loaded {len(emails)} email(s) from CSV")
            else:
                messagebox.showinfo("No Emails Found", "No valid email addresses found in the CSV file.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read CSV: {str(e)}")
    
    def load_resume(self):
        """Load resume PDF file"""
        path = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")])
        if path:
            self.resume_path = path
            filename = os.path.basename(path)
            self.status_var.set(f"Resume loaded: {filename}")
    
    def get_current_timeout(self):
        """Get current timeout setting from UI"""
        try:
            return int(self.timeout_entry.get())
        except (ValueError, AttributeError):
            return self.API_TIMEOUT
    
    def make_api_request_with_retry(self, endpoint, payload, headers, method_name):
        """Make API request with retry logic and proper timeout handling"""
        timeout = self.get_current_timeout()
        
        for attempt in range(self.MAX_RETRIES):
            try:
                self.status_var.set(f"API attempt {attempt + 1}/{self.MAX_RETRIES} - Please wait...")
                self.root.update()
                
                # Use session for connection reuse
                with requests.Session() as session:
                    session.headers.update(headers)
                    
                    response = session.post(
                        endpoint, 
                        json=payload, 
                        timeout=(10, timeout),  # (connection_timeout, read_timeout)
                        stream=False
                    )
                    
                    if response.status_code == 200:
                        return response
                    elif response.status_code == 504:  # Gateway timeout
                        self.status_var.set(f"Server timeout on attempt {attempt + 1}, retrying...")
                        if attempt < self.MAX_RETRIES - 1:
                            time.sleep(2 ** attempt)  # Exponential backoff
                            continue
                    else:
                        self.status_var.set(f"API returned status {response.status_code}")
                        
            except requests.exceptions.Timeout:
                self.status_var.set(f"Request timed out on attempt {attempt + 1}")
                if attempt < self.MAX_RETRIES - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
            except requests.exceptions.ConnectionError:
                self.status_var.set(f"Connection failed on attempt {attempt + 1}")
                if attempt < self.MAX_RETRIES - 1:
                    time.sleep(2 ** attempt)
                    continue
            except Exception as e:
                self.status_var.set(f"Request failed: {str(e)}")
                break
        
        return None
    
    def generate_email(self):
        """Generate email content using LLM Studio API with enhanced timeout handling"""
        if not self.recipient_entry.get() or not self.subject_entry.get():
            messagebox.showwarning("Missing Information", "Please provide recipient email and subject.")
            return
        
        self.show_progress()
        self.status_var.set("Generating email content - This may take a few minutes...")
        self.root.update()
        
        # Create a more detailed prompt for better results
        prompt = (
            f"Write a {self.tone_var.get()} cold email for a job application to {self.recipient_entry.get().split(',')[0]} "
            f"with the subject: {self.subject_entry.get()}. "
            f"The email should be {self.length_var.get()} in length. "
            f"The job requirements are: {self.requirements_entry.get() or 'Not specified'}. "
            f"Make it engaging, professional, and highlight relevant skills. "
            f"Include a polite request for an interview or follow-up at the end."
        )
        
        # Use threading to prevent UI freezing
        def api_call():
            try:
                api_url = self.api_url_entry.get() or self.LLM_API_BASE_URL
                model = self.model_entry.get() or "local-model"
                method = self.api_method_var.get()
                
                headers = {"Content-Type": "application/json"}
                
                # Try different API formats based on selected method
                if method == "chat/completions":
                    # OpenAI-style chat completions
                    endpoint = f"{api_url}/v1/chat/completions"
                    payload = {
                        "model": model,
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.7,
                        "max_tokens": 1024
                    }
                elif method == "completions":
                    # Simple completions endpoint
                    endpoint = f"{api_url}/v1/completions"
                    payload = {
                        "model": model,
                        "prompt": prompt,
                        "temperature": 0.7,
                        "max_tokens": 1024
                    }
                else:  # generate or custom
                    # Try direct generate endpoint
                    endpoint = f"{api_url}/generate"
                    payload = {
                        "prompt": prompt,
                        "max_length": 1024,
                        "temperature": 0.7
                    }
                
                # First attempt with selected method
                response = self.make_api_request_with_retry(endpoint, payload, headers, method)
                
                if response and response.status_code == 200:
                    email_text = self.extract_response_text(response.json(), method)
                    if email_text:
                        self.body_text.delete("1.0", tk.END)
                        self.body_text.insert("1.0", email_text)
                        self.status_var.set("Email generated successfully")
                        self.hide_progress()
                        return
                
                # If first attempt fails, try fallback methods
                self.status_var.set("Trying alternative API methods...")
                self.root.update()
                self.try_fallback_methods(api_url, prompt, model)
                
            except Exception as e:
                self.status_var.set(f"Generation error: {str(e)}")
                messagebox.showerror("API Error", f"Failed to generate email: {str(e)}")
            finally:
                self.hide_progress()
        
        threading.Thread(target=api_call, daemon=True).start()
    
    def extract_response_text(self, response_json, method):
        """Extract text from different API response formats"""
        try:
            if method == "chat/completions":
                return response_json.get("choices", [{}])[0].get("message", {}).get("content", "")
            elif method == "completions":
                return response_json.get("choices", [{}])[0].get("text", "")
            else:  # generate or other
                # Try common response fields
                return (response_json.get("text") or 
                       response_json.get("generated_text") or
                       response_json.get("response") or
                       response_json.get("output") or
                       str(response_json))
        except Exception:
            return ""
    
    def try_fallback_methods(self, api_url, prompt, model):
        """Try different API endpoints as fallbacks with enhanced timeout handling"""
        fallback_configs = [
            # Try without /v1 prefix
            {
                "endpoint": f"{api_url}/chat/completions",
                "payload": {
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.7,
                    "max_tokens": 1024
                },
                "method": "chat/completions"
            },
            {
                "endpoint": f"{api_url}/completions",
                "payload": {
                    "model": model,
                    "prompt": prompt,
                    "temperature": 0.7,
                    "max_tokens": 1024
                },
                "method": "completions"
            },
            # Try simple POST to base URL
            {
                "endpoint": api_url,
                "payload": {
                    "prompt": prompt,
                    "max_tokens": 1024
                },
                "method": "generate"
            }
        ]
        
        headers = {"Content-Type": "application/json"}
        
        for config in fallback_configs:
            self.status_var.set(f"Trying {config['method']} method...")
            self.root.update()
            
            response = self.make_api_request_with_retry(
                config["endpoint"], 
                config["payload"], 
                headers, 
                config["method"]
            )
            
            if response and response.status_code == 200:
                email_text = self.extract_response_text(response.json(), config["method"])
                if email_text and len(email_text.strip()) > 10:  # Reasonable content check
                    self.body_text.delete("1.0", tk.END)
                    self.body_text.insert("1.0", email_text)
                    self.status_var.set(f"Email generated successfully (using {config['method']})")
                    return
        
        # If all methods fail, show error
        self.status_var.set("Failed to generate email with any API method")
        messagebox.showerror("Generation Error", 
                           f"Could not generate email after {self.MAX_RETRIES} attempts per method. "
                           "Please check:\n"
                           "1. LLM Studio is running\n"
                           "2. API URL is correct\n"
                           "3. Model is loaded\n"
                           "4. Network connection is stable")
    
    def send_email(self):
        """Send the email to recipient(s)"""
        sender = self.sender_entry.get()
        password = self.password_entry.get()
        recipients = [email.strip() for email in self.recipient_entry.get().split(",") if email.strip()]
        subject = self.subject_entry.get()
        body = self.body_text.get("1.0", tk.END)
        
        if not sender or not password or not recipients or not subject or not body.strip():
            messagebox.showwarning("Missing Information", "Please fill in all required fields.")
            return
        
        self.show_progress()
        self.status_var.set("Sending email - Please wait...")
        self.root.update()
        
        # Use threading to prevent UI freezing
        def send_mail_thread():
            try:
                # Extended timeout for SMTP operations
                server = smtplib.SMTP(self.smtp_server_entry.get(), int(self.smtp_port_entry.get()))
                server.set_debuglevel(0)  # Set to 1 for debugging
                server.timeout = 60  # 60 second timeout for SMTP operations
                
                self.status_var.set("Connecting to SMTP server...")
                self.root.update()
                server.starttls()
                
                self.status_var.set("Authenticating...")
                self.root.update()
                server.login(sender, password)
                
                sent_count = 0
                for i, recipient in enumerate(recipients):
                    self.status_var.set(f"Sending to {recipient} ({i+1}/{len(recipients)})...")
                    self.root.update()
                    
                    # Create message
                    msg = MIMEMultipart()
                    msg['From'] = sender
                    msg['To'] = recipient
                    msg['Subject'] = subject
                    
                    # Attach body
                    msg.attach(MIMEText(body, 'plain'))
                    
                    # Attach resume if provided
                    if hasattr(self, 'resume_path') and self.resume_path and os.path.exists(self.resume_path):
                        with open(self.resume_path, 'rb') as file:
                            part = MIMEApplication(file.read(), Name=os.path.basename(self.resume_path))
                        part['Content-Disposition'] = f'attachment; filename="{os.path.basename(self.resume_path)}"'
                        msg.attach(part)
                    
                    # Send with retry logic
                    try:
                        server.send_message(msg)
                        sent_count += 1
                        time.sleep(1)  # Small delay between emails
                    except Exception as send_error:
                        self.status_var.set(f"Failed to send to {recipient}: {str(send_error)}")
                        continue
                
                server.quit()
                self.status_var.set(f"Successfully sent {sent_count}/{len(recipients)} emails")
                messagebox.showinfo("Success", f"Email sent to {sent_count}/{len(recipients)} recipient(s)")
                
            except Exception as e:
                self.status_var.set("Failed to send email")
                messagebox.showerror("Send Error", f"Failed to send email: {str(e)}")
            finally:
                self.hide_progress()
        
        threading.Thread(target=send_mail_thread, daemon=True).start()
    
    def test_api_connection(self):
        """Test connection to the LLM Studio API with enhanced timeout handling"""
        api_url = self.api_url_entry.get() or self.LLM_API_BASE_URL
        model = self.model_entry.get() or "local-model"
        
        self.show_progress()
        self.status_var.set("Testing API connection - This may take up to 30 seconds...")
        self.root.update()
        
        def test_connection():
            try:
                # Test endpoints to try
                test_endpoints = [
                    f"{api_url}/v1/models",
                    f"{api_url}/models",
                    f"{api_url}/v1/chat/completions",
                    f"{api_url}/chat/completions",
                    f"{api_url}/v1/completions",
                    f"{api_url}/completions",
                    f"{api_url}/generate",
                    api_url  # Base URL
                ]
                
                headers = {"Content-Type": "application/json"}
                working_endpoints = []
                
                # Test GET endpoints (models) with extended timeout
                for endpoint in test_endpoints[:2]:
                    try:
                        self.status_var.set(f"Testing GET {endpoint}...")
                        self.root.update()
                        response = requests.get(endpoint, timeout=self.CONNECTION_TIMEOUT)
                        if response.status_code == 200:
                            working_endpoints.append(f"GET {endpoint} - Status: {response.status_code}")
                    except Exception:
                        pass
                
                # Test POST endpoints with simple request
                simple_payloads = [
                    # Chat completions format
                    {
                        "model": model,
                        "messages": [{"role": "user", "content": "Test"}],
                        "max_tokens": 10
                    },
                    # Simple completions format
                    {
                        "model": model,
                        "prompt": "Test",
                        "max_tokens": 10
                    },
                    # Basic format
                    {
                        "prompt": "Test",
                        "max_tokens": 10
                    }
                ]
                
                for endpoint in test_endpoints[2:]:
                    self.status_var.set(f"Testing POST {endpoint}...")
                    self.root.update()
                    
                    for payload in simple_payloads:
                        try:
                            response = requests.post(
                                endpoint, 
                                headers=headers, 
                                json=payload, 
                                timeout=(5, self.CONNECTION_TIMEOUT)
                            )
                            if response.status_code == 200:
                                working_endpoints.append(f"POST {endpoint} - Status: {response.status_code}")
                                break  # Found working payload for this endpoint
                        except requests.exceptions.Timeout:
                            self.status_var.set(f"Timeout testing {endpoint}")
                            continue
                        except Exception:
                            continue
                
                if working_endpoints:
                    self.status_var.set("API connection successful")
                    endpoint_list = "\n".join(working_endpoints)
                    messagebox.showinfo("Connection Test", 
                                      f"Successfully connected to LLM Studio!\n\nWorking endpoints:\n{endpoint_list}")
                else:
                    self.status_var.set("API connection failed")
                    messagebox.showerror("Connection Test", 
                                       "Could not connect to any LLM Studio endpoints. "
                                       "Please check that LLM Studio is running on the correct port and try increasing the timeout.")
                
            except Exception as e:
                self.status_var.set(f"Connection test failed: {str(e)}")
                messagebox.showerror("Connection Error", f"Connection test failed: {str(e)}")
            finally:
                self.hide_progress()
        
        threading.Thread(target=test_connection, daemon=True).start()
    
    def save_settings(self):
        """Save application settings"""
        try:
            # Update timeout setting
            timeout_value = int(self.timeout_entry.get())
            if timeout_value > 0:
                self.API_TIMEOUT = timeout_value
                messagebox.showinfo("Settings", f"Settings saved successfully!\nAPI Timeout set to {timeout_value} seconds")
                self.status_var.set("Settings saved")
            else:
                messagebox.showwarning("Invalid Timeout", "Timeout must be greater than 0")
        except ValueError:
            messagebox.showwarning("Invalid Timeout", "Please enter a valid number for timeout")

def main():
    """Main function to start the application"""
    root = tk.Tk()
    app = ColdEmailGenerator(root)
    
    # Center window on screen
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry('{}x{}+{}+{}'.format(width, height, x, y))
    
    root.mainloop()

if __name__ == "__main__":
    main()