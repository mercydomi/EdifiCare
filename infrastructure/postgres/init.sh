#!/bin/sh
set -eu
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres \
  --set=auth_password="$AUTH_DB_PASSWORD" \
  --set=finance_password="$FINANCE_DB_PASSWORD" \
  --set=community_password="$COMMUNITY_DB_PASSWORD" <<'SQL'
CREATE ROLE edificare_auth LOGIN PASSWORD :'auth_password';
CREATE ROLE edificare_finance LOGIN PASSWORD :'finance_password';
CREATE ROLE edificare_community LOGIN PASSWORD :'community_password';
CREATE DATABASE edificare_auth OWNER edificare_auth;
CREATE DATABASE edificare_finance OWNER edificare_finance;
CREATE DATABASE edificare_community OWNER edificare_community;
SQL
