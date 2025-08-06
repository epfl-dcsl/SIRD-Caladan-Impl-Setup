#!/bin/bash

# This script is meant to be executed with sudo rights

script_dir="$(dirname "$(realpath "$0")")"
LOG_FILE="$script_dir/bidir-script-out.txt"
NIC_STATE_BEFORE_FILE="$script_dir/nic-before.txt"
NIC_STATE_AFTER_FILE="$script_dir/nic-after.txt"
NIC_STATE_DIFF_FILE="$script_dir/nic-diff.txt"
PROC_STAT_BEFORE_FILE="$script_dir/stat-before.txt"
PROC_STAT_AFTER_FILE="$script_dir/stat-after.txt"
PROC_STAT_DIFF_FILE="$script_dir/stat-diff.txt"
IFACE_NAME="ens2f0np0"
# PERF_OUT_DIR="$script_dir"

echo "Saving logs in $LOG_FILE"
echo "Staring experiment" > $LOG_FILE 2>&1

# Start iokerneld in the background
pkill iokerneld >> $LOG_FILE 2>&1

ethtool -S "$IFACE_NAME" > $NIC_STATE_BEFORE_FILE
cat /proc/stat > $PROC_STAT_BEFORE_FILE

iokernelcmd="./iokerneld simple numanode 0 nicpci $1 2-31 >> $LOG_FILE 2>&1"
# iokernelcmd="./iokerneld simple numanode 0 nicpci $1 0-15 >> $LOG_FILE 2>&1"  # Not enough cores.

echo "Starting iokernel on $(date +"%Y-%m-%d %I:%M:%S %p")" >> $LOG_FILE 2>&1
echo "Executing $iokernelcmd"  >> $LOG_FILE 2>&1
eval $iokernelcmd & # > /dev/null 2>&1 &

#sleep until iokernel actually starts
sleep 7
echo "!!!!! iokernel should have started by now !!!!!" >> $LOG_FILE 2>&1

# # Start perf sched
# perf_sched_cmd="perf sched record --cpu 24-47,72-95"
# echo "Starting perf sched" >> $LOG_FILE 2>&1
# eval $perf_sched_cmd &

cd "./apps/sird_tester"  # for the distr read() to work..
echo "Starting app with args ${@:2}" >> $LOG_FILE 2>&1
echo "on $(date +"%Y-%m-%d %I:%M:%S %p")" >> $LOG_FILE 2>&1
# Launch sirdperf in the foreground
timeout 3m ./sirdopen ../../client.config "${@:2}" >> $LOG_FILE 2>&1

# # Stop perf sched
# pkill -INT perf >> $LOG_FILE 2>&1

# Once sirdperf is done, kill iokerneld
pkill iokerneld >> $LOG_FILE 2>&1


ethtool -S "$IFACE_NAME" > $NIC_STATE_AFTER_FILE
cat /proc/stat > $PROC_STAT_AFTER_FILE

echo "Printing the delta of nic counters in $NIC_STATE_DIFF_FILE" >> $LOG_FILE 2>&1

paste $NIC_STATE_BEFORE_FILE $NIC_STATE_AFTER_FILE | awk -F'\t' '$1 != $2 {print "before:", $1, "after:", $2}' &> $NIC_STATE_DIFF_FILE
paste $PROC_STAT_BEFORE_FILE $PROC_STAT_AFTER_FILE | awk -F'\t' '$1 != $2 {print "before:", $1, "after:", $2}' &> $PROC_STAT_DIFF_FILE

# sleep 3
# echo "Running perf analysis" >> $LOG_FILE 2>&1
# cd "../.."
# perf sched latency &> "$PERF_OUT_DIR/perf_sched_latency.txt"
# perf sched map &> "$PERF_OUT_DIR/perf_sched_map.txt"
# perf sched timehist &> "$PERF_OUT_DIR/perf_sched_timehist.txt"
# perf sched timehist -MVw &> "$PERF_OUT_DIR/perf_sched_timehist-MVw.txt"
# perf sched script &> "$PERF_OUT_DIR/perf_sched_script.txt"


# sudo perf sched record --cpu 24-47,72-95
# sudo perf sched latency &> "perf_sched_latency.txt"
# sudo perf sched map --compact &> "perf_sched_map.txt"
# sudo perf sched timehist &> "perf_sched_timehist.txt"
# sudo perf sched timehist -MVw &> "perf_sched_timehist-MVw.txt"
# sudo perf sched script &> "perf_sched_script.txt"