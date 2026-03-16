#!/bin/bash
export PATH=$PATH:/usr/local/bin:/opt/homebrew/bin
echo "Starting Streamlit..."
streamlit run app.py --server.port 8502 --server.headless true > streamlit.log 2>&1 &
STREAMLIT_PID=$!

echo "Waiting for Streamlit to initialize..."
sleep 3

echo "Starting LocalTunnel to expose port 8502..."
npx --yes localtunnel --port 8502 --subdomain tnpolice-confession-gen > tunnel.log 2>&1 &
TUNNEL_PID=$!

echo "LocalTunnel PID: $TUNNEL_PID"
echo "Streamlit PID: $STREAMLIT_PID"

# Read the tunnel URL and print it out clearly
sleep 4
echo "========================================="
cat tunnel.log
echo "========================================="

wait $TUNNEL_PID
