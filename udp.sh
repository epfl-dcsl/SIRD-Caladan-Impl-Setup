#!/bin/bash

# This script is meant to be executed with sudo rights
echo "This is script udp.sh"

script_dir="$(dirname "$(realpath "$0")")"
LOG_FILE="$script_dir/bidir-script-out.txt"
NIC_STATE_BEFORE_FILE="$script_dir/nic-before.txt"
NIC_STATE_AFTER_FILE="$script_dir/nic-after.txt"
NIC_STATE_DIFF_FILE="$script_dir/nic-diff.txt"
PROC_STAT_BEFORE_FILE="$script_dir/stat-before.txt"
PROC_STAT_AFTER_FILE="$script_dir/stat-after.txt"
PROC_STAT_DIFF_FILE="$script_dir/stat-diff.txt"

# Start iokerneld in the background
pkill iokerneld

ethtool -S ens4f0np0 > $NIC_STATE_BEFORE_FILE
sudo cat /proc/stat > $PROC_STAT_BEFORE_FILE

iokernelcmd="./iokerneld simple numanode 1 nicpci 0000:81:00.0 24-47,72-95 > $LOG_FILE 2>&1"

echo "Saving logs in $LOG_FILE"

echo "Starting iokernel on $(date +"%Y-%m-%d %I:%M:%S %p")" >> $LOG_FILE 2>&1
echo "Executing $iokernelcmd"
eval $iokernelcmd & # > /dev/null 2>&1 &

#sleep 10 seconds until iokernel actually starts
sleep 10
echo "!!!!! iokernel should have started by now !!!!!" >> $LOG_FILE 2>&1

cd "./apps/sird_tester"  # for the distr read() to work..
echo "Starting UDP app with args $@" >> $LOG_FILE 2>&1
echo "on $(date +"%Y-%m-%d %I:%M:%S %p")" >> $LOG_FILE 2>&1
# Launch sirdperf in the foreground
timeout 3m ./udpopen ../../client.config "$@" >> $LOG_FILE 2>&1

# Once sirdperf is done, kill iokerneld
pkill iokerneld 

ethtool -S ens4f0np0 > $NIC_STATE_AFTER_FILE
sudo cat /proc/stat > $PROC_STAT_AFTER_FILE

echo "Printing the delta of nic counters in $NIC_STATE_DIFF_FILE" >> $LOG_FILE 2>&1

paste $NIC_STATE_BEFORE_FILE $NIC_STATE_AFTER_FILE | awk -F'\t' '$1 != $2 {print "before:", $1, "after:", $2}' &> $NIC_STATE_DIFF_FILE
paste $PROC_STAT_BEFORE_FILE $PROC_STAT_AFTER_FILE | awk -F'\t' '$1 != $2 {print "before:", $1, "after:", $2}' &> $PROC_STAT_DIFF_FILE
