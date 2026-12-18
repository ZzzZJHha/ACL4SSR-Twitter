"""Build a Clash subconverter template from public ACL4SSR and V2Fly data."""
import hashlib
import json
import re
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = "ACL4SSR_Online_Full_Google.ini"
ACL = "https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/"
SOURCES = {
    "template": ACL + "config/" + CONFIG,
    "acl": ACL + "Ruleset/Twitter.list",
    "v2fly": "https://raw.githubusercontent.com/v2fly/domain-list-community/master/data/twitter",
}
RULE = "ruleset=🐦 推特,https://raw.githubusercontent.com/ZzzZJHha/ACL4SSR-Twitter/main/Twitter.list"
GROUP = "custom_proxy_group=🐦 推特"
TELEGRAM = "custom_proxy_group=📲 电报消息"
# Additional X domain and Twitter-specific Akamai alias documented by Netify.
EXTRAS = {"twitter.co", "twimg.com.akahost.net"}
REQUIRED = {"x.com", "twitter.com", "t.co", "twimg.com", "twimg.co", "twimg.org",
            "twvid.com", "tweetdeck.com", "pscp.tv", "periscope.tv", "ads-twitter.com"}
UNRELATED = {"grok.com", "x.ai", "github.com", "reddit.com", "instagram.com", "facebook.com",
             "youtube.com", "google.com", "t.me", "telegram.org", "tiktok.com", "discord.com",
             "fastly.net", "akamai.net", "akamaiedge.net", "akahost.net", "cloudflare.net",
             "cloudfront.net", "example.com", "notx.com", "nottwitter.com", "twitter.com.example.org"}
HOST = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}")


def fetch(url):
    return subprocess.check_output([
        "curl", "--fail", "--silent", "--show-error", "--retry", "3", "--retry-all-errors",
        "--connect-timeout", "10", "--max-time", "30", "--proto", "=https", url
    ]).decode("utf-8")


def domains(acl, v2fly):
    result = set(EXTRAS)
    for source, text in (("acl", acl), ("v2fly", v2fly)):
        entries = set()
        for line in text.splitlines():
            value = line.partition("#")[0].strip()
            if not value:
                continue
            if source == "acl":
                # A substring match for "twitter" would also capture unrelated sites.
                if value == "DOMAIN-KEYWORD,twitter":
                    continue
                if not value.startswith("DOMAIN-SUFFIX,"):
                    raise ValueError(f"Unrecognized ACL4SSR rule: {value!r}")
                host = value.split(",", 1)[1]
            else:
                host = value.split()[0].removeprefix("domain:")
            host = host.lower()
            if len(host) > 253 or not HOST.fullmatch(host):
                raise ValueError(f"Invalid domain in {source}: {host!r}")
            if host not in {"grok.com", "x.ai"}:
                entries.add(host)
        if not {"twitter.com", "twimg.com", "x.com", "t.co"} <= entries:
            raise ValueError(f"Incomplete Twitter data from {source}")
        result.update(entries)
    if not REQUIRED <= result or not 26 <= len(result) <= 200:
        raise ValueError("Incomplete or unexpectedly large Twitter ruleset")
    for host in UNRELATED:
        if any(host == d or host.endswith("." + d) for d in result):
            raise ValueError(f"Unrelated domain would be redirected: {host}")
    if any(d.endswith((".x.ai", ".grok.com")) for d in result):
        raise ValueError("Standalone AI subdomain would be redirected")
    return sorted(result)


def render(template):
    lines = template.splitlines(keepends=True)
    if (not template.removeprefix("\ufeff").startswith("[custom]") or "🐦 推特" in template
            or "enable_rule_generator=true" not in template or "overwrite_original_rules=true" not in template
            or "[]FINAL" not in template or "ProxyGFWlist.list" not in template):
        raise ValueError("Unexpected upstream template")
    newline = "\r\n" if "\r\n" in template else "\n"
    ad, = [line for line in lines if line.startswith("ruleset=") and line.strip().endswith("/BanAD.list")]
    telegram, = [line for line in lines if line.startswith(TELEGRAM + "`select`")]
    group = GROUP + telegram[len(TELEGRAM):]
    if "[]🚀 节点选择" not in group or "[]DIRECT" not in group:
        raise ValueError("Unexpected proxy choices")
    if "/BanProgramAD.list" in template and template.index(ad) > template.index("/BanProgramAD.list"):
        raise ValueError("Unexpected ad rule order")
    lines.insert(lines.index(ad), RULE + newline)
    lines.insert(lines.index(telegram) + 1, group)
    config = "".join(lines)
    if config.replace(RULE + newline, "", 1).replace(group, "", 1) != template:
        raise ValueError("Upstream content changed outside the two additions")
    if config.index(RULE) > config.index("ProxyGFWlist.list"):
        raise ValueError("Twitter must precede the general proxy rules")
    return config


def main():
    sources = {name: fetch(url) for name, url in SOURCES.items()}
    config = render(sources["template"])
    hosts = domains(sources["acl"], sources["v2fly"])
    rules = "".join(f"DOMAIN-SUFFIX,{host}\n" for host in hosts)
    # Keep a monthly provenance record even when the upstream files are stable.
    audit = {
        "verified_month": datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m"),
        "domain_count": len(hosts),
        "sha256": {url: hashlib.sha256(sources[key].encode()).hexdigest() for key, url in SOURCES.items()},
    }
    for name, text in {CONFIG: config, "Twitter.list": rules,
                       "sources.json": json.dumps(audit, indent=2) + "\n"}.items():
        (ROOT / name).write_bytes(text.encode())
    print(f"Verified {len(hosts)} Twitter / X suffixes and exactly two added configuration lines.")


if __name__ == "__main__":
    main()
