import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending emails."""
    
    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.from_email = os.getenv("SMTP_FROM_EMAIL", "noreply@medideid.com")
        self.from_name = os.getenv("SMTP_FROM_NAME", "MediDeID Platform")
        self.frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5174")
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: Optional[str] = None
    ) -> bool:
        """
        Send an email.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            html_content: HTML email body
            text_content: Plain text email body (optional)
            
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email
            
            # Add text and HTML parts
            if text_content:
                part1 = MIMEText(text_content, 'plain')
                msg.attach(part1)
            
            part2 = MIMEText(html_content, 'html')
            msg.attach(part2)
            
            # Send email
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                if self.smtp_user and self.smtp_password:
                    server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False
    
    def send_invitation_email(
        self,
        to_email: str,
        hospital_name: str,
        token: str,
        inviter_name: Optional[str] = None
    ) -> bool:
        """
        Send a tenant invitation email.
        
        Args:
            to_email: Recipient email address
            hospital_name: Name of the hospital/tenant
            token: Invitation token
            inviter_name: Name of the person sending the invitation
            
        Returns:
            True if email sent successfully, False otherwise
        """
        registration_url = f"{self.frontend_url}/register?token={token}"
        
        subject = f"Invitation to join {hospital_name} on MediDeID"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{
                    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                    line-height: 1.6;
                    color: #334155;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
                    color: white;
                    padding: 30px;
                    border-radius: 8px 8px 0 0;
                    text-align: center;
                }}
                .logo {{
                    font-size: 32px;
                    margin-bottom: 10px;
                }}
                .content {{
                    background: #ffffff;
                    padding: 30px;
                    border: 1px solid #e2e8f0;
                    border-top: none;
                }}
                .button {{
                    display: inline-block;
                    background: #fb923c;
                    color: white;
                    padding: 14px 28px;
                    text-decoration: none;
                    border-radius: 6px;
                    font-weight: 600;
                    margin: 20px 0;
                }}
                .button:hover {{
                    background: #f97316;
                }}
                .footer {{
                    background: #f8fafc;
                    padding: 20px;
                    border: 1px solid #e2e8f0;
                    border-top: none;
                    border-radius: 0 0 8px 8px;
                    text-align: center;
                    font-size: 14px;
                    color: #64748b;
                }}
                .info-box {{
                    background: #fef3c7;
                    border-left: 4px solid #f59e0b;
                    padding: 15px;
                    margin: 20px 0;
                    border-radius: 4px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <div class="logo">🏥 MediDeID</div>
                <h1 style="margin: 0; font-size: 24px;">You're Invited!</h1>
            </div>
            
            <div class="content">
                <p>Hello,</p>
                
                <p>
                    {inviter_name + " has" if inviter_name else "You have been"} invited you to join 
                    <strong>{hospital_name}</strong> on the MediDeID platform - a secure medical 
                    document de-identification system.
                </p>
                
                <p>
                    Click the button below to complete your registration and set up your account:
                </p>
                
                <div style="text-align: center;">
                    <a href="{registration_url}" class="button">Complete Registration</a>
                </div>
                
                <div class="info-box">
                    <strong>⏰ Important:</strong> This invitation will expire in 72 hours.
                </div>
                
                <p style="font-size: 14px; color: #64748b;">
                    If the button doesn't work, copy and paste this link into your browser:<br>
                    <a href="{registration_url}" style="color: #fb923c;">{registration_url}</a>
                </p>
            </div>
            
            <div class="footer">
                <p>
                    This is an automated message from MediDeID Platform.<br>
                    If you didn't expect this invitation, you can safely ignore this email.
                </p>
                <p style="margin-top: 15px;">
                    © 2026 MediDeID. All rights reserved.
                </p>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
        You're Invited to MediDeID!
        
        Hello,
        
        {"" if not inviter_name else inviter_name + " has "}invited you to join {hospital_name} on the MediDeID platform.
        
        Complete your registration by visiting this link:
        {registration_url}
        
        This invitation will expire in 72 hours.
        
        If you didn't expect this invitation, you can safely ignore this email.
        
        © 2026 MediDeID. All rights reserved.
        """
        
        return self.send_email(to_email, subject, html_content, text_content)


# Singleton instance
email_service = EmailService()
