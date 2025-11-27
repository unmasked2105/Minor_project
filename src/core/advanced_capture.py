#!/usr/bin/env python3
"""
Advanced packet capture with threading, performance optimization,
software filtering (protocol, port, host), application layer decoding,
and Week 7 update: adds capture start time tracking for advanced filters.
"""

from scapy.all import sniff, IP, TCP, UDP, ICMP, ARP, DNS, DNSQR, DNSRR, Raw
import threading, queue, logging, time, csv
from collections import defaultdict, Counter
import matplotlib.pyplot as plt


class AdvancedPacketCapture:
    def __init__(self, max_packets=10000):
        self.max_packets = max_packets
        self.packet_queue = queue.Queue(maxsize=1000)
        self.capturing = False
        self.packets = []
        self.packet_stats = defaultdict(int)
        self.sessions = {}              # flow → packets list
        self.top_hosts = Counter()      # host → bytes count
        self.lock = threading.Lock()
        self.bpf_filter = None

        # ── Week 6: performance tracking ─────────────────
        self.performance_log = []       # [(timestamp, total_pkts, total_bytes)]
        self.log_file = "performance_log.csv"
        self.last_log_time = time.time()

        # ── Week 7: capture timing support ───────────────
        self.start_time = None          # used by time-based filters

        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

    # ─────────────────────────────────────────────
    def start_capture(self, interface=None, bpf_filter=None, promisc=True):
        """Start advanced packet capture with optional software filter"""
        if self.capturing:
            return False

        self.capturing = True
        self.packets.clear()
        self.packet_stats.clear()
        self.sessions.clear()
        self.top_hosts.clear()
        self.bpf_filter = bpf_filter
        self.performance_log.clear()
        self.last_log_time = time.time()
        self.start_time = time.time()  # <-- Added for Week 7 filters

        self.processing_thread = threading.Thread(target=self._process_packets, daemon=True)
        self.processing_thread.start()

        self.capture_thread = threading.Thread(
            target=self._capture_loop, args=(interface, promisc), daemon=True
        )
        self.capture_thread.start()

        # ── Week 6: start background logger ──────────────
        self.logging_thread = threading.Thread(target=self._performance_logger, daemon=True)
        self.logging_thread.start()

        self.logger.info(f"✅ Started capture on {interface or 'default'} (filter={bpf_filter or 'None'})")
        return True

    # ─────────────────────────────────────────────
    def _capture_loop(self, interface, promisc):
        try:
            sniff(
                iface=interface,
                prn=self._packet_callback,
                promisc=promisc,
                store=False,
                stop_filter=lambda x: not self.capturing
            )
        except Exception as e:
            self.logger.error(f"Capture error: {e}")
        finally:
            self.capturing = False

    # ─────────────────────────────────────────────
    def _packet_callback(self, packet):
        try:
            # Apply software filter if specified
            if self.bpf_filter:
                filt = self.bpf_filter.lower()
                if filt == "tcp" and not packet.haslayer(TCP): return
                if filt == "udp" and not packet.haslayer(UDP): return
                if filt == "icmp" and not packet.haslayer(ICMP): return
                if filt == "arp" and not packet.haslayer(ARP): return
                if filt == "ip" and not packet.haslayer(IP): return

                # Port filter (e.g., port 80)
                if filt.startswith("port"):
                    try:
                        port = int(filt.split()[1])
                        if not ((packet.haslayer(TCP) and (packet[TCP].sport == port or packet[TCP].dport == port)) or
                                (packet.haslayer(UDP) and (packet[UDP].sport == port or packet[UDP].dport == port))):
                            return
                    except:
                        pass

                # Host filter (e.g., host 192.168.1.1)
                if filt.startswith("host"):
                    try:
                        host_ip = filt.split()[1]
                        if not (packet.haslayer(IP) and (packet[IP].src == host_ip or packet[IP].dst == host_ip)):
                            return
                    except:
                        pass

            if not self.packet_queue.full():
                self.packet_queue.put(packet, block=False)
        except queue.Full:
            self.logger.warning("⚠️ Packet queue full, dropping packet")

    # ─────────────────────────────────────────────
    def _process_packets(self):
        while self.capturing or not self.packet_queue.empty():
            try:
                packet = self.packet_queue.get(timeout=1.0)
                with self.lock:
                    if len(self.packets) >= self.max_packets:
                        self.packets.pop(0)
                    self.packets.append(packet)
                    self._update_stats(packet)
                    self._track_sessions(packet)
            except queue.Empty:
                continue

    # ─────────────────────────────────────────────
    def _update_stats(self, packet):
        self.packet_stats['total'] += 1
        self.packet_stats['bytes'] += len(packet)

        if packet.haslayer(IP):
            proto = packet[IP].proto
            self.packet_stats['ip'] += 1
            if proto == 6:
                self.packet_stats['tcp'] += 1
            elif proto == 17:
                self.packet_stats['udp'] += 1
            elif proto == 1:
                self.packet_stats['icmp'] += 1
            else:
                self.packet_stats['other'] += 1
        elif packet.haslayer(ARP):
            self.packet_stats['arp'] += 1
        else:
            self.packet_stats['other'] += 1

        # Track top talkers
        if packet.haslayer(IP):
            src = packet[IP].src
            self.top_hosts[src] += len(packet)

    # ─────────────────────────────────────────────
    def _track_sessions(self, packet):
        if packet.haslayer(IP) and packet.haslayer(TCP):
            flow = (packet[IP].src, packet[IP].dst, packet[TCP].sport, packet[TCP].dport, "TCP")
        elif packet.haslayer(IP) and packet.haslayer(UDP):
            flow = (packet[IP].src, packet[IP].dst, packet[UDP].sport, packet[UDP].dport, "UDP")
        else:
            return
        self.sessions.setdefault(flow, []).append(packet)

    # ─────────────────────────────────────────────
    def _performance_logger(self):
        """Background thread that logs packet/byte rate to CSV (every second)."""
        with open(self.log_file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp", "total_packets", "total_bytes"])
            last_total = 0
            last_bytes = 0
            last_time = time.time()

            while self.capturing:
                time.sleep(1)
                with self.lock:
                    total_pkts = self.packet_stats.get("total", 0)
                    total_bytes = self.packet_stats.get("bytes", 0)

                now = time.time()
                elapsed = now - last_time
                if elapsed > 0:
                    pkt_rate = (total_pkts - last_total) / elapsed
                    byte_rate = (total_bytes - last_bytes) / elapsed
                    self.performance_log.append((now, total_pkts, total_bytes, pkt_rate, byte_rate))
                    writer.writerow([now, total_pkts, total_bytes])
                    f.flush()

                last_total = total_pkts
                last_bytes = total_bytes
                last_time = now

    # ─────────────────────────────────────────────
    def get_real_time_stats(self):
        with self.lock:
            return dict(self.packet_stats)

    # ─────────────────────────────────────────────
    def export_to_pcap(self, filename="capture.pcap"):
        """Export captured packets to a PCAP file"""
        from scapy.all import wrpcap
        with self.lock:
            wrpcap(filename, self.packets)
        print(f"💾 Exported {len(self.packets)} packets to {filename}")

    # ─────────────────────────────────────────────
    def decode_protocol(self, packet):
        """Decode DNS, HTTP, and TLS application data if possible"""
        try:
            # ───── DNS ─────
            if packet.haslayer(DNS):
                dns = packet[DNS]
                if dns.qr == 0 and dns.qd:
                    return f"DNS Query: {dns[DNSQR].qname.decode(errors='ignore')}"
                elif dns.qr == 1 and dns.an:
                    answers = [dns[DNSRR][i].rdata for i in range(dns.ancount)]
                    return f"DNS Response: {answers}"

            # ───── HTTP ─────
            if packet.haslayer(TCP) and packet.haslayer(Raw):
                sport, dport = packet[TCP].sport, packet[TCP].dport
                payload = packet[Raw].load.decode(errors="ignore")
                if sport == 80 or dport == 80:
                    return f"HTTP Data:\n{payload}"

            # ───── HTTPS (TLS) ─────
            if packet.haslayer(TCP) and (packet[TCP].sport == 443 or packet[TCP].dport == 443):
                return "TLS/SSL Handshake or Encrypted Application Data"

        except Exception as e:
            return f"Decode error: {e}"

        return "No application data found."

    # ─────────────────────────────────────────────
    def get_performance_snapshot(self):
        """Return recent packet and byte rate stats for visualization."""
        if not self.performance_log:
            return []
        with self.lock:
            return list(self.performance_log[-30:])  # last 30 seconds window

    def show_protocol_distribution(self):
        """Display a pie chart of captured protocol distribution."""
        with self.lock:
            data = {
                "TCP": self.packet_stats.get("tcp", 0),
                "UDP": self.packet_stats.get("udp", 0),
                "ICMP": self.packet_stats.get("icmp", 0),
                "ARP": self.packet_stats.get("arp", 0),
                "Other": self.packet_stats.get("other", 0),
            }

        labels = [k for k, v in data.items() if v > 0]
        sizes = [v for v in data.values() if v > 0]

        if not sizes:
            print("⚠️ No protocol data available for graph.")
            return

        plt.figure(figsize=(6, 6))
        plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
        plt.title("Protocol Distribution")
        plt.show()

    def show_packet_rate_graph(self):
        """Plot live packet/byte rate based on performance log."""
        snapshot = self.get_performance_snapshot()
        if not snapshot:
            print("⚠️ No performance data available.")
            return

        timestamps = [time.strftime("%H:%M:%S", time.localtime(t[0])) for t in snapshot]
        pkt_rate = [t[3] for t in snapshot]
        byte_rate = [t[4] / 1024 for t in snapshot]  # KB/s

        plt.figure(figsize=(8, 5))
        plt.plot(timestamps, pkt_rate, label="Packets/s", marker='o')
        plt.plot(timestamps, byte_rate, label="KB/s", marker='s')
        plt.title("Traffic Performance Over Time")
        plt.xlabel("Time")
        plt.ylabel("Rate")
        plt.legend()
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

    def show_top_hosts_graph(self):
        """Display bar chart of top hosts by bytes sent."""
        with self.lock:
            if not self.top_hosts:
                print("⚠️ No host data available.")
                return
            hosts, bytes_used = zip(*self.top_hosts.most_common(10))

        plt.figure(figsize=(8, 5))
        plt.barh(hosts, bytes_used)
        plt.xlabel("Bytes Sent")
        plt.ylabel("Host IP")
        plt.title("Top 10 Talkers by Bytes Sent")
        plt.gca().invert_yaxis()
        plt.tight_layout()
        plt.show()
