#!/usr/bin/env bash
###############################################################################
# russia-split-vpn — client-side auto-updater (Linux / wg-quick hosts)
#
# What "client-side updater" means: instead of you manually re-importing the
# routing list every time it changes on the server, this script — run on a
# Linux client, mini-PC, or router with wg-quick — pulls the latest
# AllowedIPs from your VPS endpoint and applies it to the *running* tunnel
# with `wg syncconf`, so nothing drops. Put it on a cron/timer and forget it.
#
# (Phones use the Amnezia app, which can't be scripted — on a phone you just
#  re-import the .conf occasionally. This script is for Linux/router tunnels.)
#
# USAGE:
#   ENDPOINT=https://myvpn.duckdns.org:8443 IFACE=wg0 ./client-update.sh
#
#   ENDPOINT  base URL printed by bootstrap.sh (no trailing slash)
#   IFACE     the wg-quick interface name (default: wg0)
#   CONF      path to the .conf (default: /etc/wireguard/<IFACE>.conf)
#   CAFILE    optional: path to the self-signed cert to trust (selfsigned mode)
###############################################################################
set -euo pipefail

ENDPOINT=${ENDPOINT:?set ENDPOINT=https://host:port}
IFACE=${IFACE:-wg0}
CONF=${CONF:-/etc/wireguard/$IFACE.conf}
CURL_OPTS=(-fsS --max-time 60)
[[ -n "${CAFILE:-}" ]] && CURL_OPTS+=(--cacert "$CAFILE")

command -v wg >/dev/null || { echo "wireguard-tools (wg) not installed" >&2; exit 1; }
[[ -f "$CONF" ]] || { echo "config not found: $CONF" >&2; exit 1; }

echo "Fetching AllowedIPs from $ENDPOINT ..."
NEW=$(curl "${CURL_OPTS[@]}" "$ENDPOINT/allowed-ips.txt")
[[ -n "$NEW" ]] || { echo "empty list, aborting" >&2; exit 1; }

# Replace the AllowedIPs line inside the [Peer] section.
TMP=$(mktemp)
awk -v repl="AllowedIPs = $NEW" '
    /^[[:space:]]*AllowedIPs[[:space:]]*=/ { print repl; next }
    { print }
' "$CONF" > "$TMP"

if grep -q "^AllowedIPs = $NEW$" "$TMP" && cmp -s "$TMP" "$CONF"; then
    echo "AllowedIPs already current — nothing to do."
    rm -f "$TMP"; exit 0
fi

cp "$CONF" "$CONF.bak"
mv "$TMP" "$CONF"
chmod 600 "$CONF"

# Apply live without tearing the tunnel down.
if wg show "$IFACE" >/dev/null 2>&1; then
    echo "Applying to live interface $IFACE via wg syncconf ..."
    wg syncconf "$IFACE" <(wg-quick strip "$IFACE")
else
    echo "Interface $IFACE is down; bringing it up ..."
    wg-quick up "$IFACE"
fi
echo "Done. (previous config saved at $CONF.bak)"
