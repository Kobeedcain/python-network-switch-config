# Switch Configuration Generator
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


def is_valid_subnet_mask(subnet_mask):
    if not subnet_mask:
        return False
    parts = subnet_mask.split(".")
    if len(parts) != 4:
        return False

    binary_bits = ""
    for part in parts:
        if not part.isdigit():
            return False
        value = int(part)
        if not 0 <= value <= 255:
            return False
        binary_bits += format(value, "08b")

    seen_zero = False
    for bit in binary_bits:
        if bit == "1" and seen_zero:
            return False
        if bit == "0":
            seen_zero = True
    return True


def is_valid_vlan_id(vlan_id):
    if not vlan_id.isdigit():
        return False
    vlan_number = int(vlan_id)
    return 1 <= vlan_number <= 4094


def is_valid_allowed_vlans(vlans):
    if not vlans or not vlans.strip():
        return False
    cleaned = vlans.replace(" ", "")
    if not __import__("re").fullmatch(r"[0-9,-]+", cleaned):
        return False

    for item in cleaned.split(","):
        if not item:
            return False
        if "-" in item:
            range_parts = item.split("-")
            if len(range_parts) != 2:
                return False
            start, end = range_parts
            if not start.isdigit() or not end.isdigit():
                return False
            if not (1 <= int(start) <= 4094 and 1 <= int(end) <= 4094):
                return False
            if int(start) > int(end):
                return False
        else:
            if not item.isdigit():
                return False
            if not 1 <= int(item) <= 4094:
                return False
    return True


def parse_port_list(ports):
    if not ports or not ports.strip():
        return None

    parsed_ports = set()
    for item in ports.replace(" ", "").split(","):
        if not item:
            return None
        if "-" in item:
            range_parts = item.split("-")
            if len(range_parts) != 2 or not all(part.isdigit() for part in range_parts):
                return None
            start, end = map(int, range_parts)
            if start < 1 or start > end:
                return None
            parsed_ports.update(range(start, end + 1))
        else:
            if not item.isdigit() or int(item) < 1:
                return None
            parsed_ports.add(int(item))

    return parsed_ports


def get_existing_config_files(output_dir):
    if not os.path.exists(output_dir):
        return []
    files = []
    for file_name in os.listdir(output_dir):
        if file_name.endswith("_config.txt"):
            files.append(os.path.join(output_dir, file_name))
    return sorted(files)


def save_config(output_dir, hostname, config):
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    config_file = os.path.join(output_dir, f"{hostname}_{timestamp}_config.txt")
    with open(config_file, "w", encoding="utf-8") as file:
        file.write(config)

    latest_file = os.path.join(output_dir, "latest_config.txt")
    with open(latest_file, "w", encoding="utf-8") as file:
        file.write(config)

    return config_file


