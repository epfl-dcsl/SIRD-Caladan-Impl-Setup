#!/bin/bash
script_dir="$(dirname "$(realpath "$0")")"
LOG_FILE="$script_dir/bidir-script-out.txt"
NIC_STATE_BEFORE_FILE="$script_dir/nic-before.txt"
NIC_STATE_AFTER_FILE="$script_dir/nic-after.txt"
NIC_STATE_DIFF_FILE="$script_dir/nic-diff.txt"
PROC_STAT_BEFORE_FILE="$script_dir/stat-before.txt"
PROC_STAT_AFTER_FILE="$script_dir/stat-after.txt"
PROC_STAT_DIFF_FILE="$script_dir/stat-diff.txt"


ethtool -S ens4f0np0 > $NIC_STATE_BEFORE_FILE
sudo cat /proc/stat > $PROC_STAT_BEFORE_FILE


cd "./apps/sird_tester"  # for the distr read() to work..
echo "Starting kernelopen with args $@" >> $LOG_FILE 2>&1
echo "on $(date +"%Y-%m-%d %I:%M:%S %p")" >> $LOG_FILE 2>&1

timeout 3m ./kernelopen ../../client.config "$@" >> $LOG_FILE 2>&1

ethtool -S ens4f0np0 > $NIC_STATE_AFTER_FILE
sudo cat /proc/stat > $PROC_STAT_AFTER_FILE

echo "Printing the delta of nic counters in $NIC_STATE_DIFF_FILE" >> $LOG_FILE 2>&1

paste $NIC_STATE_BEFORE_FILE $NIC_STATE_AFTER_FILE | awk -F'\t' '$1 != $2 {print "before:", $1, "after:", $2}' &> $NIC_STATE_DIFF_FILE
paste $PROC_STAT_BEFORE_FILE $PROC_STAT_AFTER_FILE | awk -F'\t' '$1 != $2 {print "before:", $1, "after:", $2}' &> $PROC_STAT_DIFF_FILE
