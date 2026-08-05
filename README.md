# python-network-switch-config

# Developed a Python application that automates Cisco switch configuration generation by collecting user-defined network parameters and producing a deployment-ready configuration file.

Features include:
- Generates Cisco IOS switch configurations automatically
- Configures switch hostname
- Creates multiple VLANs with custom VLAN names
- Assigns access ports to VLANs
- Generates trunk port configurations
- Configures native VLANs and allowed VLAN lists
- Adds optional interface descriptions
- Configures the management VLAN interface (SVI)
- Assigns management IP address and subnet mask
- Configures the default gateway
- Enables recommended access port settings including PortFast and BPDU Guard
- Saves generated configurations as timestamped text files
- Organizes generated configurations into a dedicated output directory
- Eliminates repetitive manual CLI configuration and reduces configuration errors
