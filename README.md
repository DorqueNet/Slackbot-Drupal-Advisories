 ◢◣◥◤ ✨ ℂ𝕐𝔹𝔼ℝ𝕊ℙ𝔸ℂ𝔼 𝕒𝕥 ℂ𝕀𝕍𝕀ℂ𝔸ℂ𝕋𝕀𝕆ℕ𝕊✨ ◥◤◢◣
▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒
╔══════════════════════════════════════════╗
║ ░░░░░░ PRETTIER RSS FEED SLACKBOT ░░░░░░ ║
║ 🔺▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼ 🔺 ║
║ >> Posting Drupal security advisories... ║
╚══════════════════════════════════════════╝
▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒

# What is this python script?
Drupal Security Bot was created for CivicActions Slack workspace.

The script is designed to be run from a script scheduler every 7 days.

It fetches security advisories from Drupal.org's RSS feed for Core and Contrib modules. It then parses out only the needed information from the RSS feed with the help of Python's feeparser module. 

This uses python's feedparser module to parse given RSS feed URLS by grabbing the pubdate and link HTML tags from the RSS feed content. It then uses the datetime module to strip out older advisories. Other formatting magic was also applied.

.·:* We want the Drupal advisories in slack to be ✨prettier✨. *:·.

# Requirements
Requires Python3 and feedparser: `pip install feedparser`.

# AI Note
An LLM was consulted as a python coaching tool.
Code was written by a human.