#!/bin/bash
# start_ngrok.sh
# Starts ngrok with the ngrok-skip-browser-warning header automatically set,
# so customers on mobile phones never see the interstitial warning page.
#
# Usage: bash start_ngrok.sh
#
# This uses the --request-header-add flag which injects the header
# at the tunnel level for EVERY request, making it fully transparent.

ngrok http 8501 \
  --request-header-add "ngrok-skip-browser-warning:true"
