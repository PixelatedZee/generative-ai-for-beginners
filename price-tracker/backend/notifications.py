"""
Email notification system for price alerts.
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List
from datetime import datetime


class EmailNotifier:
    """Email notification manager."""

    def __init__(self, smtp_server: str, smtp_port: int, sender_email: str,
                 sender_password: str, recipient_email: str):
        """
        Initialize email notifier.

        Args:
            smtp_server: SMTP server address (e.g., smtp.gmail.com)
            smtp_port: SMTP port (e.g., 587 for TLS)
            sender_email: Sender email address
            sender_password: Sender email password or app password
            recipient_email: Recipient email address
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.recipient_email = recipient_email

    def send_price_drop_alert(self, product: Dict, old_price: float, new_price: float):
        """
        Send email alert for price drop.

        Args:
            product: Product dictionary
            old_price: Previous price
            new_price: New (lower) price
        """
        subject = f"Price Drop Alert: {product['name']}"

        price_drop = old_price - new_price
        drop_percentage = (price_drop / old_price) * 100

        body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 2px solid #4CAF50; border-radius: 10px;">
                    <h2 style="color: #4CAF50; border-bottom: 2px solid #4CAF50; padding-bottom: 10px;">
                        🎉 Price Drop Alert!
                    </h2>

                    <div style="background-color: #f9f9f9; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <h3 style="margin-top: 0; color: #2196F3;">{product['name']}</h3>
                        <p><strong>Store:</strong> {product['store'].title()}</p>
                    </div>

                    <div style="background-color: #fff3cd; padding: 15px; border-radius: 5px; border-left: 4px solid #ffc107;">
                        <h3 style="margin-top: 0; color: #856404;">Price Change</h3>
                        <p style="font-size: 18px;">
                            <span style="text-decoration: line-through; color: #999;">
                                ${old_price:.2f}
                            </span>
                            <span style="color: #4CAF50; font-weight: bold; font-size: 24px; margin-left: 10px;">
                                ${new_price:.2f}
                            </span>
                        </p>
                        <p style="color: #4CAF50; font-weight: bold; font-size: 20px;">
                            You save: ${price_drop:.2f} ({drop_percentage:.1f}% off)
                        </p>
                    </div>

                    <div style="margin: 20px 0; padding: 15px; background-color: #e3f2fd; border-radius: 5px;">
                        <h3 style="margin-top: 0; color: #1976D2;">Price Statistics</h3>
                        <p><strong>Current Price:</strong> ${product['current_price']:.2f}</p>
                        <p><strong>Lowest Price:</strong> ${product['lowest_price']:.2f}</p>
                        <p><strong>Highest Price:</strong> ${product['highest_price']:.2f}</p>
                    </div>

                    <div style="text-align: center; margin: 30px 0;">
                        <a href="{product['url']}"
                           style="display: inline-block; padding: 15px 30px; background-color: #4CAF50;
                                  color: white; text-decoration: none; border-radius: 5px; font-weight: bold;
                                  font-size: 16px;">
                            View Product
                        </a>
                    </div>

                    <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #666;">
                        <p>This is an automated alert from your Price Tracker application.</p>
                        <p>Alert sent: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    </div>
                </div>
            </body>
        </html>
        """

        self._send_email(subject, body, html=True)

    def send_daily_summary(self, products: List[Dict], total_tracked: int):
        """
        Send daily summary email.

        Args:
            products: List of products with recent changes
            total_tracked: Total number of tracked products
        """
        subject = f"Daily Price Tracker Summary - {datetime.now().strftime('%Y-%m-%d')}"

        price_drops = [p for p in products if p.get('price_dropped', False)]

        body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #2196F3; border-bottom: 2px solid #2196F3; padding-bottom: 10px;">
                        📊 Daily Price Tracker Summary
                    </h2>

                    <div style="background-color: #f9f9f9; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <h3>Overview</h3>
                        <p><strong>Total Products Tracked:</strong> {total_tracked}</p>
                        <p><strong>Price Drops Today:</strong> {len(price_drops)}</p>
                        <p><strong>Date:</strong> {datetime.now().strftime('%Y-%m-%d')}</p>
                    </div>
        """

        if price_drops:
            body += """
                    <div style="margin: 20px 0;">
                        <h3 style="color: #4CAF50;">🎉 Price Drops Detected</h3>
            """

            for product in price_drops:
                body += f"""
                        <div style="background-color: #f1f8e9; padding: 10px; margin: 10px 0; border-radius: 5px; border-left: 4px solid #4CAF50;">
                            <p style="margin: 5px 0;"><strong>{product['name']}</strong></p>
                            <p style="margin: 5px 0; color: #4CAF50; font-weight: bold;">
                                New Price: ${product['current_price']:.2f}
                            </p>
                            <p style="margin: 5px 0; font-size: 12px;">
                                <a href="{product['url']}" style="color: #2196F3;">View Product</a>
                            </p>
                        </div>
                """

            body += "</div>"
        else:
            body += """
                    <div style="background-color: #fff3cd; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <p>No price drops detected today. We'll keep watching for you!</p>
                    </div>
            """

        body += """
                    <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #666;">
                        <p>This is your daily summary from the Price Tracker application.</p>
                    </div>
                </div>
            </body>
        </html>
        """

        self._send_email(subject, body, html=True)

    def send_test_email(self):
        """Send a test email to verify configuration."""
        subject = "Price Tracker - Test Email"
        body = """
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2 style="color: #4CAF50;">✅ Email Configuration Successful!</h2>
                <p>Your Price Tracker email notifications are working correctly.</p>
                <p>You will receive alerts whenever prices drop on your tracked items.</p>
                <p style="margin-top: 20px; color: #666; font-size: 12px;">
                    Test sent: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                </p>
            </body>
        </html>
        """.format(datetime=datetime)

        self._send_email(subject, body, html=True)

    def _send_email(self, subject: str, body: str, html: bool = False):
        """
        Send an email.

        Args:
            subject: Email subject
            body: Email body
            html: Whether the body is HTML
        """
        try:
            message = MIMEMultipart('alternative')
            message['From'] = self.sender_email
            message['To'] = self.recipient_email
            message['Subject'] = subject

            if html:
                part = MIMEText(body, 'html')
            else:
                part = MIMEText(body, 'plain')

            message.attach(part)

            # Connect to SMTP server
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()  # Enable TLS encryption
                server.login(self.sender_email, self.sender_password)
                server.send_message(message)

            print(f"Email sent successfully: {subject}")

        except smtplib.SMTPAuthenticationError:
            print("ERROR: Email authentication failed. Check your email and password/app password.")
            raise
        except smtplib.SMTPException as e:
            print(f"ERROR: SMTP error occurred: {e}")
            raise
        except Exception as e:
            print(f"ERROR: Failed to send email: {e}")
            raise
