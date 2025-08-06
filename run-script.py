#!/bin/env python3
import os
import sys
import subprocess
from multiprocessing import Process
import time
from util import *
from manual_config import *

from params import *

# switch stats https://enterprise-support.nvidia.com/s/article/understanding-mlx5-ethtool-counters
# ethtool -S ens4f0np0 | grep -E "rx_disc|rx_buffer_pass"

def run_sird_setup(ssh_addr, script_file, manual_config_file, do_git_pull=False):
    copy_to_remote(ssh_addr, script_file, f"~/{REPO_NAME}/test-script.sh")
    copy_to_remote(ssh_addr, manual_config_file, f"~/{REPO_NAME}/config-file.txt")
    if do_git_pull:
        run_remote(ssh_addr,f"~/{REPO_NAME}", "git pull")
    run_remote(ssh_addr,f"~/{REPO_NAME}", "make clean && make -j")
    run_remote(ssh_addr,f"~/{REPO_NAME}/apps/sird_tester", "make clean && make -j")
    run_remote(ssh_addr,f"~/{REPO_NAME}", "chmod +x test-script.sh")
    try: # optional, delete tt_open.txt
        run_remote(ssh_addr,f"~/{REPO_NAME}/apps/sird_tester", "rm -f tt_open.txt")
        run_remote(ssh_addr,f"~/{REPO_NAME}/apps/sird_tester", "rm -f tracing.txt")
    except Exception as e:
        pass

def run_sird_run(server, args=""):
    return run_remote(server, f"~/{REPO_NAME}", f"sudo ./test-script.sh {args}", bg=True)

def run_sird_lat_tester(server, dst):
    run_sird_run(server, "nplite " + dst) 

def check_if_performance(server):
    print(f"CPU governer setting for server: {server}")
    return run_remote(server,"~", "cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor")

def run_sird_incast(servers,clients):
    client_ips = [get_interface_ip(server, get_caladan_iface(server)) for server in clients]
    server_ips = [get_interface_ip(server, get_caladan_iface(server)) for server in servers]
    print(f"servers {servers}\nclients {clients}")

    server_joins = []
    client_joins = []
    for server_ip in server_ips:
        run_sird_setup(server_ip,"server.sh")
        server_joins.append(run_sird_run(server_ip))

    for client_ip in client_ips:
        run_sird_setup(client_ip,"client.sh")
        client_joins.append(run_sird_run(client_ip," ".join(server_ips)))
    for join in server_joins:
        stdout,stderr = join.communicate()
        print(stdout)
    print("servers done")
    for join in client_joins:
        stdout,stderr = join.communicate()
        print(stdout)
    print("clients done")

def run_sird_open(argv):
    do_git_pull = True
    if REMOTE_USER == "rkosta":
        do_git_pull = True

    if argv[1] != "manual":
        raise ValueError("Only 'manual' mode is supported")

    manual_config_file = argv[2]
    config: ManualConfig = read_manual_config(manual_config_file)
    
    # Setup
    args_str, args_full = config.get_all_machine_args()
    print(f"All args: {args_str}")
    processes = []
    for caladan_ip in args_str:
        ssh_ip = args_full[caladan_ip].get_param("ssh_ip")
        args = args_str[caladan_ip]
        print(f"=== Setting up server {caladan_ip} (ssh: {ssh_ip})===")

        script = REMOTE_SCRIPT
        if "kernel" in args:
            script = "kernel.sh"
        if "udp" in args:
            print(f"Using script udp.sh")
            script = "udp.sh" # FIXME
        
        
        p = Process(target=run_sird_setup, args=(ssh_ip, script, manual_config_file, do_git_pull))
        p.start()
        processes.append(p)

    for p in processes:
        p.join()

    # Start
    for caladan_ip, args in args_str.items():
        ssh_ip = args_full[caladan_ip].get_param("ssh_ip")
        nic_iface = get_caladan_nic_pci_addr(args_full[caladan_ip].get_param("machine_name"))
        args = f"{nic_iface} {args}"
        print(f"On {ssh_ip} Starting {caladan_ip}: {args}")
        run_sird_run(ssh_ip, args=args)


# must add test-script.sh to NOPASSWD
# sudo visudo
# <username> ALL=(ALL) NOPASSWD: /home/<username>/{REPO_NAME}/test-script.sh  -  setup script does it by adding a rule in /etc/sudoers.d/<uname>

def main():
    run_sird_open(sys.argv)

main()
