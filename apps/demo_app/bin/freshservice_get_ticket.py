#!/usr/bin/env python3
# coding=utf-8

import sys
import json
import requests
import time

from splunklib.searchcommands import (
    dispatch,
    GeneratingCommand,
    Configuration,
    Option,
    validators
)

@Configuration()
class FreshserviceGetTicketCommand(GeneratingCommand):
    """
    Fetch a Freshservice ticket by ticket ID.

    Example:
        | freshservice_get_ticket ticket_id=483920
    """

    ticket_id = Option(
        require=True,
        validate=validators.Integer(100000, 999999)
    )

    def generate(self):
        base_url = "http://172.20.176.1:5000/api/v2/tickets"
        url = f"{base_url}/{self.ticket_id}"

        self.logger.info(f"Fetching ticket from {url}")

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            data = response.json()
            ticket = data.get("ticket", {})

            yield {
                "_time": time.time(),
                "ticket_id": ticket.get("id"),
                "subject": ticket.get("subject"),
                "status": ticket.get("status"),
                "priority": ticket.get("priority"),
                "responder": ticket.get("responder"),
                "description": ticket.get("description")
            }

        except requests.exceptions.RequestException as e:
            self.logger.error(f"HTTP error: {e}")
            yield {
                "_time": time.time(),
                "error": str(e),
                "ticket_id": self.ticket_id
            }

        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            yield {
                "_time": time.time(),
                "error": str(e)
            }


dispatch(
    FreshserviceGetTicketCommand,
    sys.argv,
    sys.stdin,
    sys.stdout,
    __name__
)

print(__name__)  # For verification purposes
