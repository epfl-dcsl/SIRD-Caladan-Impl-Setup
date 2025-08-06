from util import *

# Params that can apply to all servers and are placed at the top of the config file
VALID_MANUAL_PARAM_NAMES = ["protocol", "ivald", "tgtd", "szd", "load", "b", "sthr", "pacingival", "wnd", "rcverpolicy", "samplelat", "wait"]
# Params that can apply to individual servers
PER_MACHINE_PARAMS = VALID_MANUAL_PARAM_NAMES + ["machine_name", "caladan_ip", "ssh_ip", "seed", "mode", "destinations"]
VALID_SIRDOPEN_MODES = ["bidir", "server", "latency", "netpipe", "tcp-client", "tcp-server", "kernel-tcp-client",
                         "kernel-tcp-server", "udp-closed-client", "udp-closed-server"]

# Arguments for a single machine
class MachineArgs:
    def __init__(self, machine_name, caladan_ip, ssh_ip):
        self.params = {}  # always stored as strings
        self.machine_name = machine_name
        self.caladan_ip = caladan_ip
        self.ssh_ip = ssh_ip

    def set_param(self, name, value):
        if name not in PER_MACHINE_PARAMS:
            raise ValueError(f"param named {name} not supported")
        if name in self.params:
            RuntimeError(f"Attempted to set the same machine param twice")
        self.params[name] = str(value)

    def get_param(self, name):
        if name not in PER_MACHINE_PARAMS:
            raise ValueError(f"param named {name} not supported")
        if name not in self.params:
            RuntimeError(f"Param {name} not set for machine {self.ssh_ip}")
        return self.params[name]

    def print(self):
        print(f"==== MACHINE with IP {self.params['caladan_ip']} ssh: {self.params['ssh_ip']}====")
        for key, value in self.params.items():
            print(f"{key}: {value}")


