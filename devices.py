from dataclasses import dataclass


@dataclass
class Vlan:
    vlan_id: str
    name: str


@dataclass
class AccessInterface:
    ports: str
    vlan_id: str
    description: str = ""

    def render(self):
        description = f"    description {self.description}\n" if self.description else ""
        return (
            f"interface range FastEthernet 1/0{self.ports}\n"
            "    switchport mode access\n"
            f"    switchport access vlan {self.vlan_id}\n"
            "    spanning-tree portfast\n"
            "    spanning-tree bpduguard enable\n"
            f"{description}"
        )


@dataclass
class TrunkInterface:
    ports: str
    allowed_vlans: str
    native_vlan: str
    description: str = ""

    def render(self):
        description = f"    description {self.description}\n" if self.description else ""
        return (
            f"interface range FastEthernet 1/0{self.ports}\n"
            "    switchport mode trunk\n"
            f"    switchport trunk allowed vlan {self.allowed_vlans}\n"
            f"    switchport trunk native vlan {self.native_vlan}\n"
            f"{description}"
        )
