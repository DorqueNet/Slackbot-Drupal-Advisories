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

## Tests

Run the offline unit tests with:

```sh
python -m pip install feedparser
python -m unittest discover -s tests -v
```

The tests mock RSS fetching and Slack delivery, so no webhook or network access is needed when running the suite. GitHub Actions runs the tests on pushes and pull requests.

To preview the report without posting to Slack, run `python print_drupal_advisories.py` (requires access to the Drupal RSS feeds).

## Development & AI Transparency

This project was originally designed and hand-coded by its author. A large language model (LLM) was used as a technical sounding board and learning resource during initial development, supporting conceptual exploration, problem-solving, and implementation discussions.

As the project evolves, the role of AI may expand to include code contributions, testing, documentation, and maintenance. Human oversight, technical decision-making, and accountability remain central to the development process.
