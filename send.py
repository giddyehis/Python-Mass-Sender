import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from tqdm import tqdm
from colorama import Fore, Style, init
import os
import sys
import time
from datetime import datetime

# Initialize colorama
init(autoreset=True)

# File paths
recipients_file = "recipients.txt"
letter_file = "letter.html"

# Email configuration (will be set during runtime)
sender_email = None
sender_name = None
subject = None
email_password = None

# SMTP configuration (will be set during runtime)
smtp_server = None
smtp_port = None

# Settings
send_limit = None
strict_mode = False
delay_between_emails = 0  # Default no delay
success_count = 0
fail_count = 0
current_position = 0

def print_banner():
    """Display a cool banner."""
    print(Fore.CYAN + r"""
   ____                 __  __           _       _             
  / ___| ___  ___ ___  |  \/  | ___   __| |_   _| | ___  ___  
 | |  _ / _ \/ __/ __| | |\/| |/ _ \ / _` | | | | |/ _ \/ __| 
 | |_| |  __/\__ \__ \ | |  | | (_) | (_| | |_| | |  __/\__ \ 
  \____|\___||___/___/ |_|  |_|\___/ \__,_|\__,_|_|\___||___/ 
    """)
    print(Fore.YELLOW + "🚀 Chase the Cheese v3.1")
    print(Fore.MAGENTA + "="*50 + Style.RESET_ALL + "\n")

def print_config_info():
    """Display the sender configuration information."""
    print(Fore.CYAN + "\n📧 Current Configuration:")
    print(Fore.YELLOW + f"  Sender Name: {Fore.WHITE}{sender_name}")
    print(Fore.YELLOW + f"  Sender Email: {Fore.WHITE}{sender_email}")
    print(Fore.YELLOW + f"  Email Subject: {Fore.WHITE}{subject}")
    print(Fore.YELLOW + f"  SMTP Server: {Fore.WHITE}{smtp_server}")
    print(Fore.YELLOW + f"  SMTP Port: {Fore.WHITE}{smtp_port}")
    print(Fore.YELLOW + f"  Send Limit: {Fore.WHITE}{send_limit if send_limit else 'No limit'}")
    print(Fore.YELLOW + f"  Strict Mode: {Fore.WHITE}{'ON' if strict_mode else 'OFF'}")
    print(Fore.YELLOW + f"  Delay Between Emails: {Fore.WHITE}{delay_between_emails} seconds")
    print(Fore.YELLOW + f"  Current Position: {Fore.WHITE}{current_position}")
    print(Fore.YELLOW + f"  Success/Fail: {Fore.GREEN}{success_count}✅ {Fore.RED}{fail_count}❌\n")

def get_user_input(prompt, default=None, password=False):
    """Get user input with optional default value."""
    if default:
        prompt = f"{prompt} [{default}]: "
    else:
        prompt = f"{prompt}: "
    
    if password:
        import getpass
        user_input = getpass.getpass(prompt)
    else:
        user_input = input(prompt)
    
    return user_input if user_input else default

def configure_settings():
    """Configure initial settings."""
    global sender_email, sender_name, subject, email_password, smtp_server, smtp_port
    global send_limit, strict_mode, delay_between_emails
    
    print_banner()
    print(Fore.CYAN + "⚙️ Initial Configuration")
    
    # Email settings
    sender_email = get_user_input("Enter sender email")
    sender_name = get_user_input("Enter sender name", "Dropbox")
    subject = get_user_input("Enter email subject", "Julie sent you a document")
    email_password = get_user_input("Enter email password", password=True)
    
    # SMTP settings
    smtp_server = get_user_input("Enter SMTP server", "smtp.zoho.com")
    smtp_port = int(get_user_input("Enter SMTP port", "587"))
    
    # Sending settings
    limit_input = get_user_input("Set send limit (leave empty for no limit)", "")
    send_limit = int(limit_input) if limit_input.isdigit() else None
    
    strict_mode = get_user_input("Enable strict mode? (y/n)", "n").lower() == 'y'
    
    delay_input = get_user_input("Set delay between emails in seconds (0 for no delay)", "0")
    delay_between_emails = max(0, float(delay_input))  # Ensure non-negative value

