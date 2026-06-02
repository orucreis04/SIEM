#!/usr/bin/env sh
set -eu

API_URL="${API_URL:-http://localhost:8000}"

curl -sS -X POST "$API_URL/api/ingest" \
  -H "Content-Type: application/json" \
  -d '{"source_name":"linux-ssh-01","source_type":"ssh","raw_log":"Jun  2 10:12:01 siem-host sshd[1122]: Failed password for invalid user admin from 203.0.113.10 port 52212 ssh2"}'

printf "\n"

curl -sS -X POST "$API_URL/api/ingest" \
  -H "Content-Type: application/json" \
  -d '{"source_name":"web-01","source_type":"web","raw_log":"203.0.113.99 - - [02/Jun/2026:10:15:44 +0300] \"GET /.env HTTP/1.1\" 404 121 \"-\" \"curl/8.0\""}'

printf "\n"

curl -sS -X POST "$API_URL/api/ingest" \
  -H "Content-Type: application/json" \
  -d '{"source_name":"fw-01","source_type":"firewall","raw_log":"Jun  2 10:20:01 fw01 ACTION=DROP SRC=203.0.113.77 DST=10.0.0.15 PROTO=TCP SPT=44444 DPT=22"}'

printf "\n"

