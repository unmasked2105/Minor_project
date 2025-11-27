#!/usr/bin/env python3
"""
PERFECT ALIGNMENT - Packet List Frame
- Header on line 1
- Separator on line 2  
- First packet starts on line 3 (NEW ROW)
- Increased display limit to 2000 packets
- Correct packet numbering
COMPLETE CODE - REPLACE YOUR ENTIRE packetlist_frame.py WITH THIS
"""
import customtkinter as ctk
from tkinter import messagebox
import sys
sys.path.append('src')


class PacketListFrame(ctk.CTkFrame):
    def __init__(self, parent, capture_engine, controller):
        super().__init__(parent)
        self.capture_engine = capture_engine
        self.controller = controller
        self.current_packets = []
        self.packet_numbers = []  # Store actual packet numbers
        self.filtered_indices = None
        self.last_packet_count = 0
        self.selected_packet_index = None  # Index in displayed list
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        # Title and search bar
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.grid(row=0, column=0, pady=10, padx=20, sticky="ew")
        
        title = ctk.CTkLabel(top_frame, text="Captured Packets", 
                            font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(side="left", padx=(0, 20))
        
        # Search
        search_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        search_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(search_frame, text="Search:").pack(side="left", padx=(0, 5))
        self.search_entry = ctk.CTkEntry(search_frame, width=300, 
                                        placeholder_text="IP, port, protocol, or keyword...")
        self.search_entry.pack(side="left", padx=5)
        
        self.search_button = ctk.CTkButton(search_frame, text="🔍 Search", 
                                          command=self.search_packets, width=100)
        self.search_button.pack(side="left", padx=5)
        
        # Show All button (initially hidden)
        self.show_all_button = ctk.CTkButton(search_frame, text="📋 Show All Packets", 
                                            command=self.show_all_packets, width=140,
                                            fg_color="#FF9800", hover_color="#F57C00")
        # Don't pack it yet - will show after search
        
        self.clear_search_button = ctk.CTkButton(search_frame, text="Clear", 
                                                command=self.clear_search, width=80)
        self.clear_search_button.pack(side="left")
        
        # Stats bar
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.grid(row=1, column=0, pady=5, padx=20, sticky="ew")
        
        self.packet_count_label = ctk.CTkLabel(stats_frame, 
                                              text="Total Packets: 0 | Displaying: 0",
                                              font=ctk.CTkFont(size=14))
        self.packet_count_label.pack(side="left", padx=(0, 20))
        
        self.refresh_button = ctk.CTkButton(stats_frame, text="🔄 Refresh", 
                                           command=self.manual_refresh, width=100,
                                           fg_color="#4CAF50", hover_color="#45a049",
                                           font=ctk.CTkFont(size=13, weight="bold"))
        self.refresh_button.pack(side="left", padx=5)
        
        self.auto_refresh_var = ctk.BooleanVar(value=True)
        self.auto_refresh_checkbox = ctk.CTkCheckBox(stats_frame, text="Live Capture", 
                                                    variable=self.auto_refresh_var,
                                                    command=self.toggle_auto_refresh,
                                                    font=ctk.CTkFont(size=13, weight="bold"))
        self.auto_refresh_checkbox.pack(side="left", padx=10)
        
        self.clear_button = ctk.CTkButton(stats_frame, text="Clear All", 
                                         command=self.clear_packets, width=100,
                                         fg_color="#f44336", hover_color="#da190b")
        self.clear_button.pack(side="left", padx=5)
        
        # Filter status label (shows what filter is active)
        self.filter_status_label = ctk.CTkLabel(stats_frame, text="",
                                               font=ctk.CTkFont(size=12, weight="bold"),
                                               text_color="#FF9800")
        self.filter_status_label.pack(side="left", padx=10)
        
        # Last update time
        self.update_label = ctk.CTkLabel(stats_frame, text="Last update: --:--:--",
                                        font=ctk.CTkFont(size=11), text_color="gray")
        self.update_label.pack(side="left", padx=10)
        
        # Professional packet display with MONOSPACE FONT
        self.packet_textbox = ctk.CTkTextbox(
            self, 
            font=ctk.CTkFont(family="Courier New", size=12),
            fg_color="#1a1a1a",
            text_color="#ffffff",
            wrap="none"  # No wrapping
        )
        self.packet_textbox.grid(row=2, column=0, pady=10, padx=20, sticky="nsew")
        
        # Bind click event to textbox for row selection
        self.packet_textbox.bind("<Button-1>", self.on_packet_click)
        
        # Configure text tags for colored output
        self.packet_textbox.tag_config("header", foreground="#00d4ff")
        self.packet_textbox.tag_config("tcp", foreground="#4CAF50")
        self.packet_textbox.tag_config("udp", foreground="#2196F3")
        self.packet_textbox.tag_config("icmp", foreground="#FF9800")
        self.packet_textbox.tag_config("arp", foreground="#9C27B0")
        self.packet_textbox.tag_config("other", foreground="#757575")
        self.packet_textbox.tag_config("selected", background="#3b3b3b", foreground="#ffffff")
        
        # Insert beautiful header
        self._insert_header()
        
        # Buttons
        button_frame = ctk.CTkFrame(self, fg_color="transparent")
        button_frame.grid(row=3, column=0, pady=10, padx=20, sticky="ew")
        
        self.view_details_button = ctk.CTkButton(button_frame, text="📋 View Details", 
                                                command=self.view_selected_packet, width=140)
        self.view_details_button.pack(side="left", padx=5)
        
        self.export_button = ctk.CTkButton(button_frame, text="💾 Export Visible", 
                                          command=self.export_visible, width=140)
        self.export_button.pack(side="left", padx=5)
        
        # Status label - shows which packet is selected
        self.status_label = ctk.CTkLabel(button_frame, text="Click on a packet to select it",
                                        font=ctk.CTkFont(size=11), text_color="gray")
        self.status_label.pack(side="left", padx=20)
        
        self.selected_row = None
        self.auto_refresh_running = True
        
        print("[PacketListFrame] Initialized - Display limit: 2000 packets")
        
        # Start live capture mode
        self._auto_refresh_loop()
    
    def on_packet_click(self, event):
        """Handle click on packet textbox to select a row"""
        # Get the line number that was clicked
        index = self.packet_textbox.index(f"@{event.x},{event.y}")
        line_num = int(index.split('.')[0])
        
        # Line 1 = header, Line 2 = separator, Line 3+ = packets
        if line_num > 2:
            packet_row = line_num - 3  # Index in displayed list
            
            if packet_row < len(self.current_packets):
                self.selected_packet_index = packet_row
                
                # Get the ACTUAL packet number
                actual_packet_num = self.packet_numbers[packet_row]
                
                # Highlight the selected line
                self._highlight_selected_line(line_num)
                
                # Update status with ACTUAL packet number
                self.status_label.configure(
                    text=f"Selected: Packet #{actual_packet_num} (Click 'View Details' to see full info)",
                    text_color="#2196F3"
                )
                
                print(f"[PacketListFrame] Selected packet #{actual_packet_num} (display row {packet_row})")
    
    def _highlight_selected_line(self, line_num):
        """Highlight the selected line"""
        # Remove previous selection
        self.packet_textbox.tag_remove("selected", "1.0", "end")
        
        # Add selection to clicked line
        start = f"{line_num}.0"
        end = f"{line_num}.end"
        self.packet_textbox.tag_add("selected", start, end)
    
    def _insert_header(self):
        """Insert beautifully formatted header - FIXED: Packets start on NEW LINE"""
        self.packet_textbox.configure(state="normal")
        
        # Clear any existing content first
        self.packet_textbox.delete("1.0", "end")
        
        # Column headers with perfect alignment
        header_line = (
            f"{'No.':<8}"
            f"{'Source IP':<18}"
            f"{'Dest IP':<18}"
            f"{'Src Port':<12}"
            f"{'Dst Port':<12}"
            f"{'Protocol':<12}"
            f"{'Length':<10}"
        )
        
        # Separator line
        separator_line = "─" * 100
        
        # CRITICAL FIX: Insert with proper line endings
        # Line 1: Header
        self.packet_textbox.insert("1.0", header_line + "\n", "header")
        # Line 2: Separator  
        self.packet_textbox.insert("2.0", separator_line + "\n", "header")
        # Line 3+ will be for packets (starts AFTER separator)
        
        self.packet_textbox.configure(state="disabled")
        
        # Scroll to top to ensure header is visible
        self.packet_textbox.see("1.0")
    
    def manual_refresh(self):
        """Manual refresh triggered by button"""
        print("\n[PacketListFrame] Manual refresh")
        self.refresh_packets()
        
    def refresh_packets(self):
        """Refresh packet list - PACKETS START FROM LINE 3"""
        try:
            # Get packets
            try:
                with self.capture_engine.lock:
                    all_packets = list(self.capture_engine.packets)
            except:
                all_packets = list(self.capture_engine.packets)
            
            total_count = len(all_packets)
            
            # Only update if packet count changed
            if total_count == self.last_packet_count and total_count > 0:
                return
            
            print(f"[PacketListFrame] Updating: {total_count} packets")
            
            # Handle no packets case
            if total_count == 0:
                self.packet_textbox.configure(state="normal")
                # Delete only packet data (line 3 onwards), keep header and separator
                self.packet_textbox.delete("3.0", "end")
                self.packet_textbox.configure(state="disabled")
                self.packet_count_label.configure(text="Total Packets: 0 | Displaying: 0")
                self.status_label.configure(text="Waiting for packets...", text_color="orange")
                self.current_packets = []
                self.packet_numbers = []
                self.packet_textbox.see("1.0")
                return
            
            self.last_packet_count = total_count
            
            # Apply filter if active
            if self.filtered_indices is not None:
                display_packets = [all_packets[i] for i in self.filtered_indices if i < len(all_packets)]
                actual_indices = [i + 1 for i in self.filtered_indices if i < len(all_packets)]
            else:
                display_packets = all_packets
                actual_indices = list(range(1, len(all_packets) + 1))
            
            # INCREASED LIMIT: Show last 2000 packets
            start_index = max(0, len(display_packets) - 2000)
            packets_to_show = display_packets[start_index:]
            numbers_to_show = actual_indices[start_index:]
            
            # Format packet data with colors
            self.packet_textbox.configure(state="normal")
            # Delete only packet data (line 3 onwards), keep header (lines 1-2)
            self.packet_textbox.delete("3.0", "end")
            
            # CRITICAL FIX: Insert packets starting from line 3 (AFTER separator)
            for actual_num, pkt in zip(numbers_to_show, packets_to_show):
                try:
                    src_ip, dst_ip, src_port, dst_port, proto, length = self._format_packet(pkt)
                    
                    # Format line with ACTUAL packet number
                    line = (
                        f"{actual_num:<8}"      # No.
                        f"{src_ip:<18}"         # Source IP
                        f"{dst_ip:<18}"         # Dest IP
                        f"{src_port:<12}"       # Src Port
                        f"{dst_port:<12}"       # Dst Port
                        f"{proto:<12}"          # Protocol
                        f"{length:<10}"         # Length
                        "\n"                     # Newline at end
                    )
                    
                    # Insert with color based on protocol
                    tag = proto.lower() if proto.lower() in ["tcp", "udp", "icmp", "arp"] else "other"
                    # Insert at end (will be after header and separator)
                    self.packet_textbox.insert("end", line, tag)
                    
                except Exception as e:
                    print(f"[PacketListFrame] Error formatting packet {actual_num}: {e}")
                    continue
            
            self.packet_textbox.configure(state="disabled")
            
            # Scroll to TOP to keep header visible
            self.packet_textbox.see("1.0")
            
            print(f"[PacketListFrame] ✅ Updated with {len(packets_to_show)} rows")
            
            # Update stats
            displaying = len(packets_to_show)
            filtered_msg = f" (Filtered)" if self.filtered_indices is not None else ""
            self.packet_count_label.configure(
                text=f"Total Packets: {total_count} | Displaying: {displaying}{filtered_msg}"
            )
            
            # Update timestamp
            import time
            current_time = time.strftime("%H:%M:%S")
            self.update_label.configure(text=f"Last update: {current_time}")
            
            # Store packets and their actual numbers
            self.current_packets = packets_to_show
            self.packet_numbers = numbers_to_show
            
            # Update status message
            if self.filtered_indices is not None:
                self.status_label.configure(
                    text=f"🔍 Filtered: Showing {displaying}/{total_count} packets (Click to select)",
                    text_color="#FF9800"
                )
            else:
                self.status_label.configure(
                    text=f"✅ Showing packets #{numbers_to_show[0]}-#{numbers_to_show[-1]} (Click to select)",
                    text_color="#4CAF50"
                )
            
        except Exception as e:
            print(f"[PacketListFrame] ERROR: {e}")
            import traceback
            traceback.print_exc()
            self.status_label.configure(text=f"Error: {str(e)}", text_color="red")
    
    def _format_packet(self, packet):
        """Extract packet information for display"""
        src_ip = dst_ip = src_port = dst_port = proto = "-"
        length = len(packet)
        
        try:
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
        except Exception as e:
            print(f"[PacketListFrame] Error parsing packet: {e}")
        
        return (src_ip, dst_ip, src_port, dst_port, proto, length)
    
    def search_packets(self):
        """Search packets for keyword"""
        keyword = self.search_entry.get().strip().lower()
        if not keyword:
            messagebox.showwarning("Empty Search", "Please enter a search term")
            return
        
        try:
            with self.capture_engine.lock:
                packets = list(self.capture_engine.packets)
        except:
            packets = list(self.capture_engine.packets)
        
        if not packets:
            messagebox.showinfo("No Packets", "No packets to search")
            return
        
        matching_indices = []
        port_num = None
        try:
            port_num = int(keyword)
        except ValueError:
            pass
        
        for i, pkt in enumerate(packets):
            match = False
            src_ip, dst_ip, src_port, dst_port, proto, _ = self._format_packet(pkt)
            
            if keyword in src_ip.lower() or keyword in dst_ip.lower():
                match = True
            elif port_num and (src_port == str(port_num) or dst_port == str(port_num)):
                match = True
            elif keyword in proto.lower():
                match = True
            elif keyword in str(pkt).lower():
                match = True
            
            if match:
                matching_indices.append(i)
        
        self.filtered_indices = matching_indices if matching_indices else []
        self.last_packet_count = -1
        self.refresh_packets()
        
        # Show the "Show All Packets" button
        self.show_all_button.pack(side="left", padx=5)
        
        # Update filter status label
        if matching_indices:
            self.filter_status_label.configure(text=f"🔍 Filter: '{keyword}'")
            messagebox.showinfo("Search Results", 
                              f"Found {len(matching_indices)} matching packets\n\n"
                              f"Click 'Show All Packets' button to return to full list")
        else:
            self.filter_status_label.configure(text="⚠️ No matches")
            messagebox.showinfo("Search Results", "No matching packets found")
    
    def show_all_packets(self):
        """Show all packets - remove filter"""
        self.filtered_indices = None
        self.search_entry.delete(0, 'end')
        self.last_packet_count = -1
        self.refresh_packets()
        
        # Hide the "Show All Packets" button
        self.show_all_button.pack_forget()
        
        # Clear filter status
        self.filter_status_label.configure(text="")
        
        self.status_label.configure(text="✅ Showing all packets", text_color="#4CAF50")
        print("[PacketListFrame] Filter cleared - showing all packets")
    
    def clear_search(self):
        """Clear search filter"""
        self.search_entry.delete(0, 'end')
        self.filtered_indices = None
        self.last_packet_count = -1
        self.refresh_packets()
        
        # Hide the "Show All Packets" button
        self.show_all_button.pack_forget()
        
        # Clear filter status
        self.filter_status_label.configure(text="")
        
        self.status_label.configure(text="Search cleared", text_color="gray")
    
    def clear_packets(self):
        """Clear all packets"""
        self.capture_engine.packets.clear()
        self.last_packet_count = 0
        self.selected_packet_index = None
        self.filtered_indices = None
        self.packet_textbox.configure(state="normal")
        # Delete only packet data, keep header
        self.packet_textbox.delete("3.0", "end")
        self.packet_textbox.configure(state="disabled")
        self.packet_count_label.configure(text="Total Packets: 0 | Displaying: 0")
        self.status_label.configure(text="All packets cleared", text_color="orange")
        self.current_packets = []
        self.packet_numbers = []
        
        # Hide the "Show All Packets" button
        self.show_all_button.pack_forget()
        
        # Clear filter status
        self.filter_status_label.configure(text="")
        
        # Keep header at top
        self.packet_textbox.see("1.0")
    
    def view_selected_packet(self):
        """View detailed information of the SELECTED packet"""
        if not self.current_packets:
            messagebox.showwarning("No Packets", "No packets to view")
            return
        
        # Check if a packet is selected
        if self.selected_packet_index is None:
            messagebox.showinfo("No Selection", 
                              "Please click on a packet row to select it first!\n\n"
                              "You can click any packet in the list to select it.")
            return
        
        # Make sure index is valid
        if self.selected_packet_index >= len(self.current_packets):
            messagebox.showerror("Error", "Selected packet is no longer available")
            self.selected_packet_index = None
            return
        
        # Get the ACTUAL packet number
        actual_packet_num = self.packet_numbers[self.selected_packet_index]
        
        # Get the selected packet
        packet = self.current_packets[self.selected_packet_index]
        details = self._get_packet_details(packet)
        
        # Create popup window with ACTUAL packet number
        detail_window = ctk.CTkToplevel(self)
        detail_window.title(f"Packet #{actual_packet_num} Details")
        detail_window.geometry("800x650")
        
        # Header in popup showing ACTUAL packet number
        header_label = ctk.CTkLabel(detail_window, 
                                    text=f"📦 Packet #{actual_packet_num} Analysis",
                                    font=ctk.CTkFont(size=20, weight="bold"))
        header_label.pack(pady=15)
        
        text_widget = ctk.CTkTextbox(detail_window, 
                                    font=ctk.CTkFont(family="Courier New", size=12),
                                    fg_color="#1a1a1a")
        text_widget.pack(fill="both", expand=True, padx=20, pady=10)
        text_widget.insert("1.0", details)
        text_widget.configure(state="disabled")
        
        close_btn = ctk.CTkButton(detail_window, text="✖ Close", 
                                 command=detail_window.destroy,
                                 width=120, height=35)
        close_btn.pack(pady=15)
    
    def _get_packet_details(self, packet):
        """Get detailed packet information"""
        lines = []
        lines.append("═" * 75)
        lines.append("                       PACKET DETAILS")
        lines.append("═" * 75)
        
        if packet.haslayer("Ether"):
            lines.append("\n┌─ Ethernet Layer")
            lines.append(f"│  Source MAC:      {packet['Ether'].src}")
            lines.append(f"│  Dest MAC:        {packet['Ether'].dst}")
            lines.append(f"│  Type:            {packet['Ether'].type}")
            lines.append("└─")
        
        if packet.haslayer("IP"):
            lines.append("\n┌─ IP Layer")
            lines.append(f"│  Version:         {packet['IP'].version}")
            lines.append(f"│  Source IP:       {packet['IP'].src}")
            lines.append(f"│  Dest IP:         {packet['IP'].dst}")
            lines.append(f"│  TTL:             {packet['IP'].ttl}")
            lines.append(f"│  Protocol:        {packet['IP'].proto}")
            lines.append(f"│  Length:          {packet['IP'].len} bytes")
            lines.append("└─")
        
        if packet.haslayer("TCP"):
            lines.append("\n┌─ TCP Layer")
            lines.append(f"│  Source Port:     {packet['TCP'].sport}")
            lines.append(f"│  Dest Port:       {packet['TCP'].dport}")
            lines.append(f"│  Sequence:        {packet['TCP'].seq}")
            lines.append(f"│  Acknowledgment:  {packet['TCP'].ack}")
            lines.append(f"│  Flags:           {packet['TCP'].flags}")
            lines.append(f"│  Window:          {packet['TCP'].window}")
            lines.append("└─")
        
        elif packet.haslayer("UDP"):
            lines.append("\n┌─ UDP Layer")
            lines.append(f"│  Source Port:     {packet['UDP'].sport}")
            lines.append(f"│  Dest Port:       {packet['UDP'].dport}")
            lines.append(f"│  Length:          {packet['UDP'].len} bytes")
            lines.append("└─")
        
        elif packet.haslayer("ICMP"):
            lines.append("\n┌─ ICMP Layer")
            lines.append(f"│  Type:            {packet['ICMP'].type}")
            lines.append(f"│  Code:            {packet['ICMP'].code}")
            lines.append("└─")
        
        elif packet.haslayer("ARP"):
            lines.append("\n┌─ ARP Layer")
            lines.append(f"│  Operation:       {packet['ARP'].op}")
            lines.append(f"│  Source MAC:      {packet['ARP'].hwsrc}")
            lines.append(f"│  Source IP:       {packet['ARP'].psrc}")
            lines.append(f"│  Dest MAC:        {packet['ARP'].hwdst}")
            lines.append(f"│  Dest IP:         {packet['ARP'].pdst}")
            lines.append("└─")
        
        if packet.haslayer("Raw"):
            raw_data = bytes(packet["Raw"].load)[:100]
            lines.append("\n┌─ Raw Data (first 100 bytes)")
            lines.append(f"│  {raw_data.hex()}")
            lines.append("└─")
        
        lines.append("\n" + "═" * 75)
        return "\n".join(lines)
    
    def export_visible(self):
        """Export visible packets to PCAP"""
        if not self.current_packets:
            messagebox.showwarning("No Packets", "No packets to export")
            return
        
        from scapy.all import wrpcap
        import time
        filename = f"exported_packets_{int(time.time())}.pcap"
        try:
            wrpcap(filename, self.current_packets)
            messagebox.showinfo("Export Success", 
                              f"✅ Exported {len(self.current_packets)} packets to:\n{filename}")
            self.status_label.configure(text=f"Exported to {filename}", text_color="#4CAF50")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export: {e}")
    
    def toggle_auto_refresh(self):
        """Toggle auto-refresh mode"""
        self.auto_refresh_running = self.auto_refresh_var.get()
        if self.auto_refresh_running:
            print("[PacketListFrame] Auto-refresh ENABLED")
            self.status_label.configure(text="Live capture enabled", text_color="#4CAF50")
            self._auto_refresh_loop()
        else:
            print("[PacketListFrame] Auto-refresh DISABLED")
            self.status_label.configure(text="Live capture disabled", text_color="orange")
    
    def _auto_refresh_loop(self):
        """Auto-refresh loop for live capture"""
        if self.auto_refresh_running:
            self.refresh_packets()
            self.after(2000, self._auto_refresh_loop)