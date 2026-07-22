#!/usr/bin/env python3
"""
Generate a WireGuard / AmneziaWG ``AllowedIPs`` list that routes *everything
except Russia* (and private / reserved networks) through the tunnel.

Run this on the VPS in the free world (e.g. your Riga box). It fetches the
current Russian IP allocations, subtracts them — plus all private / reserved
ranges — from the whole address space, and writes the minimal set of CIDRs that
remain. Import the result into your Amnezia / WireGuard client's ``AllowedIPs``
and Russian sites, apps and games stay *off* the tunnel (direct = low ping)
while everything else goes through Riga automatically. No more toggling.

Pure standard library: needs only Python 3.7+. No pip install.
"""

import argparse
import ipaddress
import sys
import urllib.request

# --- Where to get Russia's IP allocations ---------------------------------
# The VPS is outside Russia, so these fetch freely. Sources are tried in order
# until one returns usable data.
SOURCES_V4 = [
    "https://raw.githubusercontent.com/ipverse/rir-ip/master/country/ru/ipv4-aggregated.txt",
    "https://cdn.jsdelivr.net/gh/ipverse/rir-ip@master/country/ru/ipv4-aggregated.txt",
    "https://www.ipdeny.com/ipblocks/data/aggregated/ru-aggregated.zone",
]
SOURCES_V6 = [
    "https://raw.githubusercontent.com/ipverse/rir-ip/master/country/ru/ipv6-aggregated.txt",
    "https://cdn.jsdelivr.net/gh/ipverse/rir-ip@master/country/ru/ipv6-aggregated.txt",
    "https://www.ipdeny.com/ipv6/ipaddresses/aggregated/ru-aggregated.zone",
]

# --- Networks that must ALWAYS stay off the tunnel ------------------------
# LAN, loopback, CGNAT, link-local, multicast, documentation, etc. Without
# these your local network and router would try to route through Riga.
RESERVED_V4 = [
    "0.0.0.0/8", "10.0.0.0/8", "100.64.0.0/10", "127.0.0.0/8",
    "169.254.0.0/16", "172.16.0.0/12", "192.0.0.0/24", "192.0.2.0/24",
    "192.88.99.0/24", "192.168.0.0/16", "198.18.0.0/15", "198.51.100.0/24",
    "203.0.113.0/24", "224.0.0.0/4", "240.0.0.0/4", "255.255.255.255/32",
]
RESERVED_V6 = [
    "::/128", "::1/128", "100::/64", "2001:db8::/32",
    "fc00::/7", "fe80::/10", "ff00::/8",
]


def log(msg: str) -> None:
    print(msg, file=sys.stderr)


def fetch(url: str, timeout: int = 30) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "russia-split-vpn/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def load_country_cidrs(sources, family: int):
    """Return a list of ip_network objects for the given family, or [] if all
    sources fail (so the family is simply skipped rather than crashing)."""
    for url in sources:
        try:
            log(f"  fetching {url}")
            text = fetch(url)
        except Exception as exc:  # noqa: BLE001 - any network error -> try next
            log(f"    failed: {exc}")
            continue
        nets = []
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                net = ipaddress.ip_network(line, strict=False)
            except ValueError:
                continue
            if net.version == family:
                nets.append(net)
        if nets:
            log(f"    got {len(nets)} IPv{family} ranges")
            return nets
    log(f"    WARNING: no IPv{family} source succeeded; skipping this family")
    return []


def merge(nets, family: int):
    """Return the minimal CIDR set covering exactly the given networks (merges
    adjacent/overlapping ranges). Used for the router bypass list."""
    if family == 4:
        addr_cls = ipaddress.IPv4Address
    else:
        addr_cls = ipaddress.IPv6Address
    intervals = sorted(
        (int(n.network_address), int(n.broadcast_address)) for n in nets
    )
    merged = []
    for start, end in intervals:
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    result = []
    for start, end in merged:
        result += ipaddress.summarize_address_range(addr_cls(start), addr_cls(end))
    return result


