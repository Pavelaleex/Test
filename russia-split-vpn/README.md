# russia-split-vpn

Stop toggling your VPN on and off. This turns your existing **Amnezia + Riga VPS**
setup into an **always-on split tunnel**: Russian sites, apps and games go
*around* the tunnel (direct = low ping), while everything else — including any
blocked or throttled foreign site — goes *through* Riga automatically.

You never flip a switch again.

## How it works

The whole trick lives in one WireGuard field: **`AllowedIPs`**. WireGuard only
tunnels traffic destined for the CIDRs listed there. The usual value is
`0.0.0.0/0, ::/0` — *everything* — which is why Russian traffic gets dragged to
Riga and back and your ping suffers.

This toolkit computes a different `AllowedIPs`:

```
the entire internet  −  all Russian IP ranges  −  your LAN/private ranges
```

So a packet to a Russian game server never leaves Russia (direct, low ping),
but a packet to YouTube goes through Riga (free). Same VPN, same Amnezia, same
obfuscation — only the routing list changes.

### Why the VPS generates it

Your Riga VPS has free internet, so it can fetch Russia's current IP
allocations and do the math. Your phone/laptop in Russia just imports the
result. The censored side never needs to reach a blocked list.

```
  ┌─────────────┐   fetches RU ranges,     ┌──────────────┐   imports
  │  Riga VPS   │   inverts them  ───────▶ │ allowed-ips  │ ────────▶  Amnezia
  │ generate.py │                          │    .txt      │            client(s)
  └─────────────┘                          └──────────────┘
```

## Setup

### 1. Put the tool on your VPS

```bash
git clone <this-repo> russia-split-vpn
cd russia-split-vpn
sudo ./scripts/install.sh
```

That installs to `/opt/russia-split-vpn`, enables a **weekly** systemd timer to
keep the list fresh, and writes the output to `/var/www/vpn/`.

Or run it by hand, no install:

```bash
python3 generate.py --out allowed-ips.txt
```

Only requires **Python 3.7+** — pure standard library, no `pip install`.

### 2. Build your client config

Take the Amnezia config you already have and swap its `AllowedIPs` line for the
generated one. Two ways:

**A. Paste the line.** Open `allowed-ips.txt`, copy the whole thing, and replace
your `AllowedIPs = 0.0.0.0/0, ::/0` with it.

**B. Let the tool fill a template.** Copy your keys/endpoint/obfuscation params
into `templates/client.conf.template` (placeholders are marked `REPLACE`), then:

```bash
python3 generate.py --template templates/client.conf.template --conf-out my-split.conf
```

Import `my-split.conf` into Amnezia (or the WireGuard app) as a new profile.
The AmneziaWG obfuscation fields (`Jc`, `Jmin`, `Jmax`, `S1`, `S2`, `H1..H4`)
are preserved untouched — DPI resistance is unaffected. If you use plain
WireGuard, just delete those lines from the template.

### 3. Turn it on and leave it on

That's the whole point. No more toggling.

## Keeping the list current

Russian IP allocations drift slowly, so a **weekly** refresh is plenty — the
installed `ru-split-update.timer` handles it. Serve `/var/www/vpn/allowed-ips.txt`
over HTTPS with nginx so your devices (or a router) can pull the latest list,
or just `scp` it when you think of it. Stale-by-a-few-weeks only means a handful
of freshly-allocated Russian IPs briefly route through Riga — harmless, just
slightly higher ping on those until the next refresh.

## Options

```
python3 generate.py \
    --out allowed-ips.txt          # the comma-joined AllowedIPs line
    --list-out allowed-ips.list    # one CIDR per line (for routers/scripts)
    --template FILE --conf-out FILE # fill {{ALLOWED_IPS}} in a client template
    --no-ipv6                      # leave IPv6 fully direct (smaller list)
```

## Known caveat: the list is large (~20k IPv4 + ~13k IPv6 CIDRs)

Russia's address space is fragmented, so the inverted list is big. Consequences:

- **Desktop (Linux/Windows/macOS) and routers:** no problem. These are just
  kernel routes.
- **Mobile (iOS/Android):** the Amnezia / WireGuard app loads it fine in almost
  all cases, but on older phones a 35k-route list can be slow to activate. If a
  device struggles, run with **`--no-ipv6`** — that roughly halves the list, at
  the cost of leaving IPv6 traffic direct (fine unless your ISP is IPv6-heavy).

This size is inherent to "exclude an entire country" — every community tool that
does country-level split tunneling produces a comparable list.

## Limitations (honest ones)

- **Russian sites on foreign CDNs** (a `.ru` site hosted on Cloudflare) resolve
  to non-Russian IPs, so they route through Riga — slightly higher ping. Can't
  be helped with IP-based routing; it's a small minority of sites.
- **IP-based, not domain-based.** If Roskomnadzor blocks a foreign service by
  *DPI on the domain* rather than by IP, tunneling its (foreign) IP still fixes
  it — because the foreign IP is in `AllowedIPs`. This setup handles that well.
  What it can't do is un-break a *Russian* service that's being throttled; those
  are meant to stay direct anyway.
- **This is your own VPS for your own access.** Keep your Amnezia obfuscation
  (AmneziaWG / the protocol Amnezia set up) as-is — that's what keeps the tunnel
  itself from being detected. This toolkit only changes *what* you route, not
  *how* the tunnel hides.

## Files

```
generate.py                     core: fetch RU ranges, invert, emit AllowedIPs
templates/client.conf.template  AmneziaWG client template with {{ALLOWED_IPS}}
scripts/install.sh              install to /opt + enable the weekly timer
systemd/ru-split-update.*       weekly refresh service + timer
```
