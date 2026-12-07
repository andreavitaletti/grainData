"""Polite HTTP fetching shared by the recipe scrapers.

Every request made through PoliteFetcher:

* identifies the client honestly: the User-Agent names this tool and carries a
  contact (an email or a URL) read from the SCRAPER_CONTACT environment
  variable, so that site owners can reach whoever runs the scraper;
* is checked against the site's robots.txt: disallowed URLs are never fetched;
* waits between requests for the larger of the delay asked by the caller and
  the Crawl-delay / Request-rate declared in robots.txt;
* stops the run when the site answers 429 (Too Many Requests) or 503
  (Service Unavailable), instead of retrying or getting around the refusal.

Set the contact before running a scraper, for example:

    export SCRAPER_CONTACT="https://your.university.page/"   # or an email address

See the research-use notice in the README before downloading anything.
"""
import os
import sys
import time
import urllib.error
import urllib.request
import re
from urllib.parse import urlsplit

AGENT = "RiceOntologyResearchBot"
VERSION = "1.0"
CONTACT_ENV = "SCRAPER_CONTACT"


class Disallowed(Exception):
    """robots.txt does not allow this URL for our user agent."""


class SiteRefused(Exception):
    """The site asked us to stop or slow down (HTTP 429 or 503)."""


class Response:
    def __init__(self, status_code, text, url):
        self.status_code = status_code
        self.text = text
        self.url = url


def user_agent():
    contact = os.environ.get(CONTACT_ENV, "").strip()
    if not contact:
        sys.exit(
            f"Set the {CONTACT_ENV} environment variable to an email address or URL where site "
            f"owners can contact you, e.g.\n    export {CONTACT_ENV}=\"https://your.university.page/\"\n"
            "It is sent in the User-Agent of every request. Read the research-use notice in the "
            "README first."
        )
    return f"{AGENT}/{VERSION} (research use only; contact: {contact})"


class RobotsRules:
    """robots.txt rules for one user agent, following RFC 9309.

    urllib.robotparser is not used: it applies the first matching rule, so a
    leading "Allow: /" (as on giallozafferano.it) would hide every Disallow.
    Here the longest matching rule wins, an Allow wins a tie, "*" and "$" are
    supported, the group naming our agent is used if there is one (otherwise
    the "*" group), and Crawl-delay may be a decimal number.
    """

    def __init__(self, text="", allow_all=False, disallow_all=False):
        self.allow_all, self.disallow_all = allow_all, disallow_all
        self.rules, self.crawl_delay = [], None   # rules: (allow: bool, pattern: str)
        if text:
            self._parse(text)

    def _parse(self, text):
        groups = []                     # list of (agents, rules, crawl_delay)
        agents, rules, delay, in_rules = [], [], None, False
        for raw in text.splitlines():
            line = raw.split("#", 1)[0].strip()
            if ":" not in line:
                continue
            key, value = (x.strip() for x in line.split(":", 1))
            key = key.lower()
            if key == "user-agent":
                if in_rules:
                    groups.append((agents, rules, delay))
                    agents, rules, delay, in_rules = [], [], None, False
                agents.append(value.lower())
            elif key in ("allow", "disallow"):
                in_rules = True
                if value:               # an empty Disallow allows everything: no rule
                    rules.append((key == "allow", value))
            elif key == "crawl-delay":
                in_rules = True
                try:
                    delay = float(value)
                except ValueError:
                    pass
        if agents:
            groups.append((agents, rules, delay))
        me = AGENT.lower()
        chosen = [g for g in groups if me in g[0]] or [g for g in groups if "*" in g[0]]
        for _, rules, delay in chosen:
            self.rules.extend(rules)
            if delay is not None:
                self.crawl_delay = max(self.crawl_delay or 0, delay)

    @staticmethod
    def _matches(pattern, path):
        rx = re.escape(pattern).replace(r"\*", ".*")
        if rx.endswith(r"\$"):
            rx = rx[:-2] + "$"
        return re.match(rx, path) is not None

    def can_fetch(self, url):
        if self.allow_all:
            return True
        if self.disallow_all:
            return False
        parts = urlsplit(url)
        path = (parts.path or "/") + ("?" + parts.query if parts.query else "")
        if path == "/robots.txt":
            return True
        best = None                     # (length, allow)
        for allow, pattern in self.rules:
            if self._matches(pattern, path):
                cand = (len(pattern), allow)
                if best is None or cand[0] > best[0] or (cand[0] == best[0] and allow):
                    best = cand
        return True if best is None else best[1]


class PoliteFetcher:
    def __init__(self, base_url, delay=5.0, timeout=30):
        parts = urlsplit(base_url)
        self.origin = f"{parts.scheme}://{parts.netloc}"
        self.ua = user_agent()
        self.timeout = timeout
        self.robots = self._load_robots()
        self.delay = max(float(delay), float(self.robots.crawl_delay or 0))
        self._last = 0.0
        print(f"[polite_fetch] {self.origin}: robots.txt checked, {self.delay:g} s between requests",
              file=sys.stderr)

    def _raw_get(self, url):
        req = urllib.request.Request(url, headers={"User-Agent": self.ua})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return Response(r.status, r.read().decode("utf-8", errors="replace"), r.geturl())
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace") if e.fp else ""
            return Response(e.code, body, url)

    def _load_robots(self):
        resp = self._raw_get(self.origin + "/robots.txt")
        if resp.status_code in (401, 403):
            return RobotsRules(disallow_all=True)   # access to robots.txt refused: treat the site as closed
        if resp.status_code >= 400:
            return RobotsRules(allow_all=True)      # no robots.txt: no restrictions declared
        return RobotsRules(resp.text)

    def allowed(self, url):
        return self.robots.can_fetch(url)

    def get(self, url):
        """Fetch url politely. Raises Disallowed or SiteRefused; returns a Response otherwise."""
        if not self.allowed(url):
            raise Disallowed(f"robots.txt disallows {url}")
        wait = self._last + self.delay - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        resp = self._raw_get(url)
        self._last = time.monotonic()
        if resp.status_code in (429, 503):
            raise SiteRefused(f"{url} answered HTTP {resp.status_code}: the site asks to stop or "
                              "slow down. Stopping; try again later with a longer delay.")
        return resp

    def get_text(self, url):
        resp = self.get(url)
        if resp.status_code != 200:
            raise RuntimeError(f"{url} answered HTTP {resp.status_code}")
        return resp.text