def invert(exclude_nets, family: int):
    """Return the minimal set of CIDRs covering the whole address space *minus*
    the excluded networks. Works by merging the excludes into integer intervals
    and summarizing the gaps between them."""
    if family == 4:
        addr_cls, last = ipaddress.IPv4Address, 2 ** 32 - 1
    else:
        addr_cls, last = ipaddress.IPv6Address, 2 ** 128 - 1

    intervals = sorted(
        (int(n.network_address), int(n.broadcast_address)) for n in exclude_nets
    )
    merged = []
    for start, end in intervals:
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))

    result = []
    cursor = 0
    for start, end in merged:
        if start > cursor:
            result += ipaddress.summarize_address_range(
                addr_cls(cursor), addr_cls(start - 1)
            )
        cursor = max(cursor, end + 1)
    if cursor <= last:
        result += ipaddress.summarize_address_range(addr_cls(cursor), addr_cls(last))
    return result


def build(include_v6: bool):
    """Return (allowed, ru_direct):
    allowed    -> CIDRs to put in AllowedIPs (everything except RU + reserved)
    ru_direct  -> the merged RU ranges themselves (for router bypass-by-dest)"""
    allowed = []
    ru_direct = []

    log("Russia IPv4 ranges:")
    ru_v4 = load_country_cidrs(SOURCES_V4, 4)
    if not ru_v4:
        log("FATAL: could not load Russian IPv4 ranges from any source.")
        sys.exit(1)
    exclude_v4 = ru_v4 + [ipaddress.ip_network(x) for x in RESERVED_V4]
    v4 = invert(exclude_v4, 4)
    allowed += v4
    ru_direct += merge(ru_v4, 4)
    log(f"  -> {len(v4)} IPv4 CIDRs tunnelled")

    if include_v6:
        log("Russia IPv6 ranges:")
        ru_v6 = load_country_cidrs(SOURCES_V6, 6)
        if ru_v6:
            exclude_v6 = ru_v6 + [ipaddress.ip_network(x) for x in RESERVED_V6]
            v6 = invert(exclude_v6, 6)
            allowed += v6
            ru_direct += merge(ru_v6, 6)
            log(f"  -> {len(v6)} IPv6 CIDRs tunnelled")
        else:
            log("  no IPv6 data; leaving IPv6 out of AllowedIPs (v6 stays direct)")

    return allowed, ru_direct


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Generate AllowedIPs that route everything except Russia "
        "through the tunnel."
    )
    ap.add_argument(
        "-o", "--out", default="allowed-ips.txt",
        help="write the comma-joined AllowedIPs line here (default: allowed-ips.txt)",
    )
    ap.add_argument(
        "--list-out", default=None,
        help="also write the AllowedIPs CIDRs one-per-line to this file",
    )
    ap.add_argument(
        "--ru-out", default=None,
        help="write the merged Russian ranges one-per-line here "
        "(the bypass list for routers that route by destination)",
    )
    ap.add_argument(
        "--template", default=None,
        help="a client .conf template containing {{ALLOWED_IPS}} to fill in",
    )
    ap.add_argument(
        "--conf-out", default=None,
        help="where to write the filled-in client config (requires --template)",
    )
    ap.add_argument(
        "--no-ipv6", action="store_true",
        help="omit IPv6 from AllowedIPs (leave all IPv6 traffic direct)",
    )
    args = ap.parse_args()

    allowed, ru_direct = build(include_v6=not args.no_ipv6)
    line = ", ".join(str(n) for n in allowed)

    with open(args.out, "w") as f:
        f.write(line + "\n")
    log(f"Wrote AllowedIPs line ({len(allowed)} CIDRs) -> {args.out}")

    if args.list_out:
        with open(args.list_out, "w") as f:
            f.write("\n".join(str(n) for n in allowed) + "\n")
        log(f"Wrote CIDR list -> {args.list_out}")

    if args.ru_out:
        with open(args.ru_out, "w") as f:
            f.write("\n".join(str(n) for n in ru_direct) + "\n")
        log(f"Wrote Russia bypass list ({len(ru_direct)} CIDRs) -> {args.ru_out}")

    if args.template:
        with open(args.template) as f:
            tpl = f.read()
        if "{{ALLOWED_IPS}}" not in tpl:
            log("ERROR: template has no {{ALLOWED_IPS}} placeholder")
            sys.exit(1)
        conf = tpl.replace("{{ALLOWED_IPS}}", line)
        conf_out = args.conf_out or "client.conf"
        with open(conf_out, "w") as f:
            f.write(conf)
        log(f"Wrote filled client config -> {conf_out}")


if __name__ == "__main__":
    main()
