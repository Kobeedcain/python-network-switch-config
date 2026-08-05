#switch configuration Genertor
import os
from datetime import datetime


def is_valid_ip(ip_address):
    parts = ip_address.split(".")
    if len(parts) != 4:
        return False
    for part in parts:
        if not part.isdigit():
            return False
        if not 0 <= int(part) <= 255:
            return False
    return True


print("=" *40)
print("Switch Configuration Generator")
print("=" *40)

hostname = input("Enter the hostname: ")
mangement_vlan = input("Enter the management VLAN: ")

while True:
    management_ip = input("Enter the management IP address: ")
    if is_valid_ip(management_ip):
        break
    print("Invalid IP address. Please enter a valid IPv4 address.")

subnet_mask = input("Enter the subnet mask: ")

while True:
    default_gateway = input("Enter the default gateway: ")
    if is_valid_ip(default_gateway):
        break
    print("Invalid IP address. Please enter a valid IPv4 address.")

num_vlans = int(input("Enter the number of VLANs to configure: "))
vlans_config = ""
access_interface_config = ""
trunk_interface_config = ""

for i in range(num_vlans):
    vlan_id = input(f"Enter VLAN ID for VLAN {i+1}: ")
    vlan_name = input(f"Enter VLAN name for VLAN {i+1}: ")
    ports = input(f"Enter ports for VLAN {vlan_id} (example: 1-12,14,16):")
    port_description = input(f"Enter a description for ports in VLAN {vlan_id} (press Enter to skip): ")
    vlans_config += f"""
vlan {vlan_id}
    name {vlan_name}
    """
    access_interface_config += f"""interface range FastEthernet 1/0{ports}
    switchport mode access
    switchport access vlan {vlan_id}
    spanning-tree portfast
    spanning-tree bpduguard enable
    """
    if port_description:
        access_interface_config += f"    description {port_description}\n"

num_trunk_ports = int(input("Enter the number of trunk ports to configure (0 if none): "))
for i in range(num_trunk_ports):
    trunk_ports = input(f"Enter trunk ports for trunk port {i+1} (example: 24,25): ")
    allowed_vlans = input(f"Enter allowed VLANs for trunk port {i+1} (example: 1-10,20): ")
    native_vlan = input(f"Enter the native VLAN for trunk port {i+1} (press Enter for 1): ") or "1"
    trunk_description = input(f"Enter a description for trunk port {i+1} (press Enter to skip): ")
    trunk_interface_config += f"""interface range FastEthernet 1/0{trunk_ports}
    switchport mode trunk
    switchport trunk allowed vlan {}allowed_vlans
    switchport trunk native vlan {native_vlan}
    """
    if trunk_description:
        trunk_interface_config += f"    description {trunk_description}\n"

#generate cisco switch configuration
config = f"""

hostname {hostname}

{vlans_config}

! Access Port Configuration
{access_interface_config}

! Trunk Port Configuration
{trunk_interface_config}

interface vlan {mangement_vlan}
 ip address {management_ip} {subnet_mask}
 ip default-gateway {default_gateway}
no shutdown
"""

#save configuration to file
output_dir = os.path.join(os.path.dirname(__file__), "configs")
os.makedirs(output_dir, exist_ok=True)
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
config_file = os.path.join(output_dir, f"{hostname}_{timestamp}_config.txt")
with open(config_file, "w") as file:
    file.write(config)
print(f"Configuration saved to {config_file}")
