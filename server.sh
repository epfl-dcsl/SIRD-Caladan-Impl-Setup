#!/bin/bash

# Start iokerneld in the background
pkill iokerneld
./iokerneld simple numanode 1 24-47,72-95 > /dev/null 2>&1 &
echo "hi"

#sleep 30 seconds until iokernel actually starts
sleep 10

echo "hi2"

# Launch sirdperf in the foreground
timeout 5m ./apps/sird_tester/sirdperf client.config server 1 5 1 > res.txt

# Once sirdperf is done, kill iokerneld
pkill iokerneld 
