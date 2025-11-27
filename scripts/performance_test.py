#!/usr/bin/env python3
"""
Performance benchmarking for packet capture
"""
import sys, os, time
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.advanced_capture import AdvancedPacketCapture

def run_performance_test(duration=10):
    print(f"  Starting {duration}-second performance test...")
    capture = AdvancedPacketCapture()
    start_time = time.time()
    
    if not capture.start_capture():
        print("Failed to start capture")
        return
        
    print("  Capturing packets... Press Ctrl+C to stop early")
    
    try:
        while time.time() - start_time < duration:
            time.sleep(1)
            stats = capture.get_real_time_stats()
            elapsed = time.time() - start_time
            pps = stats.get('total', 0) / elapsed if elapsed > 0 else 0
            bps = stats.get('bytes', 0) / elapsed if elapsed > 0 else 0
            print(f"\r    {elapsed:.1f}s | {stats.get('total', 0)} pkts | {pps:.1f} pps | {bps:.0f} B/s",
                  end='', flush=True)
    except KeyboardInterrupt:
        print("\n   Test stopped by user")
    
    capture.capturing = False
    final_stats = capture.get_real_time_stats()
    total_time = time.time() - start_time
    
    print(f"\n\n  PERFORMANCE RESULTS:")
    print(f"Duration: {total_time:.2f} seconds")
    print(f"Total packets: {final_stats.get('total', 0)}")
    print(f"Total bytes: {final_stats.get('bytes', 0):,}")
    print(f"Average PPS: {final_stats.get('total', 0) / total_time:.2f}")
    print(f"Average throughput: {final_stats.get('bytes', 0) / total_time / 1024:.2f} KB/s")
    print(f"TCP packets: {final_stats.get('tcp', 0)}")
    print(f"UDP packets: {final_stats.get('udp', 0)}")
    print(f"ICMP packets: {final_stats.get('icmp', 0)}")

if __name__ == "__main__":
    run_performance_test()
