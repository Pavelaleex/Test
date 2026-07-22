#!/bin/sh
###############################################################################
# russia-split-vpn — DIY Russia-bypass for Keenetic (Entware / busybox ash)
#
# The manual alternative to keen-pbr (see router/keenetic.md). Pulls the
# Russian ranges from your VPS endpoint into kernel ipsets and marks packets
# destined for them so they leave via your ISP/WAN instead of the VPN tunnel.
# Everything not in the set keeps following the default route (the AmneziaWG
# tunnel you set up in Layer 1).
#
# PREREQS on the Keenetic (Entware): ipset, iptables, curl, ip.
#   opkg install ipset iptables curl ip-full
#
# YOU MUST SET (for your router):
#   ENDPOINT   base URL from bootstrap.sh, e.g. https://myvpn.duckdns.org:8443
#   WAN_GW     your ISP gateway IP (Keenetic: `ip route | grep default`)
#   WAN_DEV    your ISP/WAN interface (e.g. ppp0 / eth3 / ISP)
# Optional: WAN_TABLE (routing table id, default 200), MARK (default 0x1)
#
# Run from cron on the Keenetic, and re-run on WAN/VPN reconnect (ndm hook).
###############################################################################
set -eu

ENDPOINT=${ENDPOINT:?set ENDPOINT=https://host:port}
WAN_GW=${WAN_GW:?set WAN_GW to your ISP gateway IP}
WAN_DEV=${WAN_DEV:?set WAN_DEV to your ISP/WAN interface}
WAN_TABLE=${WAN_TABLE:-200}
MARK=${MARK:-0x1}
SET4=ru_direct
SET6=ru_direct6
TMP=/tmp/ru-direct.list

echo "Fetching $ENDPOINT/ru-direct.list ..."
curl -fsS --max-time 60 "$ENDPOINT/ru-direct.list" -o "$TMP"
[ -s "$TMP" ] || { echo "empty list, aborting" >&2; exit 1; }

# --- (re)build the ipsets via a single restore (fast) ------------------------
ipset create "$SET4" hash:net family inet  -exist
ipset create "$SET6" hash:net family inet6 -exist
{
    echo "flush $SET4"
    echo "flush $SET6"
    while IFS= read -r cidr; do
        [ -n "$cidr" ] || continue
        case "$cidr" in
            *:*) echo "add $SET6 $cidr" ;;   # IPv6
            *.*) echo "add $SET4 $cidr" ;;   # IPv4
        esac
    done < "$TMP"
} | ipset restore -!
echo "ipsets loaded: $(ipset list "$SET4" | grep -c '/') v4, $(ipset list "$SET6" | grep -c '/') v6 prefixes"

# --- routing table that sends marked packets out the WAN ---------------------
ip route replace default via "$WAN_GW" dev "$WAN_DEV" table "$WAN_TABLE"
ip rule del fwmark "$MARK" table "$WAN_TABLE" 2>/dev/null || true
ip rule add fwmark "$MARK" table "$WAN_TABLE"

# --- mark packets whose destination is a Russian prefix ----------------------
add_rule() { iptables -t mangle -C "$@" 2>/dev/null || iptables -t mangle -A "$@"; }
add_rule PREROUTING -m set --match-set "$SET4" dst -j MARK --set-mark "$MARK"
add_rule OUTPUT     -m set --match-set "$SET4" dst -j MARK --set-mark "$MARK"

# IPv6 (skip silently if ip6tables isn't present)
if command -v ip6tables >/dev/null 2>&1; then
    ip -6 route replace default via "${WAN_GW6:-fe80::1}" dev "$WAN_DEV" table "$WAN_TABLE" 2>/dev/null || true
    ip -6 rule del fwmark "$MARK" table "$WAN_TABLE" 2>/dev/null || true
    ip -6 rule add fwmark "$MARK" table "$WAN_TABLE" 2>/dev/null || true
    add6() { ip6tables -t mangle -C "$@" 2>/dev/null || ip6tables -t mangle -A "$@"; }
    add6 PREROUTING -m set --match-set "$SET6" dst -j MARK --set-mark "$MARK" 2>/dev/null || true
    add6 OUTPUT     -m set --match-set "$SET6" dst -j MARK --set-mark "$MARK" 2>/dev/null || true
fi

echo "Done. Russian destinations now leave via $WAN_DEV; everything else via the tunnel."
