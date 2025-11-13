import os
import random
from flask import Flask, request, jsonify
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

app = Flask(__name__)

# --- Config ---
# Load credentials from environment variables
ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID')
AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN')
TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER')
MY_TEST_NUMBER = os.environ.get('MY_PERSONAL_PHONE_NUMBER')

# --- Twilio Client ---
if not ACCOUNT_SID or not AUTH_TOKEN or not TWILIO_PHONE_NUMBER:
    print("WARNING: Twilio env vars not set. SMS will fail.")
    client = None
else:
    client = Client(ACCOUNT_SID, AUTH_TOKEN)


# --- Core Functions ---

def send_alert_sms(alert_message):
    """Sends a notification via Twilio."""
    if not client or not MY_TEST_NUMBER:
        print(f"SMS not sent. Client or test number missing.")
        return False, "Twilio client not configured."

    try:
        message = client.messages.create(
            body=alert_message,
            from_=TWILIO_PHONE_NUMBER,
            to=MY_TEST_NUMBER
        )
        print(f"Alert SMS sent successfully! SID: {message.sid}")
        return True, message.sid

    except TwilioRestException as e:
        print(f"Twilio Error: {e}")
        return False, str(e)
    except Exception as e:
        print(f"Error: {e}")
        return False, str(e)

def run_ai_monitoring_task():
    """
    Placeholder for the AI monitoring logic.
    In a real app, this would check a data source.
    Here, it just simulates finding an anomaly.
    """
    # Simulate a 10% chance of finding an "anomaly"
    if random.randint(1, 10) == 1:
        print("Anomaly detected!")
        
        # This is the message for the alert
        alert_msg_body = "AI Monitor Alert: Anomaly detected in data source. (Test ID: 771)"
        
        # Send the alert
        success, sid_or_error = send_alert_sms(alert_msg_body)
        return f"Task ran. Anomaly detected. SMS Sent: {success}"
    
    else:
        print("Task ran. No anomaly detected.")
        return "Task ran. No anomaly detected."


# --- Flask Routes ---

@app.route('/')
def index():
    """Server status check."""
    return jsonify({"status": "AI Alert System running", "project": "Cairo University Course Project"})

@app.route('/trigger-test-alert', methods=['GET'])
def trigger_test_alert():
    """
Handy test endpoint for a developer to manually trigger the alert logic.
    """
    print("Manual test alert triggered...")
    
    # This is the message for the manual alert
    test_msg_body = "DEV-TEST: Manual alert triggered via /trigger-test-alert endpoint."
    
    success, sid_or_error = send_alert_sms(test_msg_body)
    
    if success:
        return jsonify({"message": "Test alert sent.", "sid": sid_or_error})
    else:
        return jsonify({"error": "Failed to send test alert.", "details": sid_or_error}), 500

@app.route('/run-monitor-task', methods=['GET'])
def run_monitor_task():
    """Simulates the monitoring task being run."""
    result = run_ai_monitoring_task()
    return jsonify({"result": result})

# --- Main ---
if __name__ == '__main__':
    app.run(debug=True, port=5000)
