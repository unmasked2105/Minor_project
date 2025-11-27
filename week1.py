#!/usr/bin/env python3
"""
Unified Wireshark Clone CLI (Week 7 with Advanced Filtering)
Adds dynamic multi-criteria filtering while preserving all Week 6 functionality.
"""
import sys, time
sys.path.append('src')

from core.advanced_capture import AdvancedPacketCapture
from core.packet_filter_advanced import AdvancedFilter   
# <-- NEW import


class WiresharkCLI:
    def __init__(self):
        # one shared advanced capture engine
        self.capture = AdvancedPacketCapture()
        self.capture_start_time = time.time()  # used for time-window filtering
        
    def run(self):
        print("=== WIRESHARK CLONE - WEEK 7 ===")
        print("Commands: start [sec] [filter=...] | stop | list | stats | export [file] | search <keyword>")
        print("          sessions | session <id> | decode <pkt_no> | showpkt <pkt_no> | top hosts | graph [type]")
        print("          filter [criteria] | help | quit")
        
        while True:
            try:
                cmd = input("\nwireshark> ").strip().split()
                if not cmd:
                    continue
                    
                # stop capture
                if cmd[0] == "stop":
                    self.capture.capturing = False
                    print("Capture stopped")
                    
                # list captured packets
                elif cmd[0] == "list":
                    packets = self.capture.packets
                    if not packets:
                        print("No packets captured yet")
                        continue
                    
                    print(f"\n  Captured {len(packets)} packets (showing first 20):\n")
                    print(f"{'No.':<5}{'Source IP':<18}{'Dest IP':<18}{'Src Port':<10}{'Dst Port':<10}{'Proto':<8}{'Length':<8}")
                    print("-" * 85)

                    for i, pkt in enumerate(packets[:20], start=1):
                        src_ip, dst_ip, src_port, dst_port, proto, length = "-", "-", "-", "-", "-", len(pkt)

                        if pkt.haslayer("IP"):
                            src_ip = pkt["IP"].src
                            dst_ip = pkt["IP"].dst

                        if pkt.haslayer("TCP"):
                            src_port = pkt["TCP"].sport
                            dst_port = pkt["TCP"].dport
                            proto = "TCP"
                        elif pkt.haslayer("UDP"):
                            src_port = pkt["UDP"].sport
                            dst_port = pkt["UDP"].dport
                            proto = "UDP"
                        elif pkt.haslayer("ICMP"):
                            proto = "ICMP"
                        elif pkt.haslayer("ARP"):
                            proto = "ARP"

                        print(f"{i:<5}{src_ip:<18}{dst_ip:<18}{str(src_port):<10}{str(dst_port):<10}{proto:<8}{length:<8}")

                    if len(packets) > 20:
                        print(f"... and {len(packets)-20} more")

                # statistics
                elif cmd[0] == "stats":
                    stats = self.capture.get_real_time_stats()
                    print("\nStatistics Summary:")
                    print(f"Total packets : {stats.get('total',0)}")
                    print(f"Total bytes   : {stats.get('bytes',0)}")
                    print(f"TCP packets   : {stats.get('tcp',0)}")
                    print(f"UDP packets   : {stats.get('udp',0)}")
                    print(f"ICMP packets  : {stats.get('icmp',0)}")
                    print(f"ARP packets   : {stats.get('arp',0)}")
                    print(f"IP packets    : {stats.get('ip',0)}")
                    print(f"Other packets : {stats.get('other',0)}")
                    
                # export packets to PCAP
                elif cmd[0] == "export":
                    filename = cmd[1] if len(cmd) > 1 else "capture.pcap"
                    self.capture.export_to_pcap(filename)
                    
                # start capture with optional filter + duration
                elif cmd[0] == "start":
                    duration = int(cmd[1]) if len(cmd) > 1 and cmd[1].isdigit() else 10
                    bpf_filter = None
                    for arg in cmd:
                        if arg.startswith("filter="):
                            bpf_filter = arg.split("=",1)[1]

                    print(f"Starting {duration}-second capture (filter={bpf_filter or 'None'})...")
                    start_time = time.time()
                    self.capture.start_capture(bpf_filter=bpf_filter)
                    self.capture.pps_log = []  # store packets per second log
                    self.capture_start_time = start_time
                    
                    try:
                        while time.time() - start_time < duration:
                            time.sleep(1)
                            stats = self.capture.get_real_time_stats()
                            elapsed = time.time() - start_time
                            pps = stats.get('total',0) / elapsed if elapsed>0 else 0
                            bps = stats.get('bytes',0) / elapsed if elapsed>0 else 0
                            self.capture.pps_log.append((elapsed, pps))
                            print(f"\r    {elapsed:.1f}s | {stats.get('total',0)} pkts | {pps:.1f} pps | {bps:.0f} B/s", end='', flush=True)
                    except KeyboardInterrupt:
                        print("\n   Capture stopped early")
                    
                    self.capture.capturing = False
                    final = self.capture.get_real_time_stats()
                    total_time = time.time() - start_time
                    print(f"\n\n  PERFORMANCE RESULTS:")
                    print(f"Duration: {total_time:.2f} seconds")
                    print(f"Total packets: {final.get('total',0)}")
                    print(f"TCP: {final.get('tcp',0)}, UDP: {final.get('udp',0)}, ICMP: {final.get('icmp',0)}")
                    
                # search captured packets
                elif cmd[0] == "search":
                    if len(cmd) < 2:
                        print("Usage: search <keyword>")
                        continue
                    keyword = cmd[1].lower()
                    found_packets = []
                    try:
                        port_num = int(keyword)
                    except ValueError:
                        port_num = None
                    for i, pkt in enumerate(self.capture.packets, start=1):
                        match = False
                        src_ip, dst_ip, src_port, dst_port, proto, length = "-", "-", "-", "-", "-", len(pkt)
                        if pkt.haslayer("IP"):
                            src_ip = pkt["IP"].src
                            dst_ip = pkt["IP"].dst
                        if pkt.haslayer("TCP"):
                            src_port = pkt["TCP"].sport
                            dst_port = pkt["TCP"].dport
                            proto = "TCP"
                        elif pkt.haslayer("UDP"):
                            src_port = pkt["UDP"].sport
                            dst_port = pkt["UDP"].dport
                            proto = "UDP"
                        elif pkt.haslayer("ICMP"):
                            proto = "ICMP"
                        elif pkt.haslayer("ARP"):
                            proto = "ARP"

                        if keyword == src_ip.lower() or keyword == dst_ip.lower():
                            match = True
                        elif port_num is not None and (src_port == port_num or dst_port == port_num):
                            match = True
                        elif keyword in ["tcp","udp","icmp","arp"] and keyword == proto.lower():
                            match = True
                        elif keyword in str(pkt).lower():
                            match = True
                        if match:
                            found_packets.append((i, src_ip, dst_ip, src_port, dst_port, proto, length))
                    if found_packets:
                        print(f"\nFound {len(found_packets)} matching packets:\n")
                        print(f"{'No.':<5}{'Source IP':<18}{'Dest IP':<18}{'Src Port':<10}{'Dst Port':<10}{'Proto':<8}{'Length':<8}")
                        print("-" * 85)
                        for entry in found_packets[:20]:
                            print(f"{entry[0]:<5}{entry[1]:<18}{entry[2]:<18}{str(entry[3]):<10}{str(entry[4]):<10}{entry[5]:<8}{entry[6]:<8}")
                        if len(found_packets) > 20:
                            print(f"... and {len(found_packets)-20} more")
                    else:
                        print("No matching packets found.")

                # Week 5 additions
                elif cmd[0] == "sessions":
                    if not self.capture.sessions:
                        print("No active sessions.")
                    else:
                        print(f"\nActive Sessions ({len(self.capture.sessions)}):")
                        for i, (flow, pkts) in enumerate(self.capture.sessions.items(), start=1):
                            src, dst, sport, dport, proto = flow
                            print(f"[{i}] {src}:{sport} -> {dst}:{dport} ({proto}) | {len(pkts)} packets")

                elif cmd[0] == "session":
                    if len(cmd) < 2:
                        print("Usage: session <id>")
                    else:
                        idx = int(cmd[1]) - 1
                        flows = list(self.capture.sessions.items())
                        if 0 <= idx < len(flows):
                            flow, pkts = flows[idx]
                            print(f"Session {flow}: {len(pkts)} packets")
                            for i, p in enumerate(pkts[:10], start=1):
                                print(f"   {i}. {p.summary()}")
                        else:
                            print("Invalid session ID")

                elif cmd[0] == "decode":
                    if len(cmd) < 2:
                        print("Usage: decode <pkt_no>")
                    else:
                        pkt_id = int(cmd[1]) - 1
                        if 0 <= pkt_id < len(self.capture.packets):
                            pkt = self.capture.packets[pkt_id]
                            decoded = self.capture.decode_protocol(pkt)
                            print(decoded if decoded else "No application data found.")
                        else:
                            print("Invalid packet number")

                elif cmd[0] == "showpkt":
                    if len(cmd) < 2:
                        print("Usage: showpkt <pkt_no>")
                    else:
                        pkt_id = int(cmd[1]) - 1
                        if 0 <= pkt_id < len(self.capture.packets):
                            self.capture.packets[pkt_id].show()
                        else:
                            print("Invalid packet number")

                elif cmd[0] == "top" and len(cmd) > 1 and cmd[1] == "hosts":
                    print("\nTop Talkers (by bytes):")
                    for host, b in self.capture.top_hosts.most_common(10):
                        print(f"{host:<20} {b} bytes")

                # ──────────────── WEEK 6: GRAPH COMMANDS ────────────────
                elif cmd[0] == "graph":
                    if len(cmd) < 2:
                        print("Usage: graph [protocols|traffic|hosts]")
                        continue
                    gtype = cmd[1].lower()
                    if gtype == "protocols":
                        self.capture.show_protocol_distribution()
                    elif gtype == "traffic":
                        self.capture.show_packet_rate_graph()
                    elif gtype == "hosts":
                        self.capture.show_top_hosts_graph()
                    else:
                        print("Invalid graph type. Use: graph protocols | graph traffic | graph hosts")

                # ──────────────── WEEK 7: ADVANCED FILTER COMMAND ────────────────
                elif cmd[0] == "filter":
                    if len(cmd) < 2:
                        print("Usage examples:")
                        print("  filter proto tcp")
                        print("  filter src 192.168.1.10 dst 8.8.8.8")
                        print("  filter sport 80 dport 443")
                        print("  filter time 10 20")
                        print("  filter export filtered.pcap")
                        continue

                    af = AdvancedFilter(self.capture.packets, self.capture_start_time)

                    # export filtered packets
                    if cmd[1] == "export":
                        fname = cmd[2] if len(cmd) > 2 else "filtered_output.pcap"
                        af.export_filtered(fname, self.capture.packets)
                        continue

                    # parse criteria
                    criteria = {}
                    i = 1
                    while i < len(cmd):
                        if cmd[i] in ["proto", "src", "dst", "sport", "dport"]:
                            criteria[cmd[i]] = cmd[i+1]
                            i += 2
                        elif cmd[i] == "time":
                            criteria["tmin"] = float(cmd[i+1])
                            criteria["tmax"] = float(cmd[i+2])
                            i += 3
                        else:
                            i += 1

                    filtered = af.apply(**criteria)
                    print(f"\nFiltered packets: {len(filtered)}")
                    for j, p in enumerate(filtered[:20], start=1):
                        proto = "TCP" if p.haslayer("TCP") else "UDP" if p.haslayer("UDP") else "ICMP" if p.haslayer("ICMP") else "OTHER"
                        src = p["IP"].src if p.haslayer("IP") else "-"
                        dst = p["IP"].dst if p.haslayer("IP") else "-"
                        print(f"{j:>3}. {src} -> {dst} ({proto}, {len(p)} bytes)")
                    if len(filtered) > 20:
                        print(f"... and {len(filtered)-20} more")

                # help
                elif cmd[0] == "help":
                    print("Commands: start [sec] [filter=...] | stop | list | stats | export [file] | search <keyword>")
                    print("          sessions | session <id> | decode <pkt_no> | showpkt <pkt_no> | top hosts")
                    print("          graph [protocols|traffic|hosts] | filter [criteria] | help | quit")

                # quit
                elif cmd[0] == "quit":
                    self.capture.capturing = False
                    print("Goodbye!")
                    break
                
                else:
                    print("Unknown command. Type 'help' to see all commands.")
                    
            except Exception as e:
                print(f"Error: {e}")


if __name__ == "__main__":
    cli = WiresharkCLI()
    cli.run()




