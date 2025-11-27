#!/usr/bin/env python3
"""
Advanced filtering system for Week 7
Supports dynamic multi-criteria filters and PCAP export.
"""
from scapy.all import IP, TCP, UDP, ICMP, ARP, wrpcap


class AdvancedFilter:
    def __init__(self, packets, capture_start_time=0):
        self.packets = packets
        self.start_time = capture_start_time

    def apply(self, **criteria):
        """Filter packets by multiple conditions"""
        result = []
        for pkt in self.packets:
            if not hasattr(pkt, "time"):
                continue

            proto_ok = ip_ok = port_ok = time_ok = True

            # Protocol
            proto = criteria.get("proto")
            if proto:
                proto = proto.lower()
                proto_ok = (
                    (proto == "tcp" and pkt.haslayer(TCP)) or
                    (proto == "udp" and pkt.haslayer(UDP)) or
                    (proto == "icmp" and pkt.haslayer(ICMP)) or
                    (proto == "arp" and pkt.haslayer(ARP))
                )

            # IP filtering
            src = criteria.get("src")
            dst = criteria.get("dst")
            if src and pkt.haslayer(IP):
                ip_ok &= pkt[IP].src == src
            if dst and pkt.haslayer(IP):
                ip_ok &= pkt[IP].dst == dst

            # Port filtering
            sport = criteria.get("sport")
            dport = criteria.get("dport")
            if sport and pkt.haslayer(TCP):
                port_ok &= pkt[TCP].sport == int(sport)
            if dport and pkt.haslayer(TCP):
                port_ok &= pkt[TCP].dport == int(dport)
            if sport and pkt.haslayer(UDP):
                port_ok &= pkt[UDP].sport == int(sport)
            if dport and pkt.haslayer(UDP):
                port_ok &= pkt[UDP].dport == int(dport)

            # Time window filtering
            tmin = criteria.get("tmin")
            tmax = criteria.get("tmax")
            if tmin is not None and tmax is not None:
                rel_time = pkt.time - self.start_time
                time_ok = tmin <= rel_time <= tmax

            if proto_ok and ip_ok and port_ok and time_ok:
                result.append(pkt)
        return result

    def export_filtered(self, filename, filtered_pkts):
        wrpcap(filename, filtered_pkts)
        print(f"💾 Exported {len(filtered_pkts)} filtered packets → {filename}")
