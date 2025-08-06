import util

REPO_NAME = "SIRD-Caladan-Impl"

#################################
#################################
#################################
#################################
#################################

#### Machine-specific config ####
#### For AMD RCP machines
# REMOTE_SCRIPT = "open_rcp_100G.sh"
# NIC_IFACE_CALADAN = "ens4f0np0"
# NIC_IFACE_SSH = NIC_IFACE_CALADAN
# NIC_PCI_CALADAN = "0000:81:00.0"
# NUM_CONFIG_CORES = 26

#### For sm110p cloudlab machines
# REMOTE_SCRIPT = "open_sm110p.sh"
# NIC_IFACE_CALADAN = "ens2f0np0"
# NIC_IFACE_SSH = "ens1f0np0"
# NIC_PCI_CALADAN = "0000:51:00.0"
# NUM_CONFIG_CORES = 26

#### For c6525-25g (amd*) cloudlab machines
REMOTE_SCRIPT = "open_c6525-25.sh"
NIC_IFACE_CALADAN = "enp65s0f0np0"
NIC_IFACE_SSH = "eno33np0"
NIC_PCI_CALADAN = "0000:41:00.0"
NUM_CONFIG_CORES = 26

#### For c6525-100g (amd*) cloudlab machines
# The median latency is 19.5us (intra-rack), 2.5us higher than Intel
# For Intel the wnd is 22, or 198KB which maps to around 16.5us.
# For this it should be 26 segments, or 234KB, which maps to 19.5us
# REMOTE_SCRIPT = "open_c6525-100.sh"
# NIC_IFACE_CALADAN = "enp65s0f0np0"
# NIC_IFACE_SSH = "eno33np0"
# NIC_PCI_CALADAN = "0000:41:00.0"
# NUM_CONFIG_CORES = 22

#################################
#################################
#################################
#################################
#################################


#### User's Cloudlab Config
OFED_VERSION = "MLNX_OFED_LINUX-24.04-0.6.6.0-ubuntu22.04-x86_64"
OFED_DIR = "specify/path/"
CALADAN_DIR = "specify/path/"
LOCAL_USER = "yourlocalusername"
REMOTE_USER = "yourremoteusername"
CALADAN_REPO_LINK = "git@github.com:epfl-dcsl/SIRD-Caladan-Impl.git"
PUBKEY = "id_rsa.pub"
# LIKELY A GOOD IDEA TO RESTART ALL cloudlab servers BEFORE SETTING UP the first time.
SERVERS = ["amd257","amd261","amd263","amd267","amd268","amd274"]

#################################
#################################
#################################
#################################
#################################

# FIXME: make it so no exceptions are needed (w/o making it slower)
# In case the interface for a specific machine is not the defalt one.
# execute_many "ip addr show ens2f0np0"
# execute_many "ip addr show enp65s0f0np0"
IFACE_EXCEPTIONS = {
    "sm110p-10s10601": "ens2f1np1",
    "sm110p-10s10603": "ens2f1np1",
    "sm110p-10s10604": "ens2f1np1",
}

# execute_many "ethtool -i ens2f1np1 | grep bus-info"
# execute_many "ethtool -i enp65s0f0np0 | grep bus-info"
NIC_PCI_EXCEPTIONS = {
    "sm110p-10s10601": "0000:51:00.1",
    "sm110p-10s10603": "0000:51:00.1",
    "sm110p-10s10604": "0000:51:00.1",
}


def get_caladan_iface(server):
    if util.is_ip_address(server):
        raise ValueError(
            f"get_caladan_iface() expects a server name but got IP address {server}"
        )
    if server in IFACE_EXCEPTIONS:
        return IFACE_EXCEPTIONS[server]
    return NIC_IFACE_CALADAN


def get_caladan_nic_pci_addr(server):
    if util.is_ip_address(server):
        raise ValueError(
            f"get_caladan_nic_pci_addr() expects a server name but got IP address {server}"
        )
    if server in NIC_PCI_EXCEPTIONS:
        return NIC_PCI_EXCEPTIONS[server]
    return NIC_PCI_CALADAN
