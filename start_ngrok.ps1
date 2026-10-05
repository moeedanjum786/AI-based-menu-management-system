# start_ngrok.ps1
# Starts ngrok on port 8501 and automatically adds the
# ngrok-skip-browser-warning header to every request.

Write-Host "Starting ngrok on port 8501..."

ngrok http 8501 --request-header-add "ngrok-skip-browser-warning:true"