class ManualConfig:
    def __init__(self, servers):
        self.global_params = {}  # always stored as strings
        self.machines: Dict[str, MachineArgs] = {}  # caladan ip addr to MachineArgs
        self.all_server_caladan_ips = [get_interface_ip(server, get_caladan_iface(server)) for server in servers]
        self.all_server_ssh_ips = [get_interface_ip(server, NIC_IFACE_SSH) for server in servers]

    def add_machine(self, mtype, idx, load, wait_for, destinations_str, sample_lat, sz_distr):
        
        # To add a machine, all global params must have been set.
        for param in VALID_MANUAL_PARAM_NAMES:
            self.get_gparam(param)

        # Map idx to server
        idx = int(idx)
        if idx > len(SERVERS) - 1:
            raise ValueError(
                f"There are more machines specified in the config than are available"
            )
        machine = SERVERS[idx]
        # Fill params
        caladan_ip_addr = get_interface_ip(machine, get_caladan_iface(machine))
        ssh_ip_addr = get_interface_ip(machine, NIC_IFACE_SSH)
        if caladan_ip_addr in self.machines:
            raise ValueError(f"Tried to insert the same machine {caladan_ip_addr} twice")
        args = MachineArgs(machine, caladan_ip_addr, ssh_ip_addr)

        # Handle mode and load
        protocol = self.get_gparam("protocol")
        if protocol == "tcp":
            mode = "tcp-client"
            if load == "0":
                mode = "tcp-server"
        elif protocol == "kernel_tcp":
            mode = "kernel-tcp-client"
            if load == "0":
                mode = "kernel-tcp-server"
        elif protocol == "udp-closed":
            mode = "udp-closed-client"
            if load == "0":
                mode = "udp-closed-server"
        else:
            mode = "bidir"
            if load == "0":
                mode = "server"
        
        if load == "x":
            load = self.get_gparam("load")  # default load
            if load == "0":
                raise ValueError(f"Global load can't be 0")

        ### Handle machine type latency
        if mtype == "l":
            mode = "latency"
            assert("tcp" not in protocol)
        elif mtype == "n":
            mode = "netpipe"
            assert("tcp" not in protocol)

        assert mode in VALID_SIRDOPEN_MODES

        # Handle wait_for
        if wait_for == "x":
            wait_for = self.get_gparam("wait")

        # Handle destinations
        if destinations_str == "x":
            dests = get_other_ips(caladan_ip_addr, self.all_server_caladan_ips)
        else:
            dests_idxs = destinations_str.split(",")
            dests = []
            for dest in dests_idxs:
                if int(dest) > len(self.all_server_caladan_ips) - 1:
                    raise ValueError(f"Destination with index {dest} is outside list {self.all_server_ips}")
                ip_dest = self.all_server_caladan_ips[int(dest)]
                if ip_dest == caladan_ip_addr:
                    raise ValueError("Cannot have self as a destination")
                dests.append(ip_dest)
            dests = " ".join(dests)

        # Handle samplelat
        if sample_lat == "x":
            samplelat = self.get_gparam("samplelat")
        else:
            samplelat = sample_lat 

        if not (samplelat == "0" or samplelat == "1"):
            raise ValueError(f"Sample latency should be either 0 or 1, was {samplelat}")    
        
        # Handle size distribution
        if sz_distr == "x":
            size_distr = self.get_gparam("szd")
        else:
            size_distr = sz_distr

        
        args.set_param("load", load)
        args.set_param("mode", mode)
        args.set_param("machine_name", machine)
        args.set_param("caladan_ip", caladan_ip_addr)
        args.set_param("ssh_ip", ssh_ip_addr)
        args.set_param("seed", idx)
        args.set_param("ivald", self.get_gparam("ivald"))
        args.set_param("tgtd", self.get_gparam("tgtd"))
        args.set_param("szd", size_distr)
        args.set_param("destinations", dests)

        # Defaults for now
        args.set_param("b", self.get_gparam("b"))
        args.set_param("sthr", self.get_gparam("sthr"))
        args.set_param("pacingival", self.get_gparam("pacingival"))
        args.set_param("wnd", self.get_gparam("wnd"))
        args.set_param("rcverpolicy", self.get_gparam("rcverpolicy"))
        args.set_param("samplelat", samplelat)
        args.set_param("wait", wait_for)

        self.machines[caladan_ip_addr] = args

    def set_gparam(self, name, val):
        if name not in VALID_MANUAL_PARAM_NAMES:
            raise ValueError(f"global param namesd {name} not supported")
        self.global_params[name] = str(val)

    def get_gparam(self, name):
        if name not in VALID_MANUAL_PARAM_NAMES:
            raise ValueError(f"global param namesd {name} not supported")
        if name not in self.global_params:
            raise ValueError(f"Global parameter {name} not set")
        return self.global_params[name]

    def get_all_machine_args(self):
        ret_str = {}  # caladan_ip to args in string format
        ret_full = {} # caladan_ip to machine args
        for caladan_ip, args in self.machines.items():
            ret_str[caladan_ip] = (
                f'{args.get_param("mode")} {args.get_param("ivald")} {args.get_param("tgtd")} {args.get_param("szd")} {args.get_param("load")} {args.get_param("b")} {args.get_param("sthr")} {args.get_param("wnd")} {args.get_param("rcverpolicy")} {args.get_param("samplelat")} {args.get_param("seed")} {args.get_param("pacingival")} {args.get_param("wait")} {args.get_param("destinations")}'
            )
            ret_full[caladan_ip] = args
        return ret_str, ret_full

    def print(self):
        print(f"**** Manual Config with global params ****")
        for key, value in self.global_params.items():
            print(f"{key}: {value}")

        print(f"\nPer machine params are:")
        for _, params in self.machines.items():
            params.print()


VALID_MACHINE_LETTERS = ["m", "l", "n"]

def read_manual_config(filename):
    ret = ManualConfig(SERVERS)

    with open(filename, "r") as file:
        for line in file:
            line = line.strip()
            if "#" in line or line == "":
                continue

            fields = line.split(" ")
            if fields[0] in VALID_MANUAL_PARAM_NAMES:
                ret.set_gparam(fields[0], fields[1])
            elif fields[0] in VALID_MACHINE_LETTERS:
                if len(fields) != 7:
                    raise ValueError(f'Each machine line should look like: {"<m/l> <machine_idx> <inject_rate> <csv of wait> <csv of destinations> <samplelat> <szd>"}')
                ret.add_machine(fields[0], fields[1], fields[2], fields[3], fields[4], fields[5], fields[6])

    return ret
