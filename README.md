# Drupal Security Bot

A lightweight Python Slackbot that fetches Drupal security advisories and posts a formatted weekly summary to Slack.

Designed to run from a scheduler every 7 days, the script uses Python's `feedparser` module to read the Drupal.org RSS feeds for Drupal core and contributed projects. It filters advisories by publication date and formats them into a report grouped by core and contrib, with advisory links and severity levels.

.·:* We want the Drupal advisories in Slack to be ✨prettier✨. *:·.

## Example Slack report

![Drupal Security Bot weekly Slack report showing core and contributed project security advisories, with links and severity levels.](docs/images/slack-advisory-report.webp)

## Requirements

- Python 3
- `feedparser`: `pip install feedparser`
- A Slack incoming webhook configured as an environment variable beginning with `SLACK_WEBHOOK_` (for example, `SLACK_WEBHOOK_URL`).

## AI-assisted development

A large language model (LLM) was consulted as a coaching tool during the development of this project, supporting learning and problem-solving. The project's design decisions and ongoing maintenance remain the responsibility of its human maintainer.
