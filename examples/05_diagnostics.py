#!/usr/bin/env python3
"""
Diagnostics Demo - Network diagnostics and monitoring tools

This script demonstrates how to:
1. Perform DNS lookups
2. Ping hosts
3. Traceroute paths
4. Test port connectivity
5. Monitor system health
6. View traffic statistics
7. Capture network packets
8. Monitor CPU usage
"""

import os
import sys
from dotenv import load_dotenv
from opnsense_client import DiagnosticsAPI

def main():
    # Load environment variables
    load_dotenv()

    host = os.getenv('OPNSENSE_HOST')
    api_key = os.getenv('OPNSENSE_API_KEY')
    api_secret = os.getenv('OPNSENSE_API_SECRET')
    verify_ssl = os.getenv('OPNSENSE_VERIFY_SSL', 'True').lower() == 'true'

    if not all([host, api_key, api_secret]):
        print("Error: Missing required environment variables")
        print("Please set: OPNSENSE_HOST, OPNSENSE_API_KEY, OPNSENSE_API_SECRET")
        sys.exit(1)

    # Initialize API
    diag = DiagnosticsAPI(host, api_key, api_secret, verify_ssl)

    print("=== OPNsense Diagnostics Demo ===\n")

    # 1. System Health
    print("1. System Health:")
    print("-" * 60)

    # CPU Usage
    cpu_usage = diag.cpu.get_cpu_usage()
    if cpu_usage:
        print(f"  CPU Usage: {cpu_usage}")

    # System Resources
    resources = diag.system.system_resources()
    if resources:
        print(f"  Memory: {resources.get('memory', {}).get('used', 'N/A')} used")
        print(f"  Disk: {resources.get('disk', {}).get('used', 'N/A')} used")

    # System Information
    sysinfo = diag.system.system_information()
    if sysinfo:
        print(f"  Hostname: {sysinfo.get('hostname', 'N/A')}")
        print(f"  Version: {sysinfo.get('version', 'N/A')}")
        print(f"  Uptime: {sysinfo.get('uptime', 'N/A')}")
    print()

    # 2. DNS Lookup
    print("2. DNS Lookup Test:")
    print("-" * 60)
    try:
        dns_result = diag.dns.lookup({
            'host': 'google.com',
            'type': 'A'
        })
        print(f"  google.com -> {dns_result}")
    except Exception as e:
        print(f"  DNS lookup failed: {e}")
    print()

    # 3. Ping Test
    print("3. Ping Test (8.8.8.8):")
    print("-" * 60)
    try:
        ping_result = diag.ping.ping({
            'host': '8.8.8.8',
            'count': 3
        })
        print(f"  Result: {ping_result}")
    except Exception as e:
        print(f"  Ping failed: {e}")
    print()

    # 4. Traceroute
    print("4. Traceroute Test (1.1.1.1):")
    print("-" * 60)
    try:
        trace_result = diag.traceroute.traceroute({
            'host': '1.1.1.1',
            'max_ttl': 10
        })
        print(f"  Result: {trace_result}")
    except Exception as e:
        print(f"  Traceroute failed: {e}")
    print()

    # 5. Port Probe
    print("5. Port Connectivity Test (google.com:443):")
    print("-" * 60)
    try:
        port_result = diag.portprobe.probe({
            'host': 'google.com',
            'port': 443,
            'protocol': 'tcp'
        })
        print(f"  Result: {port_result}")
    except Exception as e:
        print(f"  Port probe failed: {e}")
    print()

    # 6. Traffic Statistics
    print("6. Traffic Monitoring:")
    print("-" * 60)

    # Get available interfaces
    traffic_ifaces = diag.traffic.get_interfaces()
    if traffic_ifaces.get('interfaces'):
        print("  Available interfaces for monitoring:")
        for iface in traffic_ifaces['interfaces']:
            print(f"    - {iface}")

    # Get protocols
    protocols = diag.traffic.get_protocols()
    if protocols.get('protocols'):
        print(f"  Monitored protocols: {', '.join(protocols['protocols'][:10])}")
    print()

    # 7. Network Insight
    print("7. Network Insight:")
    print("-" * 60)

    # Get available providers
    providers = diag.network_insight.get_providers()
    if providers.get('providers'):
        print("  Available insight providers:")
        for provider in providers['providers']:
            print(f"    - {provider}")

    # Get services
    services = diag.network_insight.get_services()
    if services.get('services'):
        print(f"  Monitored services: {services.get('services', [])[:5]}")
    print()

    # 8. System Health Metrics
    print("8. System Health Metrics:")
    print("-" * 60)

    # Get available RRD databases
    rrd_list = diag.systemhealth.get_rrd_list()
    if rrd_list.get('databases'):
        print("  Available health metrics:")
        for db in rrd_list['databases'][:10]:
            print(f"    - {db}")
    print()

    # 9. Packet Capture Jobs
    print("9. Packet Capture Jobs:")
    print("-" * 60)

    capture_jobs = diag.packet_capture.search_job()
    if capture_jobs.get('rows'):
        print(f"  Found {len(capture_jobs['rows'])} capture job(s):")
        for job in capture_jobs['rows']:
            uuid = job.get('uuid', 'N/A')
            interface = job.get('interface', 'N/A')
            status = job.get('status', 'N/A')
            print(f"    - {uuid}: {interface} ({status})")
    else:
        print("  No active packet capture jobs")
    print()

    # 10. Firewall State Statistics
    print("10. Firewall State Information:")
    print("-" * 60)

    # Get PF statistics
    pf_stats = diag.firewall.pf_statistics()
    if pf_stats:
        print(f"  Packets in: {pf_stats.get('packets_in', 'N/A')}")
        print(f"  Packets out: {pf_stats.get('packets_out', 'N/A')}")
        print(f"  Bytes in: {pf_stats.get('bytes_in', 'N/A')}")
        print(f"  Bytes out: {pf_stats.get('bytes_out', 'N/A')}")

    # Get active states count
    states = diag.firewall.query_states()
    if states.get('rows'):
        print(f"  Active connections: {len(states['rows'])}")
    print()

    # 11. Activity Monitoring
    print("11. System Activity:")
    print("-" * 60)

    activity = diag.activity.get_activity()
    if activity:
        print(f"  Activity data: {activity}")
    print()

    print("=== Demo Complete ===")
    print("\nNote: Some diagnostic operations may take time to complete.")
    print("For packet capture, use add_job() to create a capture job,")
    print("then start() to begin capturing, and download() to retrieve the PCAP file.")

if __name__ == "__main__":
    main()
