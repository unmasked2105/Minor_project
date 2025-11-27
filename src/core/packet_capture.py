#!/usr/bin/env python3
"""
Core packet capture module using Scapy
"""
from scapy.all import sniff, wrpcap, IP, TCP, UDP
import threading, queue, time

class PacketCapture:
    def __init__(self):
        self.packet_queue = queue.Queue()
        self.capturing = False
        self.packets = []
        self.packet_count = 0
        
    def start_capture(self, interface=None, filter_str="", count=0):
        """Start packet capture with specified parameters"""
        if self.capturing:
            return False
            
        self.capturing = True
        self.packets.clear()
        
        def capture_loop():
            try:
                sniff(iface=interface, 
                     filter=filter_str,
                     prn=self._packet_handler,
                     count=count if count > 0 else 0,
                     stop_filter=lambda x: not self.capturing)
            except Exception as e:
                print(f"Capture error: {e}")
            finally:
                self.capturing = False
                
        self.capture_thread = threading.Thread(target=capture_loop)
        self.capture_thread.daemon = True
        self.capture_thread.start()
        return True
        
    def _packet_handler(self, packet):
        """Process captured packet"""
        self.packet_count += 1
        self.packets.append(packet)
        
        info = {
            'id': self.packet_count,
            'timestamp': time.time(),
            'size': len(packet),
            'summary': packet.summary()
        }
        
        if IP in packet:
            info['src_ip'] = packet[IP].src
            info['dst_ip'] = packet[IP].dst
            info['protocol'] = packet[IP].proto
            
        self.packet_queue.put(info)
        return info
        
    def export_pcap(self, filename):
        """Export packets to PCAP file"""
        if self.packets:
            wrpcap(filename, self.packets)
            return True
        return False
