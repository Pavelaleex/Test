# Keenetic — whole-home split tunnel (everything except Russia)

Goal: every device on your home Wi-Fi automatically gets the split — Russian
sites/games go direct (low ping), everything else goes through your Riga VPS —
with **AmneziaWG obfuscation preserved** so Russian DPI can't throttle the
tunnel. No per-device setup, no toggling.

There are two independent layers. Do Layer 1 first and confirm the VPN works
for *all* traffic; then add Layer 2 to carve Russia back out.

Requirements:
- A Keenetic on **KeeneticOS 4.x** (AmneziaWG lives under the WireGuard
  component's advanced settings). Check *General settings → Updates → component
  options → WireGuard VPN*.
- For Layer 2: **Entware** (opkg) storage — a USB stick on the Keenetic, or a
  model with built-in opkg support. Layer 2 needs it because the Russian list
  is thousands of prefixes and belongs in a kernel ipset, not the route table.

---

## Layer 1 — connect the Keenetic to your VPS with AmneziaWG

Keenetic speaks AmneziaWG natively, so it connects to your existing VPS server
with the same obfuscation your phone uses.

1. In the Keenetic web UI: **Internet → Other connections → add WireGuard
   connection**. Open **Advanced settings** and switch the protocol to
   **AmneziaWG**.
2. Fill it from your existing Amnezia client config (the one Amnezia generated):
   - Private key, Address, DNS.
   - The obfuscation params `Jc/Jmin/Jmax/S1/S2/H1/H2/H3/H4` — copy them verbatim.
   - Peer: server public key, preshared key, `Endpoint = <VPS-IP>:<port>`.
   - **Allowed IPs = `0.0.0.0/0, ::/0`** ← route everything for now.
3. Save and connect. Verify the interface shows connected.
4. **Internet → Connection Priorities (Policies)**: create a policy (e.g.
   `viaVPN`), put the AmneziaWG connection **above** your ISP, and apply that
   policy to your LAN / the devices you want covered.

At this point *all* traffic (including Russian) goes through Riga. Confirm
foreign sites work, then continue — Layer 2 gives Russia its low ping back.

> Reference: Keenetic's own WireGuard guide and a step-by-step AmneziaWG walk-
> through are linked at the bottom.

---

## Layer 2 — send Russia around the tunnel (recommended: keen-pbr)

[`keen-pbr`](https://github.com/maksimkurb/keen-pbr) is a maintained policy-based
routing toolkit built for exactly this on Keenetic/OpenWrt. It loads an IP list
into an ipset and routes matches via the interface you choose — and it hooks
into Keenetic properly so the rules survive reconnects (the part a hand-rolled
script usually gets wrong). We point it at the `ru-direct.list` your VPS serves.

1. Install Entware (opkg) — see the Keenetic Entware guide — then install
   keen-pbr per its README (`opkg install keen-pbr` from its feed, or the
   provided installer).
2. Configure **one list = the Russian ranges from your endpoint**, routed via
   your **ISP/WAN** interface (so it bypasses the VPN). In keen-pbr's config
   that's a list with:
   - `url = https://<your-endpoint>/ru-direct.list`  ← served by your VPS
   - the outbound/interface set to your **WAN**, not the AmneziaWG interface.
   Everything *not* in the list keeps following the default route — which Layer
   1 made the AmneziaWG tunnel. Net result: Russia → WAN (direct), rest → VPN.
3. Enable keen-pbr's periodic list refresh (cron) so it re-pulls `ru-direct.list`
   as your VPS regenerates it weekly.

That's it — whole-home, obfuscated, auto-updating, no toggling.

### DIY alternative (no keen-pbr)

If you'd rather not use keen-pbr, [`scripts/keenetic-bypass.sh`](../scripts/keenetic-bypass.sh)
does the minimal version by hand over Entware: it pulls `ru-direct.list`, loads
it into ipsets, and marks matching packets to your WAN table. Copy it to the
Keenetic (e.g. `/opt/etc/russia-split/`), set `ENDPOINT` and `WAN_TABLE`, and
run it from cron. Read the header — you must set the WAN routing-table/gateway
for your specific Keenetic, and re-apply on reconnect. keen-pbr exists precisely
to handle those edges, so prefer it unless you enjoy the plumbing.

---

## Keeping it fresh

Your VPS regenerates the lists weekly (the bootstrap installed that timer). The
router just needs to re-pull `ru-direct.list` on a schedule — keen-pbr does this
itself; the DIY script relies on the cron entry you add. A few-weeks-stale list
only means a handful of newly-allocated Russian IPs briefly ride the tunnel
(slightly higher ping) until the next pull. Harmless.

## Notes & honesty

- **Model matters.** Lower-RAM Keenetics handle the ipset fine (it's a hash
  lookup, not thousands of routes), but Entware needs storage. If your model
  can't run Entware, you can still keep Layer 1 (whole-home VPN) and run the
  per-device Amnezia split on the devices that need low Russian ping.
- **AmneziaWG vs plain WireGuard.** Use AmneziaWG on the Keenetic if Russian DPI
  throttles plain WireGuard to your VPS. If your VPS only exposes plain WG, plain
  WG on the Keenetic works too — just with less DPI resistance.

### Links
- Keenetic — WireGuard VPN: https://support.keenetic.com/peak/kn-2710/en/16937-wireguard-vpn.html
- Keenetic — Connection policies: https://support.keenetic.com/hero/kn-1011/en/17892-connection-policies.html
- Keenetic — Static routing: https://help.keenetic.com/hc/en-us/articles/360000925780-Static-routing
- AmneziaWG on Keenetic (walk-through): https://hub.xeovo.com/posts/189-how-to-setup-amneziawg-on-keenetic
- keen-pbr (policy-based routing toolkit): https://github.com/maksimkurb/keen-pbr
