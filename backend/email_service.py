"""
Email Service Module
====================
Handles sending confirmation emails for bookings.

Uses SMTP to send emails. For production, configure with a real SMTP server.
For demo/testing, prints email content to console.
"""

import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

# Email Configuration
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
FROM_EMAIL = os.getenv("FROM_EMAIL", "noreply@esaal.me")
FROM_NAME = os.getenv("FROM_NAME", "ESAAL Consultations")


class EmailService:
    """
    Handles sending booking confirmation emails.
    
    If SMTP credentials are not configured, falls back to console logging.
    """
    
    def __init__(self):
        """Initialize email service."""
        self.smtp_configured = bool(SMTP_USER and SMTP_PASSWORD)
        
        if self.smtp_configured:
            print(f"✅ Email Service initialized (SMTP: {SMTP_HOST})")
        else:
            print("⚠️  Email Service initialized (Demo mode - emails will be logged to console)")
    
    def send_booking_confirmation(
        self,
        customer_email: str,
        customer_name: str,
        customer_phone: str,
        specialization: str,
        date_time: str,
        formatted_datetime: str,
        booking_id: str = ""
    ) -> dict:
        """
        Send a booking confirmation email.
        
        Args:
            customer_email: Customer's email address
            customer_name: Customer's name
            customer_phone: Customer's phone number
            specialization: Type of consultation
            date_time: Raw date/time string
            formatted_datetime: Human-readable date/time
            booking_id: Unique booking reference ID
            
        Returns:
            dict with success status and message
        """
        subject = f"ESAAL - Appointment Confirmed: {specialization} [{booking_id}]"
        
        # Create HTML email body
        html_body = self._create_email_html(
            customer_name=customer_name,
            customer_phone=customer_phone,
            specialization=specialization,
            formatted_datetime=formatted_datetime,
            booking_id=booking_id
        )
        
        # Create plain text fallback
        text_body = self._create_email_text(
            customer_name=customer_name,
            customer_phone=customer_phone,
            specialization=specialization,
            formatted_datetime=formatted_datetime,
            booking_id=booking_id
        )
        
        if self.smtp_configured:
            return self._send_via_smtp(
                to_email=customer_email,
                subject=subject,
                html_body=html_body,
                text_body=text_body
            )
        else:
            return self._log_email_to_console(
                to_email=customer_email,
                subject=subject,
                text_body=text_body
            )
    
    def _create_email_html(
        self,
        customer_name: str,
        customer_phone: str,
        specialization: str,
        formatted_datetime: str,
        booking_id: str = ""
    ) -> str:
        """Create HTML email body."""
        return f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: 'Segoe UI', Arial, sans-serif; background-color: #f4f4f4; margin: 0; padding: 20px; }}
        .container {{ max-width: 600px; margin: 0 auto; background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.1); }}
        .header {{ background: linear-gradient(135deg, #008080, #20B2AA); color: white; padding: 30px; text-align: center; }}
        .header h1 {{ margin: 0; font-size: 28px; }}
        .content {{ padding: 30px; }}
        .greeting {{ font-size: 18px; color: #333; margin-bottom: 20px; }}
        .booking-ref {{ background: #e8f5f5; border: 2px dashed #008080; border-radius: 8px; padding: 20px; margin: 20px 0; text-align: center; }}
        .booking-ref h2 {{ margin: 0 0 10px 0; color: #666; font-size: 14px; text-transform: uppercase; }}
        .booking-ref .code {{ font-size: 32px; font-weight: bold; color: #008080; letter-spacing: 3px; font-family: monospace; }}
        .details {{ background: #f8f9fa; border-radius: 8px; padding: 20px; margin: 20px 0; }}
        .details h3 {{ margin-top: 0; color: #008080; font-size: 16px; text-transform: uppercase; }}
        .detail-row {{ display: flex; padding: 10px 0; border-bottom: 1px solid #eee; }}
        .detail-row:last-child {{ border-bottom: none; }}
        .detail-label {{ font-weight: 600; color: #666; width: 140px; }}
        .detail-value {{ color: #333; }}
        .manage-section {{ background: #fff3cd; border-radius: 8px; padding: 20px; margin: 20px 0; }}
        .manage-section h3 {{ margin-top: 0; color: #856404; }}
        .manage-section p {{ margin: 0; color: #856404; }}
        .manage-section code {{ background: #ffeeba; padding: 2px 6px; border-radius: 4px; }}
        .footer {{ background: #f8f9fa; padding: 20px; text-align: center; font-size: 14px; color: #666; }}
        .footer a {{ color: #008080; text-decoration: none; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎉 Appointment Confirmed!</h1>
        </div>
        <div class="content">
            <p class="greeting">Dear {customer_name},</p>
            <p>Your appointment has been successfully booked. Here are your booking details:</p>
            
            <div class="booking-ref">
                <h2>Your Booking Reference</h2>
                <div class="code">{booking_id}</div>
                <p style="margin: 10px 0 0 0; color: #666; font-size: 12px;">Save this code to manage your appointment</p>
            </div>
            
            <div class="details">
                <h3>📅 Appointment Details</h3>
                <div class="detail-row">
                    <span class="detail-label">Service:</span>
                    <span class="detail-value">{specialization}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Date & Time:</span>
                    <span class="detail-value">{formatted_datetime}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Name:</span>
                    <span class="detail-value">{customer_name}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Phone:</span>
                    <span class="detail-value">{customer_phone}</span>
                </div>
            </div>
            
            <div class="manage-section">
                <h3>📝 Need to Cancel or Modify?</h3>
                <p>Just tell our chatbot: <code>Cancel {booking_id}</code> or <code>Check booking {booking_id}</code></p>
            </div>
            
            <p><strong>What's next?</strong></p>
            <ul>
                <li>You will receive a reminder 24 hours before your appointment</li>
                <li>Please arrive 5 minutes early</li>
                <li>Have any relevant documents ready</li>
            </ul>
            
            <p>If you need to reschedule or cancel, please contact us at least 24 hours in advance.</p>
        </div>
        <div class="footer">
            <p>Thank you for choosing ESAAL!</p>
            <p>📧 support@esaal.me | 📞 +1-800-ESAAL</p>
            <p><a href="#">Visit our website</a></p>
        </div>
    </div>
</body>
</html>
"""
    
    def _create_email_text(
        self,
        customer_name: str,
        customer_phone: str,
        specialization: str,
        formatted_datetime: str,
        booking_id: str = ""
    ) -> str:
        """Create plain text email body."""
        return f"""
ESAAL - Appointment Confirmed!
==============================

Dear {customer_name},

Your appointment has been successfully booked!

╔════════════════════════════════════════╗
║     YOUR BOOKING REFERENCE             ║
║                                        ║
║           {booking_id}                   ║
║                                        ║
║   Save this code to manage your        ║
║   appointment.                         ║
╚════════════════════════════════════════╝

APPOINTMENT DETAILS:
--------------------
Service:      {specialization}
Date & Time:  {formatted_datetime}
Name:         {customer_name}
Phone:        {customer_phone}

NEED TO CANCEL OR MODIFY?
-------------------------
Just tell our chatbot:
  - "Cancel {booking_id}"
  - "Check booking {booking_id}"

WHAT'S NEXT:
- You will receive a reminder 24 hours before your appointment
- Please arrive 5 minutes early
- Have any relevant documents ready

If you need to reschedule or cancel, please contact us at least 24 hours in advance.

Thank you for choosing ESAAL!

📧 support@esaal.me
📞 +1-800-ESAAL
"""
    
    def _send_via_smtp(
        self,
        to_email: str,
        subject: str,
        html_body: str,
        text_body: str
    ) -> dict:
        """Send email via SMTP."""
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"{FROM_NAME} <{FROM_EMAIL}>"
            msg["To"] = to_email
            
            # Attach both plain text and HTML versions
            msg.attach(MIMEText(text_body, "plain"))
            msg.attach(MIMEText(html_body, "html"))
            
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
                server.starttls()
                server.login(SMTP_USER, SMTP_PASSWORD)
                server.sendmail(FROM_EMAIL, to_email, msg.as_string())
            
            print(f"📧 Email sent successfully to: {to_email}")
            return {"success": True, "message": f"Email sent to {to_email}"}
            
        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return {"success": False, "error": str(e)}
    
    def _log_email_to_console(
        self,
        to_email: str,
        subject: str,
        text_body: str
    ) -> dict:
        """Log email to console (demo mode)."""
        print("\n" + "=" * 60)
        print("📧 EMAIL WOULD BE SENT (Demo Mode)")
        print("=" * 60)
        print(f"To: {to_email}")
        print(f"Subject: {subject}")
        print("-" * 60)
        print(text_body)
        print("=" * 60 + "\n")
        
        return {"success": True, "message": f"Email logged (demo mode) for {to_email}"}


# Singleton instance
_email_service = None

def get_email_service() -> EmailService:
    """Get the singleton EmailService instance."""
    global _email_service
    if _email_service is None:
        _email_service = EmailService()
    return _email_service


if __name__ == "__main__":
    print("Email Service - Test")
    print("=" * 60)
    
    service = get_email_service()
    
    # Test sending a confirmation
    result = service.send_booking_confirmation(
        customer_email="test@example.com",
        customer_name="John Doe",
        customer_phone="+1-555-123-4567",
        specialization="Mental Health Consultation",
        date_time="2025-01-05 10:00",
        formatted_datetime="Sunday, January 5 at 10:00 AM",
        booking_id="ESL-A3F7K2"
    )
    
    print(f"\nResult: {result}")
