# src/send_report.py
from agent.collectors import Collector
from agent.processor import Processor
from agent.reporter import Reporter

import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--project")
parser.add_argument("--slack_channel")
parser.add_argument("--gdoc_id")
parser.add_argument("--recipients")
parser.add_argument("--cc")
args = parser.parse_args()

recipients = args.recipients.split(",")
cc = args.cc.split(",")

collector = Collector()
updates = collector.collect(args.slack_channel, args.gdoc_id)

processor = Processor()
summary = processor.summarize_updates(updates)

reporter = Reporter()
reporter.send_email(args.project, summary, recipients, cc)

