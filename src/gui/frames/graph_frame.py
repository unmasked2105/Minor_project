#!/usr/bin/env python3
"""
Graph Frame - Visualize packet data
"""
import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

class GraphFrame(ctk.CTkFrame):
    def __init__(self, parent, capture_engine, controller):
        super().__init__(parent)
        self.capture_engine = capture_engine
        
        # Title
        title = ctk.CTkLabel(self, text="Traffic Visualization", 
                            font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(pady=20, padx=20, anchor="w")
        
        # Controls
        controls = ctk.CTkFrame(self, fg_color="transparent")
        controls.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(controls, text="Chart Type:").pack(side="left", padx=5)
        
        self.graph_type_var = ctk.StringVar(value="protocols")
        dropdown = ctk.CTkOptionMenu(controls, 
                                     values=["protocols", "traffic", "hosts"],
                                     variable=self.graph_type_var,
                                     command=self.update_graph)
        dropdown.pack(side="left", padx=5)
        
        refresh_btn = ctk.CTkButton(controls, text="🔄 Refresh", 
                                   command=self.refresh_chart, width=120)
        refresh_btn.pack(side="left", padx=10)
        
        # Canvas
        self.canvas_frame = ctk.CTkFrame(self)
        self.canvas_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.figure = None
        self.canvas = None
        self.update_graph("protocols")
    
    def update_graph(self, graph_type):
        """Update graph"""
        if graph_type == "protocols":
            self.show_protocol_distribution()
    
    def refresh_chart(self):
        """Refresh chart"""
        self.update_graph(self.graph_type_var.get())
    
    def show_protocol_distribution(self):
        """Show protocol pie chart"""
        stats = self.capture_engine.get_real_time_stats()
        
        data = {
            "TCP": stats.get("tcp", 0),
            "UDP": stats.get("udp", 0),
            "ICMP": stats.get("icmp", 0),
            "ARP": stats.get("arp", 0)
        }
        
        labels = [k for k, v in data.items() if v > 0]
        sizes = [v for v in data.values() if v > 0]
        
        if not sizes:
            self._show_no_data()
            return
        
        if self.figure:
            plt.close(self.figure)
        
        self.figure = Figure(figsize=(8, 6), facecolor='#2b2b2b')
        ax = self.figure.add_subplot(111)
        
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
        ax.set_title("Protocol Distribution", color='white', fontsize=16)
        
        self._embed_figure()
    
    def _embed_figure(self):
        """Embed matplotlib figure"""
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()
        
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.canvas_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
    
    def _show_no_data(self):
        """Show no data message"""
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()
        
        label = ctk.CTkLabel(self.canvas_frame, text="No data available")
        label.pack(expand=True)
