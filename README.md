## Chase the Cheese – Bulk Email Sender

This directory contains a Python script for sending a personalised HTML email to a list of recipients over SMTP.

- **`send.py`** – interactive bulk sender with progress bar, configurable SMTP, send limits, delays and a pause/reconfigure menu.
- **`recipients.txt`** – list of recipient email addresses (one per line).
- **`letter.html`** – HTML email template (can include a placeholder for the recipient address).

The script identifies itself as **“Chase the Cheese v3.1”** in the terminal banner.

---

## 1. Requirements

- **Python 3.8+**
- Internet access to reach your SMTP provider.

### Python dependencies

- `colorama` – colored terminal output
- `tqdm` – progress bar

Install with:

```bash
pip install colorama tqdm
```

Standard‑library modules such as `smtplib`, `email`, `time`, and `datetime` are used and do not require separate installation.

---

## 2. Files and structure

All paths are relative to the `Sender` directory unless otherwise noted:

- **`send.py`** – main script to run.
- **`recipients.txt`** – plain text file containing recipient emails, one per line:

  ```text
  alice@example.com
  bob@example.org
  charlie@example.net
  ```

- **`letter.html`** – HTML email body.  
  The script will:
  - Load the entire file into memory once.
  - For each recipient, replace the placeholder string `recipient@email.com`
    with the actual recipient address before sending.

You can freely edit `recipients.txt` and `letter.html` to suit your campaign.

---

## 3. Running the sender

From the `Sender` directory:

```bash
cd Sender
python3 send.py
```

You will see a banner and then an **Initial Configuration** section where you answer interactive prompts.

### Initial configuration prompts

The script asks for:

- **Sender email** – the email address you will authenticate with.
- **Sender name** – default: `Dropbox` (used in the `From:` header as `Sender Name <sender@example.com>`).
- **Email subject** – default: `Julie sent you a document`.
- **Email password** – entered securely (no echo) using `getpass`.
- **SMTP server** – default: `smtp.zoho.com` (change this to your provider).
- **SMTP port** – default: `587` (STARTTLS).
- **Send limit** – optional; maximum number of emails to send before pausing. Leave empty for no limit.
- **Strict mode** – `y/n`. In strict mode the script pauses after **any** send error and lets you change settings or exit.
- **Delay between emails (seconds)** – default: `0` (no delay).

After configuration, the script:

1. Reads recipients from `recipients.txt`.
2. Reads the HTML template from `letter.html`.
3. Connects to the SMTP server, starts TLS, and logs in.
4. Iterates through each recipient, creating a personalised email and sending it.
5. Shows a `tqdm` progress bar and additional status/log lines in the terminal.

---

## 4. Features and behaviour

### Personalisation

- For each recipient, `send.py` replaces the placeholder string:

  ```text
  recipient@email.com
  ```

  in `letter.html` with the actual recipient’s email address before sending.

### Progress and status

During sending, the script:

- Displays a **progress bar** with counts, rates, and estimated remaining time.
- Prints per‑recipient logs (to which address it’s sending, what SMTP server is being used).
- Tracks **success** and **failure** counts and prints a summary at the end.

### Send limits and pause menu

If you set a **send limit** (for example, `100`), then every time the total sent count reaches a multiple of that limit, sending is **paused** and you are shown a menu:

1. Continue with current settings.
2. Change SMTP configuration (address, port, credentials).
3. Change delay between emails.
4. Exit program.

After adjusting settings or choosing to continue, the script resumes from the current position in the recipient list.

### Strict mode

If **strict mode** is enabled:

- On any per‑recipient error (e.g., SMTP error, connection issue, rejected address), the script:
  - Logs the failure and increments the failure counter.
  - Opens the same **pause menu** with options to continue, update SMTP, change delay, or exit.
- This is useful when you want tight control and to react immediately to errors.

If strict mode is **off**:

- Errors are logged and counted, but the script automatically proceeds to the next recipient.

### Delay between emails

- You can configure a delay (in seconds) between each send.
- If you set a non‑zero delay, the script:
  - Waits the requested number of seconds after each email.
  - Updates the progress bar description to show the wait.

This is helpful to stay within provider rate limits or to avoid aggressive throttling.

### Interruption and errors

- **Ctrl+C** (KeyboardInterrupt):
  - Gracefully stops the loop and prints that progress has been saved up to the current position.
- Unexpected **critical errors**:
  - Are printed with a message.
  - You then get the choice to **continue anyway** (which restarts the sending loop with the current state) or exit.
- In all cases the script attempts to cleanly `QUIT` the SMTP session if it is still open.

---

## 5. Customising the campaign

### Editing the HTML template

- Modify `letter.html` to match your desired design and content.
- Keep at least one instance of the placeholder string `recipient@email.com`
  where you want the recipient’s address to appear; the script will substitute it per recipient.
- Make sure your HTML renders well in common email clients (Gmail, Outlook, Apple Mail, etc.).

### Changing the sender identity

- Adjust:
  - **Sender name**
  - **Sender email**
  - **Subject line**
- The script builds the `From:` header as:

  ```text
  Sender Name <sender@example.com>
  ```

  so choose values that match your domain and deliverability strategy.

---

## 6. Usage notes and best practices

- Use SMTP credentials that are allowed for bulk or campaign sending (some personal accounts prohibit this).
- Respect your provider’s **rate limits**:
  - Use the delay setting.
  - Consider a reasonable send limit and pause to rotate or cool down.
- Keep `recipients.txt` clean:
  - One email per line.
  - No extra commas or other separators.
- For better deliverability, send only to verified/opt‑in lists and avoid sending to obvious non‑existent addresses.

---

## 7. Legal notice

This script is a generic bulk email sender.  
How you use it is your responsibility:

- Make sure your campaigns comply with laws such as CAN‑SPAM, GDPR, and local anti‑spam regulations.
- Respect the terms of service of your SMTP provider and email service.
- Always obtain consent from recipients where required.

