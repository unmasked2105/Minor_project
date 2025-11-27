#!/usr/bin/env python3
"""
Capture Frame - Packet Capture Controls
COMPLETE VERSION - COPY THIS ENTIRE FILE
"""
import customtkinter as ctk
import threading
import time
from tkinter import messagebox

class CaptureFrame(ctk.CTkFrame):
    def __init__(self, parent, capture_engine, controller):
        super().__init__(parent)
        self.capture_engine = capture_engine
        self.controller = controller
        self.capture_thread = None
        self.is_capturing = False
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        # Title
        title = ctk.CTkLabel(self, text="Packet Capture Control", 
                            font=ctk.CTkFont(size=24, weight="bold"))
        title.grid(row=0, column=0, columnspan=2, pady=20, padx=20, sticky="w")
        
        # ===== CAPTURE SETTINGS =====
        settings_frame = ctk.CTkFrame(self)
        settings_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        
        ctk.CTkLabel(settings_frame, text="Capture Settings", 
                    font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10, padx=10, anchor="w")
        
        # Duration
        duration_container = ctk.CTkFrame(settings_frame, fg_color="transparent")
        duration_container.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(duration_container, text="Duration (seconds):").pack(side="left", padx=(0, 10))
        self.duration_entry = ctk.CTkEntry(duration_container, width=100, placeholder_text="20")
        self.duration_entry.pack(side="left")
        self.duration_entry.insert(0, "20")
        
        # Interface
        interface_container = ctk.CTkFrame(settings_frame, fg_color="transparent")
        interface_container.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(interface_container, text="Interface:").pack(side="left", padx=(0, 10))
        self.interface_entry = ctk.CTkEntry(interface_container, width=200, 
                                           placeholder_text="Leave empty for default")
        self.interface_entry.pack(side="left")
        
        # BPF Filter
        filter_container = ctk.CTkFrame(settings_frame, fg_color="transparent")
        filter_container.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(filter_container, text="BPF Filter:").pack(side="left", padx=(0, 10))
        self.filter_entry = ctk.CTkEntry(filter_container, width=300, 
                                        placeholder_text="e.g., tcp, udp, port 80, host 192.168.1.1")
        self.filter_entry.pack(side="left")
        
        # Control Buttons
        button_container = ctk.CTkFrame(settings_frame, fg_color="transparent")
        button_container.pack(fill="x", padx=20, pady=20)
        
        self.start_button = ctk.CTkButton(button_container, text="▶ Start Capture", 
                                         command=self.start_capture,
                                         fg_color="#4CAF50", hover_color="#45a049",
                                         width=150, height=40,
                                         font=ctk.CTkFont(size=14, weight="bold"))
        self.start_button.pack(side="left", padx=5)
        
        self.stop_button = ctk.CTkButton(button_container, text="⏹ Stop Capture", 
                                        command=self.stop_capture,
                                        fg_color="#f44336", hover_color="#da190b",
                                        width=150, height=40, state="disabled",
                                        font=ctk.CTkFont(size=14, weight="bold"))
        self.stop_button.pack(side="left", padx=5)
        
        # ===== REAL-TIME STATISTICS =====
        stats_frame = ctk.CTkFrame(self)
        stats_frame.grid(row=1, column=1, padx=20, pady=10, sticky="nsew")
        
        ctk.CTkLabel(stats_frame, text="Real-Time Statistics", 
                    font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10, padx=10, anchor="w")
        
        # Stats labels
        stats_container = ctk.CTkFrame(stats_frame, fg_color="transparent")
        stats_container.pack(fill="both", expand=True, padx=20, pady=10)
        
        # ELAPSED TIME - BIG DISPLAY
        self.elapsed_label = ctk.CTkLabel(stats_container, 
                                         text="Elapsed Time: 0.0s", 
                                         font=ctk.CTkFont(size=20, weight="bold"),
                                         text_color="#4CAF50")
        self.elapsed_label.pack(pady=10, anchor="w")
        
        # Total Packets
        self.total_label = ctk.CTkLabel(stats_container, text="Total Packets: 0", 
                                       font=ctk.CTkFont(size=16))
        self.total_label.pack(pady=5, anchor="w")
        
        # Packets per second
        self.pps_label = ctk.CTkLabel(stats_container, text="Packets/sec: 0.0", 
                                     font=ctk.CTkFont(size=16))
        self.pps_label.pack(pady=5, anchor="w")
        
        # Bytes
        self.bytes_label = ctk.CTkLabel(stats_container, text="Total Bytes: 0", 
                                       font=ctk.CTkFont(size=16))
        self.bytes_label.pack(pady=5, anchor="w")
        
        # Bytes per second
        self.bps_label = ctk.CTkLabel(stats_container, text="Bytes/sec: 0.0", 
                                     font=ctk.CTkFont(size=16))
        self.bps_label.pack(pady=5, anchor="w")
        
        # Protocol breakdown
        self.tcp_label = ctk.CTkLabel(stats_container, text="TCP: 0", 
                                     font=ctk.CTkFont(size=14))
        self.tcp_label.pack(pady=2, anchor="w")
        
        self.udp_label = ctk.CTkLabel(stats_container, text="UDP: 0", 
                                     font=ctk.CTkFont(size=14))
        self.udp_label.pack(pady=2, anchor="w")
        
        self.icmp_label = ctk.CTkLabel(stats_container, text="ICMP: 0", 
                                      font=ctk.CTkFont(size=14))
        self.icmp_label.pack(pady=2, anchor="w")
        
        # Status indicator
        self.status_label = ctk.CTkLabel(stats_container, 
                                        text="● Idle", 
                                        font=ctk.CTkFont(size=16, weight="bold"),
                                        text_color="#FFA500")
        self.status_label.pack(pady=20, anchor="w")
        
        # ===== CAPTURE LOG =====
        log_frame = ctk.CTkFrame(self)
        log_frame.grid(row=2, column=0, columnspan=2, padx=20, pady=10, sticky="nsew")
        self.grid_rowconfigure(2, weight=1)
        
        ctk.CTkLabel(log_frame, text="Capture Log", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=5, padx=10, anchor="w")
        
        self.log_text = ctk.CTkTextbox(log_frame, height=150, width=800, 
                                       font=ctk.CTkFont(family="Courier", size=12))
        self.log_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.start_time = None
    
    def log_message(self, message):
        """Add message to capture log"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert("end", f"[{timestamp}] {message}\n")
        self.log_text.see("end")
    
    def start_capture(self):
        """Start packet capture in background thread"""
        if self.is_capturing:
            return
        
        # Get settings
        try:
            duration = int(self.duration_entry.get() or "20")
        except ValueError:
            messagebox.showerror("Invalid Input", "Duration must be a number")
            return
        
        interface = self.interface_entry.get().strip() or None
        bpf_filter = self.filter_entry.get().strip() or None
        
        # Update UI
        self.is_capturing = True
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        self.status_label.configure(text="● Capturing", text_color="#4CAF50")
        
        # Clear previous capture
        self.capture_engine.packets.clear()
        self.capture_engine.packet_stats.clear()
        
        # Log
        self.log_message(f"Starting capture: duration={duration}s, filter={bpf_filter or 'None'}")
        
        # Start capture thread
        self.capture_thread = threading.Thread(
            target=self._capture_worker, 
            args=(duration, interface, bpf_filter),
            daemon=True
        )
        self.capture_thread.start()
        
        # Start stats updater
        self.start_time = time.time()
        self.update_stats()
    
    def _capture_worker(self, duration, interface, bpf_filter):
        """Background worker for packet capture"""
        try:
            self.capture_engine.start_capture(interface=interface, bpf_filter=bpf_filter)
            
            # Run for specified duration
            elapsed = 0
            while elapsed < duration and self.is_capturing:
                time.sleep(0.5)
                elapsed = time.time() - self.start_time
            
            # Stop capture
            self.capture_engine.capturing = False
            
            # Final stats
            final_stats = self.capture_engine.get_real_time_stats()
            self.log_message(f"Capture complete: {final_stats.get('total', 0)} packets captured")
            
        except Exception as e:
            self.log_message(f"ERROR: {str(e)}")
        finally:
            self.is_capturing = False
            self.after(100, self._capture_finished)
    
    def _capture_finished(self):
        """Update UI when capture finishes"""
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")
        self.status_label.configure(text="● Stopped", text_color="#FFA500")
    
    def stop_capture(self):
        """Stop ongoing capture"""
        if self.is_capturing:
            self.is_capturing = False
            self.capture_engine.capturing = False
            self.log_message("Capture stopped by user")
    
    def update_stats(self):
        """Update real-time statistics display"""
        if self.is_capturing:
            stats = self.capture_engine.get_real_time_stats()
            elapsed = time.time() - self.start_time if self.start_time else 0
            
            total = stats.get('total', 0)
            total_bytes = stats.get('bytes', 0)
            pps = total / elapsed if elapsed > 0 else 0
            bps = total_bytes / elapsed if elapsed > 0 else 0
            
            # Update labels with ELAPSED TIME PROMINENTLY
            self.elapsed_label.configure(text=f"Elapsed Time: {elapsed:.1f}s")
            self.total_label.configure(text=f"Total Packets: {total}")
            self.pps_label.configure(text=f"Packets/sec: {pps:.2f}")
            self.bytes_label.configure(text=f"Total Bytes: {total_bytes:,}")
            self.bps_label.configure(text=f"Bytes/sec: {bps:.2f}")
            
            self.tcp_label.configure(text=f"TCP: {stats.get('tcp', 0)}")
            self.udp_label.configure(text=f"UDP: {stats.get('udp', 0)}")
            self.icmp_label.configure(text=f"ICMP: {stats.get('icmp', 0)}")
            
            # Schedule next update (faster refresh)
            self.after(250, self.update_stats)
