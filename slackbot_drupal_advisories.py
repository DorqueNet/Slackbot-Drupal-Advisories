#!/usr/bin/env python3

"""
 ◢◣◥◤ ✨ ℂ𝕐𝔹𝔼ℝ𝕊ℙ𝔸ℂ𝔼 𝕒𝕥 ℂ𝕀𝕍𝕀ℂ𝔸ℂ𝕋𝕀𝕆ℕ𝕊✨ ◥◤◢◣
▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒
╔══════════════════════════════════════════╗
║ ░░░░░░ PRETTIER RSS FEED SLACKBOT ░░░░░░ ║
║ 🔺▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼ 🔺 ║
║ >> Posting Drupal security advisories... ║
╚══════════════════════════════════════════╝
▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒

Requires Python 3 and feedparser (pip install feedparser).
Requires storing a secret variable, the incoming webform hook URL as SLACK_WEBHOOK_URL
"""

# Grab some modules
import feedparser
import json
import os
from datetime import datetime, timedelta, timezone
from urllib.request import Request, urlopen

# Loop through the feeds.
# This is where we could add more if ever needed.
FEEDS = {
    "core": "https://www.drupal.org/security/rss.xml",
    "contrib": "https://www.drupal.org/security/contrib/rss.xml",
}

# Create the function for posting to slack.
def post_to_slack(message):
    # Send a message to Slack using webhooks defined in the CICD.
    webhooks = [
        value
        for key, value in os.environ.items()
        if key.startswith("SLACK_WEBHOOK_") and value
    ]

    payload = json.dumps({"text": message}).encode("utf-8")

    for webhook_url in webhooks:

        request = Request(
            webhook_url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with urlopen(request, timeout=15) as response:
            if response.status != 200:
                raise RuntimeError(f"Slack Returned HTTP {response.status}")

def generate_report(now=None):
    """Fetch recent advisories and return a Slack-formatted report."""
    now = now if now is not None else datetime.now().astimezone()
    cutoff = now.astimezone(timezone.utc) - timedelta(days=7)
    report_date = now.strftime("%m/%d/%y %H:%M")

    messages = [
        ":mega::drupal-2: DRUPAL SECURITY ADVISORIES :closed_lock_with_key::drupalbot:",
        f"From the last 7 days. _Report generated: {report_date}_",
        "",
    ]

    for name, rss_url in FEEDS.items():
        feed = feedparser.parse(rss_url)
        feed_messages = []

        # Fail rather than reporting a broken feed as having no advisories.
        status = feed.get("status")
        if status is None or status >= 400:
            raise RuntimeError(
                f"Failed to fetch Drupal {name} RSS feed: HTTP {status}"
            )
        if feed.get("bozo"):
            raise RuntimeError(f"Invalid RSS feed: {feed.bozo_exception}")

        for entry in feed.entries:
            # Skip entries without usable publication dates.
            published_parsed = getattr(entry, "published_parsed", None)
            if not published_parsed:
                continue

            published = datetime(*published_parsed[:6], tzinfo=timezone.utc)
            if published < cutoff:
                continue

            # Expected title: project - severity - exploit type - advisory ID.
            project, separator, details = entry.title.partition(" - ")
            parts = details.split(" - ", 2)
            if separator and len(parts) == 3:
                severity, exploit_type, sa_name = parts
                feed_messages.append(
                    f":small_blue_diamond: *{project}* - <{entry.link}|{sa_name}> - {severity}"
                )
            else:
                # Preserve the full title when it does not match the expected format.
                feed_messages.append(
                    f":small_blue_diamond: <{entry.link}|{entry.title}>"
                )

        count = len(feed_messages)
        messages.append(f"*{count} {name.upper()} Updates*")
        if feed_messages:
            messages.extend(feed_messages)
        else:
            messages.append("_No new advisories._")
        messages.append("")

    return "\n".join(messages)


def main():
    post_to_slack(generate_report())


if __name__ == "__main__":
    main()
