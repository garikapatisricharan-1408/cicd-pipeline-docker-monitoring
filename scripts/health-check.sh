#!/bin/bash
URL=${1:-"http://localhost:5000"}
MAX=10; COUNT=0
echo "Checking health at $URL/health ..."
until curl -sf "$URL/health" > /dev/null; do
    COUNT=$((COUNT+1))
    [ $COUNT -ge $MAX ] && echo "Health check failed after $MAX attempts" && exit 1
    echo "Attempt $COUNT/$MAX — waiting 10s..."
    sleep 10
done
echo "App is healthy ✅"
