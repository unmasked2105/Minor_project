#!/usr/bin/env python3
"""
GUI Utility Functions for Wireshark Clone
Helper functions for formatting, threading, and GUI operations
"""
import threading
from datetime import datetime

def format_packet_data(packet):
    """Extract and format packet data for display in table"""
    src_ip = dst_ip = src_port = dst_port = proto = "-"
    length = len(packet)
    
    if packet.haslayer("IP"):
        src_ip = packet["IP"].src
        dst_ip = packet["IP"].dst
    
    if packet.haslayer("TCP"):
        src_port = str(packet["TCP"].sport)
        dst_port = str(packet["TCP"].dport)
        proto = "TCP"
    elif packet.haslayer("UDP"):
        src_port = str(packet["UDP"].sport)
        dst_port = str(packet["UDP"].dport)
        proto = "UDP"
    elif packet.haslayer("ICMP"):
        proto = "ICMP"
    elif packet.haslayer("ARP"):
        proto = "ARP"
        if packet.haslayer("ARP"):
            src_ip = packet["ARP"].psrc
            dst_ip = packet["ARP"].pdst
    
    return (src_ip, dst_ip, src_port, dst_port, proto, length)

def format_bytes(bytes_count):
    """Format bytes into human-readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_count < 1024.0:
            return f"{bytes_count:.2f} {unit}"
        bytes_count /= 1024.0
    return f"{bytes_count:.2f} TB"

def get_packet_summary(packet):
    """Get detailed packet summary for display"""
    summary_lines = []
    summary_lines.append("=" * 60)
    summary_lines.append("PACKET DETAILS")
    summary_lines.append("=" * 60)
    
    # Ethernet layer
    if packet.haslayer("Ether"):
        summary_lines.append(f"Ethernet:")
        summary_lines.append(f"  Source MAC: {packet['Ether'].src}")
        summary_lines.append(f"  Dest MAC: {packet['Ether'].dst}")
    
    # IP layer
    if packet.haslayer("IP"):
        summary_lines.append(f"\nIP:")
        summary_lines.append(f"  Source: {packet['IP'].src}")
        summary_lines.append(f"  Destination: {packet['IP'].dst}")
        summary_lines.append(f"  TTL: {packet['IP'].ttl}")
    
    # TCP/UDP/ICMP layers
    if packet.haslayer("TCP"):
        summary_lines.append(f"\nTCP:")
        summary_lines.append(f"  Source Port: {packet['TCP'].sport}")
        summary_lines.append(f"  Dest Port: {packet['TCP'].dport}")
        summary_lines.append(f"  Flags: {packet['TCP'].flags}")
    elif packet.haslayer("UDP"):
        summary_lines.append(f"\nUDP:")
        summary_lines.append(f"  Source Port: {packet['UDP'].sport}")
        summary_lines.append(f"  Dest Port: {packet['UDP'].dport}")
    
    summary_lines.append("\n" + "=" * 60)
    return "\n".join(summary_lines)
