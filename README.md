# Daily Umbrella Reminder

Automated daily email reminder that tells you whether you need to bring an umbrella based on weather forecast. Runs automatically every day at 7 AM using GitHub Actions.

## Features

- Checks weather forecast using OpenWeather One Call API 3.0
- Analyzes precipitation probability and rainfall amounts
- Sends formatted HTML email with weather summary
- Includes 12-hour forecast breakdown
- Fully automated via GitHub Actions
- Configurable location and schedule

## Prerequisites

1. **GitHub Account** - To host the repository and use GitHub Actions
2. **OpenWeather API Key** - Free tier includes 1,000 calls/day
3. **Email Account** - Gmail, Outlook, or any SMTP-compatible email service

## Setup Instructions

### 1. Get Your OpenWeather API Key

1. Go to [OpenWeather](https://openweathermap.org/)
2. Sign up for a free account
3. Navigate to **API keys** section in your account
4. Copy your API key (or generate a new one)
5. Note: The One Call API 3.0 requires the "One Call by Call" subscription, which includes 1,000 free calls per day

### 2. Set Up Email Authentication

#### For Gmail:
1. Go to your [Google Account settings](https://myaccount.google.com/)
2. Navigate to **Security**
3. Enable **2-Step Verification** (required)
4. Go to **App passwords** (appears after 2-Step is enabled)
5. Select app: **Mail**, device: **Other (Custom name)**
6. Name it "Umbrella Reminder" and click **Generate**
7. Copy the 16-character password (this is your `SENDER_PASSWORD`)

**SMTP Settings for Gmail:**
- SMTP Server: `smtp.gmail.com`
- SMTP Port: `587`

#### For Outlook/Hotmail:
1. Go to [Outlook Account Settings](https://account.microsoft.com/security)
2. Navigate to **Advanced security options**
3. Create an **App password**
4. Use this as your `SENDER_PASSWORD`

**SMTP Settings for Outlook:**
- SMTP Server: `smtp-mail.outlook.com`
- SMTP Port: `587`

### 3. Find Your Location Coordinates

You need the latitude and longitude of your location:

**Option 1: Use Google Maps**
1. Go to [Google Maps](https://maps.google.com)
2. Right-click your location
3. Click the coordinates (e.g., "40.7128, -74.0060")
4. The format is: `latitude, longitude`

**Option 2: Use a coordinate finder**
- Visit [LatLong.net](https://www.latlong.net/)
- Enter your address

**Example Coordinates:**
- New York City: `40.7128, -74.0060`
- Los Angeles: `34.0522, -118.2437`
- Chicago: `41.8781, -87.6298`

### 4. Configure GitHub Secrets

1. Push this repository to GitHub
2. Go to your repository on GitHub
3. Click **Settings** > **Secrets and variables** > **Actions**
4. Click **New repository secret** for each of the following:

| Secret Name | Description | Example |
|-------------|-------------|---------|
| `OPENWEATHER_API_KEY` | Your OpenWeather API key | `abc123def456...` |
| `LATITUDE` | Your location latitude | `40.7128` |
| `LONGITUDE` | Your location longitude | `-74.0060` |
| `LOCATION_NAME` | Name of your location (for email) | `New York City` |
| `RECIPIENT_EMAIL` | Email where you want to receive reminders | `you@example.com` |
| `SENDER_EMAIL` | Email address sending the reminders | `you@gmail.com` |
| `SENDER_PASSWORD` | App password from step 2 | `abcd efgh ijkl mnop` |
| `SMTP_SERVER` | SMTP server address | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP port (usually 587) | `587` |

### 5. Adjust Schedule (Optional)

The workflow is set to run at **7:00 AM**. To change this:

1. Open [.github/workflows/daily-umbrella-reminder.yml](.github/workflows/daily-umbrella-reminder.yml)
2. Find the `cron` line:
   ```yaml
   - cron: '0 11 * * *'
   ```
3. Adjust based on your timezone:
   - Format: `minute hour day month day-of-week`
   - Times are in **UTC**
   - Use [Crontab Guru](https://crontab.guru/) to help

**Timezone Conversion Examples:**
- 7 AM EST (UTC-5): `0 12 * * *`
- 7 AM EDT (UTC-4): `0 11 * * *`
- 7 AM PST (UTC-8): `0 15 * * *`
- 7 AM PDT (UTC-7): `0 14 * * *`
- 7 AM CST (UTC-6): `0 13 * * *`

## Testing

### Test Locally

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set environment variables:
   ```bash
   export OPENWEATHER_API_KEY="your_key"
   export LATITUDE="40.7128"
   export LONGITUDE="-74.0060"
   export LOCATION_NAME="New York"
   export RECIPIENT_EMAIL="you@example.com"
   export SENDER_EMAIL="you@gmail.com"
   export SENDER_PASSWORD="your_app_password"
   export SMTP_SERVER="smtp.gmail.com"
   export SMTP_PORT="587"
   ```
4. Run the script:
   ```bash
   python umbrella_reminder.py
   ```

### Test on GitHub Actions

1. Go to your repository on GitHub
2. Click **Actions** tab
3. Select **Daily Umbrella Reminder** workflow
4. Click **Run workflow** dropdown
5. Click **Run workflow** button
6. Check your email inbox

## How It Works

### Decision Logic

The script analyzes the next 12 hours of weather forecast and recommends bringing an umbrella if:

1. **High probability**: More than 50% chance of rain in any hour
2. **Significant rainfall**: More than 2mm total rain expected
3. **Multiple rain periods**: Rain expected in more than 3 hours
4. **Moderate chance**: More than 30% chance of rain

### Email Format

The email includes:
- Clear YES/NO recommendation with emoji
- Current temperature and conditions
- Reason for the recommendation
- 12-hour hourly forecast breakdown
- Precipitation probability for each hour

## Troubleshooting

### Email not sending?
- Verify SMTP settings are correct for your email provider
- Ensure you're using an App Password, not your regular password
- Check that 2-Step Verification is enabled (required for Gmail)
- Check GitHub Actions logs for specific error messages

### Wrong weather location?
- Double-check your latitude and longitude
- Ensure there are no spaces in the coordinates
- Verify coordinates format: latitude and longitude as separate values

### Workflow not running?
- GitHub Actions may have a delay of up to 15 minutes
- Check that the cron schedule is correct
- Ensure GitHub Actions is enabled in repository settings
- Verify all required secrets are configured

### API errors?
- Confirm your OpenWeather API key is active
- Check that you have the One Call API 3.0 subscription enabled
- Verify you haven't exceeded the 1,000 daily free calls

## Customization

### Adjust umbrella threshold
Edit [umbrella_reminder.py](umbrella_reminder.py), function `should_bring_umbrella()`:
```python
if pop > 0.5:  # Change 0.5 to be more/less sensitive
```

### Change forecast window
```python
should_bring_umbrella(weather_data, hours_to_check=12)  # Adjust from 12
```

### Use Celsius instead of Fahrenheit
In [umbrella_reminder.py](umbrella_reminder.py), change:
```python
'units': 'imperial'  # Change to 'metric'
```

## Cost

- **GitHub Actions**: 2,000 free minutes/month (this uses ~1 minute/day = 30 minutes/month)
- **OpenWeather API**: 1,000 free calls/day (this uses 1 call/day)
- **Email**: Free (using your own SMTP)

Total: **FREE** for personal use

## Privacy & Security

- All sensitive data (API keys, passwords) are stored as encrypted GitHub Secrets
- Secrets are never exposed in logs or code
- Email password should be an app-specific password, not your main password
- The script only accesses weather data for your specified location

## License

MIT License - Feel free to modify and use as you wish!

## Contributing

Have ideas for improvements? Feel free to:
- Open an issue
- Submit a pull request
- Fork and customize for your needs

## Support

If you encounter issues:
1. Check the Troubleshooting section above
2. Review GitHub Actions logs for error messages
3. Verify all secrets are configured correctly
4. Test locally first to isolate the issue
