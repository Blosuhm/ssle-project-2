#!/usr/bin/env bash
set -eu

username=$(head -c 16 /dev/urandom | xxd -p)
password=$(head -c 16 /dev/urandom | xxd -p)

auth_ip='10.0.198.136'
quotes_ip='10.0.190.73'

echo "Username: $username"
echo "Password: $password"

curl -X POST \
  -H 'Content-Type: application/json' \
  "http://$auth_ip/api/auth/signup" \
  --data '{"username": "'$username'", "password": "'$password'"}'

while true; do
token=$(curl -X POST \
  -H 'Content-Type: application/json' \
  "http://$auth_ip/api/auth/login" \
  --data '{"username": "'$username'", "password": "'$password'"}' 2>/dev/null | jq -r '.token')

echo "Attacking quotes for 15m with token: $token"
hey -m POST \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer '"$token"'' \
  -d '{"content": "content", "author": "author", "year": 0}' \
  -c 80 \
  -z 15m \
  "http://$quotes_ip/api/quote"

  sleep 10
done