def read_recipients(file_path):
    """Read recipients from a file, one email per line."""
    with open(file_path, "r") as file:
        recipients = [line.strip() for line in file if line.strip()]
    return recipients

def read_letter(file_path):
    """Read email content from a file."""
    with open(file_path, "r") as file:
        content = file.read()
    return content

def create_email(recipient_email, html_body):
    """Create an email message for a single recipient."""
    # Personalize the HTML content by replacing the recipient placeholder
    personalized_html = html_body.replace("recipient@email.com", recipient_email)
    
    message = MIMEMultipart()
    message["From"] = f"{sender_name} <{sender_email}>"
    message["To"] = recipient_email
    message["Subject"] = subject
    message.attach(MIMEText(personalized_html, "html"))
    return message

def show_pause_menu(reason):
    """Display pause menu with options."""
    print(Fore.YELLOW + f"\n⏸️ Sending Paused - {reason}")
    print(Fore.CYAN + "\nOptions:")
    print(Fore.GREEN + "  1. Continue with current settings")
    print(Fore.BLUE + "  2. Change SMTP configuration")
    print(Fore.MAGENTA + "  3. Change delay between emails")
    print(Fore.RED + "  4. Exit program")
    
    while True:
        choice = input(Fore.MAGENTA + "\nSelect an option (1-4): ")
        if choice in ['1', '2', '3', '4']:
            return choice
        print(Fore.RED + "Invalid choice. Please enter 1, 2, 3, or 4.")

def update_smtp_settings():
    """Update SMTP server settings."""
    global sender_email, email_password, smtp_server, smtp_port
    
    print(Fore.CYAN + "\n🔄 Updating SMTP Configuration")
    sender_email = get_user_input("Enter sender email", sender_email)
    email_password = get_user_input("Enter email password", password=True)
    smtp_server = get_user_input("Enter SMTP server", smtp_server)
    smtp_port = int(get_user_input("Enter SMTP port", str(smtp_port)))
    
    print(Fore.GREEN + "\n✅ SMTP settings updated successfully!")

def update_delay_setting():
    """Update the delay between emails."""
    global delay_between_emails
    
    print(Fore.CYAN + "\n⏱️ Updating Delay Setting")
    delay_input = get_user_input("Enter new delay between emails in seconds", str(delay_between_emails))
    delay_between_emails = max(0, float(delay_input))  # Ensure non-negative value
    
    print(Fore.GREEN + f"\n✅ Delay set to {delay_between_emails} seconds!")

def print_status_report(start_time, total_emails):
    """Print a detailed status report."""
    elapsed_time = time.time() - start_time
    elapsed_str = time.strftime("%H:%M:%S", time.gmtime(elapsed_time))
    
    print(Fore.CYAN + "\n📊 Current Status Report:")
    print(Fore.YELLOW + f"  Elapsed Time: {Fore.WHITE}{elapsed_str}")
    print(Fore.YELLOW + f"  Emails Processed: {Fore.WHITE}{current_position}/{total_emails}")
    print(Fore.YELLOW + f"  Success Rate: {Fore.WHITE}{success_count}/{current_position} ({success_count/current_position*100:.1f}%)")
    print(Fore.YELLOW + f"  Current SMTP: {Fore.WHITE}{smtp_server}:{smtp_port}")
    print(Fore.YELLOW + f"  Current Delay: {Fore.WHITE}{delay_between_emails} seconds")
    print(Fore.YELLOW + f"  Estimated Completion: {Fore.WHITE}{estimate_completion_time(start_time, current_position, total_emails)}")

def estimate_completion_time(start_time, current, total):
    """Estimate completion time."""
    if current == 0:
        return "Calculating..."
    
    elapsed = time.time() - start_time
    time_per_email = elapsed / current
    remaining = time_per_email * (total - current) + (delay_between_emails * (total - current))
    
    if remaining > 3600:
        return f"{remaining/3600:.1f} hours"
    elif remaining > 60:
        return f"{remaining/60:.1f} minutes"
    else:
        return f"{remaining:.0f} seconds"

