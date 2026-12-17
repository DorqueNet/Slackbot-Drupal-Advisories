"""Offline unit tests for advisory reports and Slack delivery."""

import io
import json
import os
import runpy
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import slackbot_drupal_advisories as bot


NOW = datetime(2026, 12, 16, 19, 3, tzinfo=timezone.utc)
ROOT = Path(__file__).resolve().parents[1]
LINK = "https://www.drupal.org/sa-core-2026-020"


class Feed(dict):
    """Minimal feedparser-style response with attribute access."""

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError as error:
            raise AttributeError(name) from error


def entry(title="Drupal core - Critical - Access bypass - SA-CORE-2026-020",
          published=NOW, link=LINK):
    return SimpleNamespace(
        title=title, link=link,
        published_parsed=published.utctimetuple() if published else None,
    )


def feed(*entries, **kwargs):
    return {**dict(status=200, bozo=False, entries=list(entries)), **kwargs}


class ReportTests(unittest.TestCase):
    def report(self, core=(), contrib=()):
        with patch.object(bot.feedparser, "parse", side_effect=[
            Feed(feed(*core)), Feed(feed(*contrib)),
        ]) as parse, patch.object(bot, "urlopen") as send:
            report = bot.generate_report(NOW)
            self.assertEqual(
                [call.args[0] for call in parse.call_args_list],
                list(bot.FEEDS.values()),
            )
            send.assert_not_called()
        return report

    def test_groups_formats_and_counts_advisories(self):
        report = self.report(
            core=[entry()],
            contrib=[entry(
                "REST Log - Moderately critical - Access bypass - SA-CONTRIB-2026-0420",
                link="https://www.drupal.org/sa-contrib-2026-0420",
            )],
        )
        self.assertIn("Report generated: 12/16/26 19:03", report)
        self.assertIn("*1 CORE Updates*", report)
        self.assertIn("*1 CONTRIB Updates*", report)
        self.assertIn(f"*Drupal core* - <{LINK}|SA-CORE-2026-020> - Critical", report)
        self.assertIn("*REST Log* - <https://www.drupal.org/sa-contrib-2026-0420"
                      "|SA-CONTRIB-2026-0420> - Moderately critical", report)

    def test_seven_day_boundary_and_old_entries(self):
        report = self.report(core=[
            entry("At boundary", NOW - timedelta(days=7)),
            entry("Too old", NOW - timedelta(days=7, seconds=1)),
        ])
        self.assertIn("*1 CORE Updates*", report)
        self.assertIn("At boundary", report)
        self.assertNotIn("Too old", report)

    def test_empty_feeds(self):
        report = self.report()
        self.assertIn("*0 CORE Updates*", report)
        self.assertIn("*0 CONTRIB Updates*", report)
        self.assertEqual(report.count("_No new advisories._"), 2)

    def test_missing_or_null_publication_date(self):
        report = self.report(core=[
            SimpleNamespace(title="Missing date", link=LINK),
            entry("Null date", None),
        ])
        self.assertIn("*0 CORE Updates*", report)
        self.assertNotIn("Missing date", report)
        self.assertNotIn("Null date", report)

    def test_unexpected_title_falls_back_to_full_title(self):
        report = self.report(core=[entry("Unexpected - title"), entry("Plain title")])
        self.assertIn(f"<{LINK}|Unexpected - title>", report)
        self.assertIn(f"<{LINK}|Plain title>", report)

    def test_failed_feed_does_not_send_report(self):
        for status in (None, 503):
            with self.subTest(status=status), patch.object(
                bot.feedparser, "parse", return_value=Feed(feed(status=status)),
            ), patch.object(bot, "post_to_slack") as send:
                with self.assertRaisesRegex(RuntimeError, "Failed to fetch Drupal core"):
                    bot.main()
                send.assert_not_called()

    def test_malformed_feed_fails(self):
        with patch.object(bot.feedparser, "parse", return_value=Feed(
            feed(bozo=True, bozo_exception=ValueError("invalid XML"))
        )):
            with self.assertRaisesRegex(RuntimeError, "Invalid RSS feed"):
                bot.generate_report(NOW)


class DeliveryTests(unittest.TestCase):
    def test_posts_json_to_each_nonempty_webhook(self):
        urls = ["https://example.invalid/one", "https://example.invalid/two"]
        with patch.dict(os.environ, {
            "SLACK_WEBHOOK_ONE": urls[0],
            "SLACK_WEBHOOK_TWO": urls[1],
            "SLACK_WEBHOOK_EMPTY": "",
            "OTHER_URL": "https://example.invalid/ignored",
        }, clear=True), patch.object(bot, "urlopen") as send:
            send.return_value.__enter__.return_value.status = 200
            bot.post_to_slack("Example report")
            self.assertEqual(send.call_count, 2)
            requests = [call.args[0] for call in send.call_args_list]
            self.assertCountEqual([r.full_url for r in requests], urls)
            for request in requests:
                self.assertEqual(request.get_method(), "POST")
                self.assertEqual(request.get_header("Content-type"), "application/json")
                self.assertEqual(json.loads(request.data), {"text": "Example report"})
            self.assertTrue(all(c.kwargs["timeout"] == 15 for c in send.call_args_list))

    def test_no_webhooks_means_no_delivery(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(bot, "urlopen") as send:
            bot.post_to_slack("Example report")
            send.assert_not_called()

    def test_unsuccessful_slack_response_raises(self):
        with patch.dict(os.environ, {
            "SLACK_WEBHOOK_URL": "https://example.invalid/slack",
        }, clear=True), patch.object(bot, "urlopen") as send:
            send.return_value.__enter__.return_value.status = 201
            with self.assertRaisesRegex(RuntimeError, "Slack Returned HTTP 201"):
                bot.post_to_slack("Example report")

    def test_main_generates_and_delivers(self):
        with patch.object(bot, "generate_report", return_value="report") as generate, \
                patch.object(bot, "post_to_slack") as send:
            bot.main()
            generate.assert_called_once_with()
            send.assert_called_once_with("report")

    def test_import_has_no_network_side_effects(self):
        with patch("feedparser.parse") as parse, patch("urllib.request.urlopen") as send:
            runpy.run_path(str(ROOT / "slackbot_drupal_advisories.py"))
            parse.assert_not_called()
            send.assert_not_called()

    def test_print_entrypoint_does_not_post_to_slack(self):
        output = io.StringIO()
        with patch.object(bot, "generate_report", return_value="report"), \
                patch.object(bot, "post_to_slack") as send, redirect_stdout(output):
            runpy.run_path(str(ROOT / "print_drupal_advisories.py"), run_name="__main__")
            self.assertEqual(output.getvalue(), "report\n")
            send.assert_not_called()


if __name__ == "__main__":
    unittest.main()
