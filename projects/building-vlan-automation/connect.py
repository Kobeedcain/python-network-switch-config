from netmiko import ConnectHandler
import Devices as Devices


for switch in Devices.switches:
    connection = ConnectHandler(**switch)
    enter_config = connection.send_command("enable")
    enter_config = connection.send_command("configure terminal")
    enter_config = connection.send_command(
        f"ip address {switch['ip']} {switch['subnet']}"
    )
    #connection.disconnect()

for router in Devices.routers:
    connection = ConnectHandler(**router)
    enter_config = connection.send_command("enable")
    enter_config = connection.send_command("configure terminal")
    enter_config = connection.send_command(
        f"ip address {router['ip']} {router['subnet']}"
    )
    #connection.disconnect()

# building 1 switches
for switch in Devices.building1_switches:
    connection = ConnectHandler(**switch)
    enter_config = connection.send_command("enable")
    enter_config = connection.send_command("configure terminal")
    enter_config = connection.send_command
    enter_config = connection.send_command(
        output = connection.send_config_set([
            f"vlan {switch['vlan']}",
        ])
    )
    #connection.disconnect()

# building 2 switches
for switch in Devices.building2_switches:
    connection = ConnectHandler(**switch)
    enter_config = connection.send_command("enable")
    enter_config = connection.send_command("configure terminal")
    enter_config = connection.send_command(
        output = connection.send_config_set([
            f"vlan {switch['vlan']}",
        ])
    )
    #connection.disconnect()

print("Configuration completed successfully.")
;
def devices():
    connection.disconnect()
