# 🗑️ Bin Day Reminder

A lightweight Python service that monitors council bin collection dates via API and sends push notifications to your mobile device via Pushover.

## 🚀 Features
- **Daily Checks**: Automatically checks for upcoming collections every day at 6:00 PM.
- **Pushover Integration**: Sends instant mobile alerts.
- **On-Demand Trigger**: Includes a `/what-is-next` endpoint to find the very next collection date instantly.
- **Dockerized**: Easy deployment using Docker for permanent background operation.

## 🛠️ Configuration

The application uses environment variables for sensitive keys. Do not hardcode these into the script.

| Variable | Description |
|----------|-------------|
| `PUSHOVER_USER_KEY` | Your Pushover user key |
| `PUSHOVER_API_TOKEN` | Your Pushover application API token |
| `UPRN` | Your Unique Property Reference Number (UPRN) |

## 📦 Installation & Deployment

### 1. Clone the repository
```bash
git clone https://github.com/mfeates-ops/bin-reminder.git
cd bin-reminder
```

### 2. Run with Docker
Replace the placeholders with your actual keys:

```bash
docker build -t bin-reminder .

docker run -d \
  --name bin-reminder-app \
  -p 5001:5001 \
  --restart always \
  -e PUSHOVER_USER_KEY="your_user_key" \
  -e PUSHOVER_API_TOKEN="your_app_token" \
  -e UPRN="your_uprn" \
  bin-reminder
```

## 🕹️ API Endpoints

Once the container is running, you can trigger actions via your browser:

- **Check Next Bin Now**: `http://localhost:5001/what-is-next`
- **Test Notification**: `http://localhost:5001/test-notify`
- **Force Daily Check**: `http://localhost:5001/check-now`

## 📅 Schedule
The bot is programmed to run every day at **18:00 (6 PM)**. If a bin is detected for the following day, a notification is sent automatically.
