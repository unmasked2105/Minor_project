#!/usr/bin/env python3
"""
Wireshark Clone GUI - Main Application
"""
import customtkinter as ctk
import sys
import os

sys.path.append('src')
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.advanced_capture import AdvancedPacketCapture
from src.gui.frames.capture_frame import CaptureFrame
from src.gui.frames.packetlist_frame import PacketListFrame
from src.gui.frames.stats_frame import StatsFrame
from src.gui.frames.graph_frame import GraphFrame

class WiresharkCloneGUI(ctk.CTk):
    """Main GUI Application"""
    
    def __init__(self):
        super().__init__()
        
        self.title("Wireshark Clone - Network Packet Analyzer")
        self.geometry("1200x800")
        
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.capture_engine = AdvancedPacketCapture(max_packets=10000)
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.create_sidebar()
        self.create_main_content()
        self.create_frames()
        self.show_frame("Capture")
        
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_sidebar(self):
        """Create sidebar"""
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        # Logo
        logo = ctk.CTkLabel(self.sidebar, text="Wireshark\nClone",
                           font=ctk.CTkFont(size=22, weight="bold"))
        logo.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        # Navigation buttons
        self.nav_buttons = {}
        nav_items = [
            ("Capture", "▶"),
            ("Packets", "📋"),
            ("Stats", "📊"),
            ("Graphs", "📈"),
            ("Export", "💾")
        ]
        
        for idx, (name, icon) in enumerate(nav_items, start=2):
            btn = ctk.CTkButton(self.sidebar, text=f"{icon} {name}",
                               command=lambda n=name: self.show_frame(n),
                               width=160, height=40, anchor="w")
            btn.grid(row=idx, column=0, padx=20, pady=5, sticky="ew")
            self.nav_buttons[name] = btn
    
    def create_main_content(self):
        """Create main content area"""
        self.main_content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_content.grid(row=0, column=1, sticky="nsew")
        self.main_content.grid_columnconfigure(0, weight=1)
        self.main_content.grid_rowconfigure(0, weight=1)
    
    def create_frames(self):
        """Create all frames"""
        self.frames = {}
        
        self.frames["Capture"] = CaptureFrame(self.main_content, self.capture_engine, self)
        self.frames["Packets"] = PacketListFrame(self.main_content, self.capture_engine, self)
        self.frames["Stats"] = StatsFrame(self.main_content, self.capture_engine, self)
        self.frames["Graphs"] = GraphFrame(self.main_content, self.capture_engine, self)
        self.frames["Export"] = self.create_export_frame()
        
        for frame in self.frames.values():
            frame.grid(row=0, column=0, sticky="nsew")
    
    def create_export_frame(self):
        """Create export frame"""
        frame = ctk.CTkFrame(self.main_content)
        
        title = ctk.CTkLabel(frame, text="Export Packets",
                            font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(pady=20, padx=20, anchor="w")
        
        export_container = ctk.CTkFrame(frame)
        export_container.pack(pady=40, padx=40)
        
        ctk.CTkLabel(export_container, text="Filename:").pack(pady=10)
        
        filename_entry = ctk.CTkEntry(export_container, width=300)
        filename_entry.pack(pady=10)
        filename_entry.insert(0, "capture.pcap")
        
        def do_export():
            fname = filename_entry.get() or "capture.pcap"
            self.capture_engine.export_to_pcap(fname)
            from tkinter import messagebox
            messagebox.showinfo("Success", f"Exported to {fname}")
        
        export_btn = ctk.CTkButton(export_container, text="💾 Export",
                                  command=do_export, width=200, height=40)
        export_btn.pack(pady=20)
        
        return frame
    
    def show_frame(self, name):
        """Show selected frame"""
        for frame_name, frame in self.frames.items():
            frame.grid_forget()
        
        if name in self.frames:
            self.frames[name].grid(row=0, column=0, sticky="nsew")
    
    def on_closing(self):
        """Handle close"""
        self.capture_engine.capturing = False
        self.destroy()

def main():
    """Main entry point"""
    print("=" * 60)
    print("Wireshark Clone GUI - Network Packet Analyzer")
    print("=" * 60)
    print("\nStarting GUI application...")
    print("\nIMPORTANT: Run as Administrator/root!")
    print("=" * 60)
    
    app = WiresharkCloneGUI()
    app.mainloop()

if __name__ == "__main__":
    main()
