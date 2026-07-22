#!/usr/bin/env bash
###############################################################################
# russia-split-vpn — one-command VPS bootstrap
#
# Sets up an HTTPS endpoint on your VPS that serves the auto-generated
# "everything-except-Russia" routing lists, so all your devices/router pull the
# latest list instead of you re-importing by hand.
#
# SAFE ALONGSIDE AMNEZIA:
#   * It does NOT touch, restart, or reconfigure your AmneziaWG server.
#   * It never grabs a port Amnezia is using — it auto-picks a free one.
#   * The TLS cert uses a DNS challenge, so it needs no port 80.
#   * Re-running it is safe (idempotent).
#
# USAGE (run as root on the VPS):
#
#   # Recommended: free trusted cert via a DuckDNS subdomain (no domain needed)
#   DUCKDNS_SUBDOMAIN=myvpn DUCKDNS_TOKEN=xxxx-xxxx EMAIL=you@mail.com \
#       ./bootstrap.sh
#
#   # If you own a real domain already pointed at this VPS:
#   DOMAIN=vpn.example.com EMAIL=you@mail.com CERT_MODE=http ./bootstrap.sh
#
#   # No domain, don't want DuckDNS: self-signed cert (clients trust it once)
#   CERT_MODE=selfsigned ./bootstrap.sh
#
# Get a DuckDNS subdomain + token free at https://www.duckdns.org (login,
# type a subdomain, copy the token shown at the top). Point it at THIS VPS by
# setting its IP on the DuckDNS page, or the script does it for you if the
# token is provided.
###############################################################################
set -euo pipefail

# ---- settings (override via environment) ------------------------------------
APP_DIR=${APP_DIR:-/opt/russia-split-vpn}
WEB_DIR=${WEB_DIR:-/var/www/vpn}
PORT=${PORT:-}                      # empty = auto-pick a free port
CERT_MODE=${CERT_MODE:-duckdns}     # duckdns | http | selfsigned
DUCKDNS_SUBDOMAIN=${DUCKDNS_SUBDOMAIN:-}
DUCKDNS_TOKEN=${DUCKDNS_TOKEN:-}
DOMAIN=${DOMAIN:-}
EMAIL=${EMAIL:-}
VENV=${VENV:-/opt/certbot-venv}

say()  { printf '\033[1;36m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[!]\033[0m %s\n' "$*" >&2; }
die()  { printf '\033[1;31m[x]\033[0m %s\n' "$*" >&2; exit 1; }

[[ $EUID -eq 0 ]] || die "Run as root (sudo)."
SRC="$(cd "$(dirname "$0")/.." && pwd)"

# ---- 0. figure out the hostname the cert/URL will use -----------------------
if [[ "$CERT_MODE" == "duckdns" ]]; then
    [[ -n "$DUCKDNS_SUBDOMAIN" && -n "$DUCKDNS_TOKEN" ]] || die \
        "CERT_MODE=duckdns needs DUCKDNS_SUBDOMAIN and DUCKDNS_TOKEN. See header."
    HOST="${DUCKDNS_SUBDOMAIN}.duckdns.org"
elif [[ "$CERT_MODE" == "http" ]]; then
    [[ -n "$DOMAIN" ]] || die "CERT_MODE=http needs DOMAIN pointed at this VPS."
    HOST="$DOMAIN"
elif [[ "$CERT_MODE" == "selfsigned" ]]; then
    HOST="${DOMAIN:-$(curl -fsS --max-time 10 https://api.ipify.org || hostname -I | awk '{print $1}')}"
else
    die "Unknown CERT_MODE=$CERT_MODE (use duckdns | http | selfsigned)."
fi
say "Endpoint hostname: $HOST"

# ---- 1. packages ------------------------------------------------------------
say "Installing packages (nginx, python3, curl, certbot deps) ..."
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq nginx python3 python3-venv curl openssl >/dev/null

# ---- 2. deploy the generator ------------------------------------------------
say "Deploying generator to $APP_DIR ..."
mkdir -p "$APP_DIR" "$WEB_DIR"
cp "$SRC/generate.py" "$APP_DIR/"
cp -r "$SRC/templates" "$APP_DIR/"

# ---- 3. point DuckDNS at us (optional convenience) --------------------------
if [[ "$CERT_MODE" == "duckdns" ]]; then
    say "Updating DuckDNS record $HOST -> this server ..."
    curl -fsS "https://www.duckdns.org/update?domains=${DUCKDNS_SUBDOMAIN}&token=${DUCKDNS_TOKEN}&ip=" \
        && echo || warn "DuckDNS update call failed; set the IP manually on duckdns.org"
fi

# ---- 4. pick a port that Amnezia (or anything) isn't using ------------------
port_in_use() { ss -Hltn "sport = :$1" 2>/dev/null | grep -q . ; }
if [[ -z "$PORT" ]]; then
    for cand in 443 8443 9443 12443; do
        if ! port_in_use "$cand"; then PORT="$cand"; break; fi
    done
    [[ -n "$PORT" ]] || die "Could not find a free port; set PORT=NNNN and re-run."
fi
port_in_use "$PORT" && warn "Port $PORT already in use — nginx may fail; set PORT=NNNN."
say "Serving the endpoint on port $PORT (Amnezia left untouched)."

