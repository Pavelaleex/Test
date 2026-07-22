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

### 1. One-command VPS setup (recommended)

This installs everything on the VPS and stands up an **HTTPS endpoint** your
devices/router pull the fresh list from. It is **additive** — it does not touch,
restart, or reconfigure your AmneziaWG server, and it auto-picks a free port so
it can't collide with Amnezia on 80/443.

First get a free DuckDNS subdomain + token at https://www.duckdns.org (log in,
type a subdomain, copy the token). Then, as root on the VPS:

```bash
git clone <this-repo> russia-split-vpn && cd russia-split-vpn
DUCKDNS_SUBDOMAIN=myvpn DUCKDNS_TOKEN=xxxx-xxxx-xxxx EMAIL=you@mail.com \
    sudo -E ./scripts/bootstrap.sh
```

It installs nginx, gets a real auto-renewing Let's Encrypt cert (via a DNS
challenge, so **no port 80 needed**), enables the weekly refresh, and prints
your endpoint URLs:

```
https://myvpn.duckdns.org:8443/allowed-ips.txt   <- paste into a client AllowedIPs
https://myvpn.duckdns.org:8443/ru-direct.list    <- Russian ranges (router bypass)
```

**No DuckDNS?** `CERT_MODE=selfsigned sudo -E ./scripts/bootstrap.sh` serves over
HTTPS with a self-signed cert (it prints the fingerprint to trust on clients).
**Own a domain?** `DOMAIN=vpn.example.com EMAIL=... CERT_MODE=http sudo -E ./scripts/bootstrap.sh`.

> Why DuckDNS: you have no domain, and a real trusted cert means every device
> (and the router) pulls the list with zero certificate warnings and it renews
> itself. The DNS challenge is what lets it coexist with Amnezia without fighting
> over ports.

### 1b. Or just generate the list by hand (no endpoint)

```bash
python3 generate.py --out allowed-ips.txt         # pure stdlib, Python 3.7+
```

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

## Auto-updating (so you never re-import)

The VPS regenerates the lists **weekly** (the `ru-split-update.timer` the
bootstrap installed) and serves them at your HTTPS endpoint. How each client
stays current:

- **Phone / laptop (Amnezia app):** the app can't be scripted, so re-import the
  `.conf` occasionally (a stale list only costs a little ping on newly-allocated
  RU IPs). Most people set-and-forget for months.
- **A Linux client / mini-PC / anything with `wg-quick`:** run
  [`scripts/client-update.sh`](scripts/client-update.sh) from cron — it pulls the
  fresh `AllowedIPs` from your endpoint and applies it to the *running* tunnel
  with `wg syncconf` (no drop):
  ```bash
  ENDPOINT=https://myvpn.duckdns.org:8443 IFACE=wg0 ./scripts/client-update.sh
  ```
- **Whole home (Keenetic router):** see [`router/keenetic.md`](router/keenetic.md).
  The router pulls `ru-direct.list` from the endpoint on a schedule and every
  device on your Wi-Fi gets the split automatically — with AmneziaWG obfuscation
  preserved.

A few-weeks-stale list is harmless: at worst a handful of freshly-allocated
Russian IPs briefly route through Riga (slightly higher ping) until the next pull.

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
generate.py                     core: fetch RU ranges, invert, emit routing lists
templates/client.conf.template  AmneziaWG client template with {{ALLOWED_IPS}}
scripts/bootstrap.sh            one-command VPS setup: nginx + HTTPS endpoint + timer
scripts/client-update.sh        Linux/wg-quick client: pull + apply live (wg syncconf)
scripts/keenetic-bypass.sh      DIY Keenetic ipset bypass (Entware) — see router doc
scripts/install.sh              minimal install (generator + timer, no endpoint)
router/keenetic.md              whole-home recipe: AmneziaWG + keen-pbr bypass
systemd/ru-split-update.*       weekly refresh service + timer
```

## Endpoint outputs (served over HTTPS by the bootstrap)

```
allowed-ips.txt    the AllowedIPs line: whole internet minus Russia minus LAN
allowed-ips.list   same CIDRs, one per line
ru-direct.list     the Russian ranges themselves (router "bypass by destination")
```
