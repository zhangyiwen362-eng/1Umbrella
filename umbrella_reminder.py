#!/usr/bin/env python3
"""
Daily Umbrella Reminder Script
Checks weather forecast and sends email notification if umbrella is needed.
"""

import os
import sys
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime


def get_weather_forecast(api_key, latitude, longitude):
    """
    Fetch weather forecast from OpenWeather One Call API 3.0

    Args:
        api_key: OpenWeather API key
        latitude: Location latitude
        longitude: Location longitude

    Returns:
        dict: Weather data from API
    """
    url = f"https://api.openweathermap.org/data/3.0/onecall"
    params = {
        'lat': latitude,
        'lon': longitude,
        'appid': api_key,
        'units': 'imperial'  # For Fahrenheit; use 'metric' for Celsius
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching weather data: {e}")
        sys.exit(1)


def should_bring_umbrella(weather_data, hours_to_check=12):
    """
    Determine if umbrella is needed based on forecast

    Args:
        weather_data: Weather data from API
        hours_to_check: Number of hours ahead to check (default: 12)

    Returns:
        tuple: (bool: need_umbrella, str: reason)
    """
    hourly_forecast = weather_data.get('hourly', [])[:hours_to_check]

    rain_hours = []
    max_pop = 0
    total_rain = 0

    for i, hour in enumerate(hourly_forecast):
        pop = hour.get('pop', 0)  # Probability of precipitation (0-1)
        rain = hour.get('rain', {}).get('1h', 0)  # Rain volume in mm

        max_pop = max(max_pop, pop)
        total_rain += rain

        if pop > 0.3 or rain > 0:  # 30% chance or any rain
            rain_hours.append((i, pop, rain))

    # Decision logic
    if max_pop > 0.5:  # More than 50% chance of rain
        return True, f"High chance of rain ({max_pop*100:.0f}% probability) in the next {hours_to_check} hours"
    elif total_rain > 2:  # More than 2mm total rain expected
        return True, f"Significant rainfall expected ({total_rain:.1f}mm) in the next {hours_to_check} hours"
    elif len(rain_hours) > 3:  # Rain expected in multiple hours
        return True, f"Rain expected in {len(rain_hours)} of the next {hours_to_check} hours"
    elif max_pop > 0.3:  # Moderate chance
        return True, f"Moderate chance of rain ({max_pop*100:.0f}% probability)"
    else:
        return False, f"Low chance of rain (max {max_pop*100:.0f}% probability)"


def create_email_body(need_umbrella, reason, weather_data, location_name):
    """
    Create HTML email body with weather information

    Args:
        need_umbrella: Boolean indicating if umbrella is needed
        reason: String explanation
        weather_data: Weather data from API
        location_name: Name of the location

    Returns:
        str: HTML email body
    """
    current = weather_data.get('current', {})
    temp = current.get('temp', 'N/A')
    feels_like = current.get('feels_like', 'N/A')
    description = current.get('weather', [{}])[0].get('description', 'N/A')

    emoji = "☂️" if need_umbrella else "☀️"
    recommendation = "YES, bring an umbrella!" if need_umbrella else "No umbrella needed today!"
    color = "#FF6B6B" if need_umbrella else "#51CF66"

    html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background-color: {color}; color: white; padding: 20px; border-radius: 10px; text-align: center;">
            <h1 style="margin: 0; font-size: 48px;">{emoji}</h1>
            <h2 style="margin: 10px 0;">{recommendation}</h2>
        </div>

        <div style="background-color: #f5f5f5; padding: 20px; margin-top: 20px; border-radius: 10px;">
            <h3 style="margin-top: 0;">Weather Summary for {location_name}</h3>
            <p><strong>Current Conditions:</strong> {description.capitalize()}</p>
            <p><strong>Temperature:</strong> {temp}°F (feels like {feels_like}°F)</p>
            <p><strong>Forecast Analysis:</strong> {reason}</p>
        </div>

        <div style="margin-top: 20px; padding: 15px; background-color: #E3F2FD; border-radius: 10px;">
            <h4 style="margin-top: 0;">Next 12 Hours Forecast:</h4>
            <ul style="list-style: none; padding: 0;">
    """

    # Add hourly forecast for next 12 hours
    for i, hour in enumerate(weather_data.get('hourly', [])[:12]):
        pop = hour.get('pop', 0) * 100
        temp = hour.get('temp', 'N/A')
        desc = hour.get('weather', [{}])[0].get('description', 'N/A')
        rain_icon = "🌧️" if pop > 30 else "☁️" if pop > 10 else "🌤️"

        html += f"""
                <li style="padding: 5px 0; border-bottom: 1px solid #ddd;">
                    {rain_icon} <strong>Hour {i+1}:</strong> {temp}°F, {desc} ({pop:.0f}% rain)
                </li>
        """

    html += """
            </ul>
        </div>

        <p style="margin-top: 20px; color: #666; font-size: 12px; text-align: center;">
            This is your automated daily umbrella reminder.<br>
            Generated on {datetime}
        </p>
    </body>
    </html>
    """.format(datetime=datetime.now().strftime("%Y-%m-%d at %I:%M %p"))

    return html


def send_email(recipient, subject, html_body, smtp_server, smtp_port, sender_email, sender_password):
    """
    Send email via SMTP

    Args:
        recipient: Recipient email address
        subject: Email subject
        html_body: HTML email body
        smtp_server: SMTP server address
        smtp_port: SMTP port (usually 587 for TLS)
        sender_email: Sender email address
        sender_password: Sender email password/app password
    """
    msg = MIMEMultipart('alternative')
    msg['Subject'] = subject
    msg['From'] = sender_email
    msg['To'] = recipient

    html_part = MIMEText(html_body, 'html')
    msg.attach(html_part)

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
            print(f"Email sent successfully to {recipient}")
    except Exception as e:
        print(f"Error sending email: {e}")
        sys.exit(1)


def main():
    """Main function to orchestrate weather check and email sending"""

    # Get configuration from environment variables
    api_key = os.getenv('OPENWEATHER_API_KEY')
    latitude = os.getenv('LATITUDE')
    longitude = os.getenv('LONGITUDE')
    location_name = os.getenv('LOCATION_NAME', 'Your Location')

    recipient_email = os.getenv('RECIPIENT_EMAIL')
    sender_email = os.getenv('SENDER_EMAIL')
    sender_password = os.getenv('SENDER_PASSWORD')
    smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(os.getenv('SMTP_PORT', '587'))

    # Validate required environment variables
    required_vars = {
        'OPENWEATHER_API_KEY': api_key,
        'LATITUDE': latitude,
        'LONGITUDE': longitude,
        'RECIPIENT_EMAIL': recipient_email,
        'SENDER_EMAIL': sender_email,
        'SENDER_PASSWORD': sender_password
    }

    missing_vars = [var for var, value in required_vars.items() if not value]
    if missing_vars:
        print(f"Error: Missing required environment variables: {', '.join(missing_vars)}")
        sys.exit(1)

    print(f"Fetching weather forecast for coordinates ({latitude}, {longitude})...")
    weather_data = get_weather_forecast(api_key, latitude, longitude)

    print("Analyzing weather conditions...")
    need_umbrella, reason = should_bring_umbrella(weather_data)

    print(f"Decision: {'BRING UMBRELLA' if need_umbrella else 'NO UMBRELLA NEEDED'}")
    print(f"Reason: {reason}")

    print("Preparing email...")
    subject = f"☂️ Umbrella Reminder: {'YES' if need_umbrella else 'NO'} - {datetime.now().strftime('%B %d, %Y')}"
    email_body = create_email_body(need_umbrella, reason, weather_data, location_name)

    print("Sending email...")
    send_email(recipient_email, subject, email_body, smtp_server, smtp_port, sender_email, sender_password)

    print("Done!")


if __name__ == "__main__":
    main()