def send_emails():
    """Main function to send emails."""
    global success_count, fail_count, current_position
    
    try:
        # Read recipients and email content
        recipient_emails = read_recipients(recipients_file)
        total_emails = len(recipient_emails)
        html_body = read_letter(letter_file)
        
        start_time = time.time()
        
        print_banner()
        print_config_info()
        print(Fore.CYAN + f"📨 Preparing to send to {total_emails} recipients...\n")
        
        # Initialize SMTP connection
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, email_password)
        
        # Progress bar for sending emails
        with tqdm(
            initial=current_position,
            total=total_emails,
            desc=Fore.YELLOW + "Sending Emails",
            unit="email",
            bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]"
        ) as pbar:
            while current_position < total_emails:
                # Check if we've reached the send limit
                if send_limit and (current_position % send_limit == 0) and (current_position > 0):
                    choice = show_pause_menu(f"Reached send limit of {send_limit}")
                    
                    if choice == '2':
                        server.quit()
                        update_smtp_settings()
                        server = smtplib.SMTP(smtp_server, smtp_port)
                        server.starttls()
                        server.login(sender_email, email_password)
                    elif choice == '3':
                        update_delay_setting()
                    elif choice == '4':
                        print(Fore.YELLOW + "\n🛑 Program stopped by user.")
                        server.quit()
                        return
                    
                    print_config_info()
                    print(Fore.CYAN + f"📨 Resuming sending from position {current_position}...\n")
                
                recipient = recipient_emails[current_position]
                
                try:
                    # Show the email being sent in the terminal
                    print(Fore.CYAN + f"\n✉️ Sending to: {Fore.WHITE}{recipient}")
                    print(Fore.MAGENTA + f"🔗 Using SMTP: {smtp_server}:{smtp_port}")
                    
                    message = create_email(recipient, html_body)
                    server.sendmail(sender_email, recipient, message.as_string())
                    success_count += 1
                    current_position += 1
                    pbar.update(1)
                    
                    # Print status every 10 emails
                    if current_position % 10 == 0:
                        print_status_report(start_time, total_emails)
                    
                    # Apply delay if set
                    if delay_between_emails > 0 and current_position < total_emails:
                        print(Fore.MAGENTA + f"⏳ Waiting {delay_between_emails} seconds before next email...")
                        pbar.set_description(Fore.YELLOW + f"Sending Emails (Waiting {delay_between_emails}s)")
                        time.sleep(delay_between_emails)
                        pbar.set_description(Fore.YELLOW + "Sending Emails")
                    
                except Exception as e:
                    fail_count += 1
                    error_time = datetime.now().strftime("%H:%M:%S")
                    print(Fore.RED + f"\n⚠️ [{error_time}] Failed to send to {recipient}: {str(e)}")
                    
                    if strict_mode:
                        choice = show_pause_menu(f"Error encountered: {str(e)}")
                        
                        if choice == '2':
                            server.quit()
                            update_smtp_settings()
                            server = smtplib.SMTP(smtp_server, smtp_port)
                            server.starttls()
                            server.login(sender_email, email_password)
                        elif choice == '3':
                            update_delay_setting()
                        elif choice == '4':
                            print(Fore.YELLOW + "\n🛑 Program stopped by user.")
                            server.quit()
                            return
                        
                        print_config_info()
                        print(Fore.CYAN + f"📨 Resuming sending from position {current_position}...\n")
                    else:
                        current_position += 1
                        pbar.update(1)
        
        server.quit()
        print(Fore.GREEN + f"\n✅ Successfully sent {success_count} emails!")
        print(Fore.RED + f"❌ Failed to send {fail_count} emails.")
        print(Fore.CYAN + f"📊 Success rate: {success_count/total_emails*100:.1f}%")
    
    except KeyboardInterrupt:
        print(Fore.YELLOW + "\n🛑 Program interrupted by user. Current progress saved.")
    except Exception as e:
        print(Fore.RED + f"\n❌ Critical error: {e}")
        # Instead of quitting, offer to continue
        choice = input(Fore.MAGENTA + "\nContinue anyway? (y/n): ").lower()
        if choice == 'y':
            send_emails()  # Restart sending
        else:
            print(Fore.YELLOW + "\n🛑 Program stopped by user.")
    finally:
        if 'server' in locals():
            try:
                server.quit()
            except:
                pass

if __name__ == "__main__":
    configure_settings()
    send_emails()
