#!/usr/bin/env python3
"""
Statistics Frame - Display packet statistics
"""
import customtkinter as ctk

class StatsFrame(ctk.CTkFrame):
    def __init__(self, parent, capture_engine, controller):
        super().__init__(parent)
        self.capture_engine = capture_engine
        
        # Title
        title = ctk.CTkLabel(self, text="Packet Statistics", 
                            font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(pady=20, padx=20, anchor="w")
        
        # Stats container
        stats_container = ctk.CTkFrame(self)
        stats_container.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Create stat labels
        self.total_label = ctk.CTkLabel(stats_container, text="Total Packets: 0", 
                                       font=ctk.CTkFont(size=16))
        self.total_label.pack(pady=10, anchor="w", padx=20)
        
        self.tcp_label = ctk.CTkLabel(stats_container, text="TCP: 0")
        self.tcp_label.pack(pady=5, anchor="w", padx=20)
        
        self.udp_label = ctk.CTkLabel(stats_container, text="UDP: 0")
        self.udp_label.pack(pady=5, anchor="w", padx=20)
        
        self.icmp_label = ctk.CTkLabel(stats_container, text="ICMP: 0")
        self.icmp_label.pack(pady=5, anchor="w", padx=20)
        
        # Refresh button
        self.refresh_button = ctk.CTkButton(self, text="🔄 Refresh", 
                                           command=self.refresh_stats, width=120)
        self.refresh_button.pack(pady=20)
        
        # Auto-refresh
        self.auto_refresh_running = True
        self._auto_refresh()
    
    def refresh_stats(self):
        """Refresh statistics"""
        stats = self.capture_engine.get_real_time_stats()
        
        self.total_label.configure(text=f"Total Packets: {stats.get('total', 0):,}")
        self.tcp_label.configure(text=f"TCP: {stats.get('tcp', 0):,}")
        self.udp_label.configure(text=f"UDP: {stats.get('udp', 0):,}")
        self.icmp_label.configure(text=f"ICMP: {stats.get('icmp', 0):,}")
    
    def _auto_refresh(self):
        """Auto-refresh loop"""
        if self.auto_refresh_running:
            self.refresh_stats()
            self.after(2000, self._auto_refresh)
