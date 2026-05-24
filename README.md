# Bluesky Mutuals to List

A Python script that automatically synchronizes your Bluesky mutuals (users you follow who follow you back) into a public curated list on your profile.

The script runs continuously in the background, checking for new mutuals and removing users who are no longer mutuals every 5 minutes.

## Prerequisites

- Python 3.8+
- A Bluesky account and an [App Password](https://bsky.app/settings/app-passwords).

## Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/mutuals-to-list.git
   cd mutuals-to-list
   ```

2. **Set up a virtual environment**
   ```bash
   python -m venv .venv
   
   # On Windows
   .\.venv\Scripts\activate
   # On macOS/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure your credentials**
   Copy the example environment file and fill it with your credentials:
   ```bash
   cp .env.example .env
   ```
   Open `.env` in a text editor and add your Bluesky handle and App Password:
   ```env
   BSKY_HANDLE=your-handle.bsky.social
   BSKY_PASSWORD=your-app-password
   ```

## Usage

Run the script:

```bash
python main.py
```

The script will:
1. Log in to your Bluesky account.
2. Calculate your mutuals by fetching your followers and the accounts you follow.
3. Check if a list named `<your-handle>'s mutuals` exists. If not, it creates one.
4. Add any missing mutuals to the list and remove anyone who is no longer a mutual.
5. Sleep for 5 minutes and repeat indefinitely.

## License

This project is licensed under the MIT License.
