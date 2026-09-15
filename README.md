# Python Network Switch Config

A Python-based Cisco IOS configuration generator that automates repetitive switch configuration work. It collects device, management, VLAN, access-port, and trunk-port information and generates configuration files ready for review and deployment.

## Features

- Generate Cisco IOS switch configurations from user input
- Configure multiple switch devices in one run
- Configure switch hostnames and management VLANs
- Validate IPv4 addresses and contiguous subnet masks
- Validate VLAN IDs from 1–4094
- Create multiple VLANs with custom names
- Assign access ports using individual ports and ranges
- Prevent duplicate access-port assignments
- Prevent access/trunk port overlap
- Configure trunk ports, native VLANs, and allowed VLAN lists
- Add optional interface descriptions
- Enable Spanning Tree PortFast and BPDU Guard on access ports
- Configure the management SVI, IP address, subnet mask, and default gateway
- Save timestamped configuration files
- Maintain a `latest_config.txt` backup
- Preserve previous generated configurations in the `configs/` directory

## Project Structure

```text
python-network-switch-config/
├── Main.py
├── devices.py
├── configs/
│   ├── latest_config.txt
│   └── <hostname>_<timestamp>_config.txt
└── README.md
```

### Main.py

Contains the interactive workflow, validation functions, Cisco IOS configuration generation, and configuration-file backup logic.

### devices.py

Contains reusable data models for VLANs, access interfaces, and trunk interfaces. The interface models include rendering methods for their Cisco IOS configuration.

## Validation

The generator validates important network inputs before generating a configuration.

### IPv4 Addresses

IPv4 addresses must contain four numeric octets, with each octet between 0 and 255.

### Subnet Masks

Subnet masks are converted to binary and checked to ensure network bits are contiguous before host bits.

### VLAN IDs

VLAN IDs must be numeric and between 1 and 4094. Duplicate VLAN IDs are rejected for the same device.

### Ports

Ports support individual values and ranges, for example:

```text
1-12,14,16
```

The generator tracks configured ports and prevents access ports from being assigned to multiple VLANs or overlapping with trunk ports.

### Allowed VLANs

Trunk allowed VLANs support individual VLANs and ranges, for example:

```text
1-10,20,30-35
```

Invalid VLAN numbers, malformed ranges, and reversed ranges are rejected.

## Running the Project

Clone the repository:

```bash
git clone https://github.com/Kobeedcain/python-network-switch-config.git
cd python-network-switch-config
```

Run the generator:

```bash
python Main.py
```

The program first asks how many devices you want to configure. It then walks through the configuration process for each device.

Example management inputs:

```text
Hostname: SW-ACCESS-01
Management VLAN: 99
Management IP: 192.168.99.10
Subnet Mask: 255.255.255.0
Default Gateway: 192.168.99.1
```

You can then define VLANs, access ports, trunk ports, allowed VLANs, native VLANs, and interface descriptions.

## Generated Configuration

A generated configuration can include sections such as:

```text
hostname SW-ACCESS-01

vlan 10
    name USERS

interface range FastEthernet 1/01-12
    switchport mode access
    switchport access vlan 10
    spanning-tree portfast
    spanning-tree bpduguard enable

interface range FastEthernet 1/024
    switchport mode trunk
    switchport trunk allowed vlan 1-10,20
    switchport trunk native vlan 99

interface vlan 99
 ip address 192.168.99.10 255.255.255.0
 ip default-gateway 192.168.99.1
 no shutdown
```

The actual configuration depends on the values entered by the user.

## Configuration Backups

Generated configurations are saved in the `configs/` directory.

Timestamped configurations use this naming format:

```text
<hostname>_YYYYMMDD_HHMMSS_config.txt
```

The most recent generated configuration is also saved as:

```text
configs/latest_config.txt
```

When the program starts, it displays previously generated configuration files so they can be located easily.

## Requirements

- Python 3.9+
- No third-party Python packages are required
- Cisco IOS-compatible lab equipment or Cisco Packet Tracer can be used to test generated configurations

## Safety

This project generates configuration text. It does not automatically connect to or modify a physical Cisco switch. Always review generated commands before deploying them to production equipment.

For testing, use a controlled lab environment such as Cisco Packet Tracer or a non-production Cisco IOS device.

## Future Improvements

- Support additional Cisco interface types such as GigabitEthernet
- Add YAML or JSON configuration input
- Add command-line arguments for non-interactive execution
- Add unit tests for validation functions
- Add configuration preview before saving
- Add configuration diffing between versions
- Add additional Cisco IOS security-hardening options
- Add support for other network vendors
- Add optional SSH-based automated deployment
- Expand reusable configuration templates

## Author

**Kobe Edcain**

GitHub: https://github.com/Kobeedcain
