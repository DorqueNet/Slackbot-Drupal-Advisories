#!/usr/bin/env python3

"""Print the Drupal security advisory report without sending it to Slack."""

from slackbot_drupal_advisories import generate_report


if __name__ == "__main__":
    print(generate_report())