# ---- 5. obtain the TLS certificate -----------------------------------------
CERT_DIR="/etc/russia-split-vpn/tls"
mkdir -p "$CERT_DIR"
case "$CERT_MODE" in
  duckdns|http)
    [[ -n "$EMAIL" ]] || die "Set EMAIL=you@mail.com for Let's Encrypt."
    say "Setting up certbot in a venv ($VENV) ..."
    python3 -m venv "$VENV"
    "$VENV/bin/pip" install --quiet --upgrade pip
    if [[ "$CERT_MODE" == "duckdns" ]]; then
        "$VENV/bin/pip" install --quiet certbot certbot_dns_duckdns
        say "Requesting Let's Encrypt cert for $HOST via DNS-01 (no ports needed) ..."
        "$VENV/bin/certbot" certonly --non-interactive --agree-tos --email "$EMAIL" \
            --preferred-challenges dns --authenticator dns-duckdns \
            --dns-duckdns-token "$DUCKDNS_TOKEN" --dns-duckdns-propagation-seconds 60 \
            -d "$HOST"
    else
        "$VENV/bin/pip" install --quiet certbot
        say "Requesting Let's Encrypt cert for $HOST via HTTP-01 (needs port 80 free) ..."
        port_in_use 80 && die "Port 80 is busy (Amnezia?). Use CERT_MODE=duckdns instead."
        "$VENV/bin/certbot" certonly --non-interactive --agree-tos --email "$EMAIL" \
            --standalone -d "$HOST"
    fi
    LIVE="/etc/letsencrypt/live/$HOST"
    FULLCHAIN="$LIVE/fullchain.pem"; KEY="$LIVE/privkey.pem"
    # auto-renew (twice daily) reloading nginx on success
    cat >/etc/cron.d/russia-split-vpn-renew <<EOF
0 3,15 * * * root $VENV/bin/certbot renew --quiet --deploy-hook "systemctl reload nginx"
EOF
    ;;
  selfsigned)
    say "Generating a self-signed cert for $HOST (valid 10 years) ..."
    FULLCHAIN="$CERT_DIR/fullchain.pem"; KEY="$CERT_DIR/privkey.pem"
    openssl req -x509 -newkey rsa:2048 -nodes -days 3650 \
        -keyout "$KEY" -out "$FULLCHAIN" -subj "/CN=$HOST" \
        -addext "subjectAltName=DNS:$HOST,IP:${HOST}" 2>/dev/null || \
      openssl req -x509 -newkey rsa:2048 -nodes -days 3650 \
        -keyout "$KEY" -out "$FULLCHAIN" -subj "/CN=$HOST"
    warn "Self-signed: clients must trust this cert once (fingerprint printed below)."
    ;;
esac

# ---- 6. nginx server block (its own file; does not touch other vhosts) ------
say "Writing nginx config ..."
cat >/etc/nginx/sites-available/russia-split-vpn <<EOF
# russia-split-vpn endpoint — added by bootstrap.sh, safe to remove.
server {
    listen $PORT ssl;
    listen [::]:$PORT ssl;
    server_name $HOST;

    ssl_certificate     $FULLCHAIN;
    ssl_certificate_key $KEY;
    ssl_protocols TLSv1.2 TLSv1.3;

    root $WEB_DIR;
    autoindex on;               # lets you browse the generated files
    default_type text/plain;
    add_header Cache-Control "no-cache";

    location / { try_files \$uri \$uri/ =404; }
}
EOF
ln -sf /etc/nginx/sites-available/russia-split-vpn /etc/nginx/sites-enabled/russia-split-vpn
nginx -t
systemctl reload nginx

# ---- 7. systemd: generate now + weekly refresh ------------------------------
say "Installing the weekly refresh timer ..."
cat >/etc/systemd/system/ru-split-update.service <<EOF
[Unit]
Description=Refresh Russia-exclude routing lists
Wants=network-online.target
After=network-online.target
[Service]
Type=oneshot
WorkingDirectory=$APP_DIR
ExecStart=/usr/bin/python3 $APP_DIR/generate.py \\
    --out $WEB_DIR/allowed-ips.txt \\
    --list-out $WEB_DIR/allowed-ips.list \\
    --ru-out $WEB_DIR/ru-direct.list
EOF
cp "$SRC/systemd/ru-split-update.timer" /etc/systemd/system/ru-split-update.timer
systemctl daemon-reload
systemctl enable --now ru-split-update.timer
say "Generating the lists now (first run) ..."
systemctl start ru-split-update.service

# ---- 8. done ----------------------------------------------------------------
BASE="https://$HOST:$PORT"
echo
say "DONE. Your endpoint is live:"
echo "    $BASE/allowed-ips.txt   <- paste into a client AllowedIPs line"
echo "    $BASE/allowed-ips.list  <- one CIDR per line"
echo "    $BASE/ru-direct.list    <- Russian ranges (router bypass list)"
echo
ls -la "$WEB_DIR"
if [[ "$CERT_MODE" == "selfsigned" ]]; then
    echo
    say "Self-signed cert SHA-256 fingerprint (pin this on clients):"
    openssl x509 -in "$FULLCHAIN" -noout -fingerprint -sha256
fi
echo
say "Amnezia was NOT touched. Test from a client:  curl -s $BASE/ru-direct.list | head"
