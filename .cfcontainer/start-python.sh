#!/bin/sh
set -eu

nginx

exec gunicorn \
    --chdir "${cf}" \
    --bind 127.0.0.1:5000 \
    --workers "${WEB_WORKERS:-2}" \
    --access-logfile /var/log/cartoforum/access.log \
    --error-logfile /var/log/cartoforum/error.log \
    --reload \
    app:cfapp