def configure_device(output_dir):
    hostname = input("Enter the hostname: ")

    while True:
        management_vlan = input("Enter the management VLAN: ").strip()
        if is_valid_vlan_id(management_vlan):
            break
        print("Management VLAN must be a number between 1 and 4094.")

    while True:
        management_ip = input("Enter the management IP address: ").strip()
        if is_valid_ip(management_ip):
            break
        print("Invalid IP address. Please enter a valid IPv4 address.")

    while True:
        subnet_mask = input("Enter the subnet mask: ").strip()
        if is_valid_subnet_mask(subnet_mask):
            break
        print("Subnet mask must be a valid IPv4 subnet mask such as 255.255.255.0.")

    while True:
        default_gateway = input("Enter the default gateway: ").strip()
        if is_valid_ip(default_gateway):
            break
        print("Invalid IP address. Please enter a valid IPv4 address.")

    while True:
        try:
            num_vlans = int(input("Enter the number of VLANs to configure: "))
            if num_vlans >= 0:
                break
            raise ValueError
        except ValueError:
            print("VLAN count must be a non-negative number.")

    vlans_config = ""
    access_interface_config = ""
    trunk_interface_config = ""
    configured_vlan_ids = set()
    access_ports = set()
    trunk_ports_configured = set()

    for i in range(num_vlans):
        while True:
            vlan_id = input(f"Enter VLAN ID for VLAN {i+1}: ").strip()
            if is_valid_vlan_id(vlan_id) and vlan_id not in configured_vlan_ids:
                break
            if vlan_id in configured_vlan_ids:
                print("That VLAN ID has already been configured for this device.")
            else:
                print("VLAN ID must be a number between 1 and 4094.")
        configured_vlan_ids.add(vlan_id)

        vlan_name = input(f"Enter VLAN name for VLAN {i+1}: ")

        while True:
            ports = input(f"Enter ports for VLAN {vlan_id} (example: 1-12,14,16): ")
            parsed_ports = parse_port_list(ports)
            if parsed_ports is None:
                print("Ports must use numbers or ranges, such as 1-12,14,16.")
            elif parsed_ports & access_ports:
                print("One or more access ports are already assigned to another VLAN.")
            elif parsed_ports & trunk_ports_configured:
                print("Access ports cannot overlap with configured trunk ports.")
            else:
                break

        access_ports.update(parsed_ports)
        port_description = input(
            f"Enter a description for ports in VLAN {vlan_id} (press Enter to skip): "
        )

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

    while True:
        try:
            num_trunk_ports = int(
                input("Enter the number of trunk ports to configure (0 if none): ")
            )
            if num_trunk_ports >= 0:
                break
            raise ValueError
        except ValueError:
            print("Trunk port count must be a non-negative number.")

    for i in range(num_trunk_ports):
        while True:
            trunk_ports = input(
                f"Enter trunk ports for trunk port {i+1} (example: 24,25): "
            ).strip()
            parsed_trunk_ports = parse_port_list(trunk_ports)
            if parsed_trunk_ports is None:
                print("Ports must use numbers or ranges, such as 24,25.")
            elif parsed_trunk_ports & access_ports:
                print("Trunk ports cannot overlap with configured access ports.")
            elif parsed_trunk_ports & trunk_ports_configured:
                print("Those trunk ports have already been configured.")
            else:
                break

        trunk_ports_configured.update(parsed_trunk_ports)

        while True:
            allowed_vlans = input(
                f"Enter allowed VLANs for trunk port {i+1} (example: 1-10,20): "
            ).strip()
            if is_valid_allowed_vlans(allowed_vlans):
                break
            print("Allowed VLANs must use valid VLAN numbers or ranges, such as 1-10,20.")

        while True:
            native_vlan = (
                input(
                    f"Enter the native VLAN for trunk port {i+1} (press Enter for 1): "
                ).strip()
                or "1"
            )
            if is_valid_vlan_id(native_vlan):
                break
            print("Native VLAN must be a number between 1 and 4094.")

        trunk_description = input(
            f"Enter a description for trunk port {i+1} (press Enter to skip): "
        )
        trunk_interface_config += f"""interface range FastEthernet 1/0{trunk_ports}
    switchport mode trunk
    switchport trunk allowed vlan {allowed_vlans}
    switchport trunk native vlan {native_vlan}
    """
        if trunk_description:
            trunk_interface_config += f"    description {trunk_description}\n"

    config = f"""
hostname {hostname}

{vlans_config}

! Access Port Configuration
{access_interface_config}

! Trunk Port Configuration
{trunk_interface_config}

interface vlan {management_vlan}
 ip address {management_ip} {subnet_mask}
 ip default-gateway {default_gateway}
no shutdown
"""

    config_file = save_config(output_dir, hostname, config)
    print(f"Configuration saved to {config_file}")
    print("Latest backup saved to: configs/latest_config.txt")
    print("If you mess up, open the latest backup file and rerun the script with those values.")


def main():
    print("=" * 40)
    print("Switch Configuration Generator")
    print("=" * 40)

    output_dir = os.path.join(os.path.dirname(__file__), "configs")
    existing_configs = get_existing_config_files(output_dir)

    if existing_configs:
        print("Previous saved configs:")
        for index, file_path in enumerate(existing_configs, start=1):
            print(f"  {index}. {os.path.basename(file_path)}")
        print("Latest backup is saved as: latest_config.txt")
        print("You can reopen any old file from the configs folder.")

    while True:
        try:
            num_devices = int(input("Enter the number of devices to configure: "))
            if num_devices > 0:
                break
            raise ValueError
        except ValueError:
            print("Device count must be a positive number.")

    for device_number in range(1, num_devices + 1):
        print(f"\nConfiguring device {device_number} of {num_devices}")
        configure_device(output_dir)


if __name__ == "__main__":
    main()
