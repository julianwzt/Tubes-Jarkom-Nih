import socket
import sys
import time

PROXY_HOST = #'isi IP Proxy'
PROXY_PORT = 8080
SERVER_HOST = #'isi IP Web Server'
UDP_PORT = 9000

def run_tcp(path):
    print(f"Meminta file {path} via Proxy TCP...")
    client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        start_time = time.time()
        
        client_sock.connect((PROXY_HOST, PROXY_PORT))
        request = f"GET {path} HTTP/1.1\r\nHost: {PROXY_HOST}\r\nConnection: close\r\n\r\n"
        client_sock.sendall(request.encode('utf-8'))
        
        response = b""
        while True:
            chunk = client_sock.recv(4096)
            if not chunk:
                break
            response += chunk
            
        end_time = time.time()
        waktu_respon = (end_time - start_time) * 1000 #
            
        print("\n=== RESPONSE HEADER & KONTEN ===")
        try:
            print(response.decode('utf-8')[:300])
        except:
            print(response[:300], "\n... [Data Biner Gambar] ...")
        print("================================")
        
        print(f">>> WAKTU RESPONS: {waktu_respon:.2f} ms <<<")
        
    except Exception as e:
        print(f"Gagal koneksi TCP: {e}")
    finally:
        client_sock.close()

def run_udp():
    client_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client_sock.settimeout(1.0) 
    
    rtt_list = []
    packet_loss_count = 0
    total_packets = 10
    
    print("Mulai pengujian QoS (UDP Ping) ke Web Server...")
    for seq in range(1, total_packets + 1):
        send_time = time.time()
        message = f"Ping {seq} {send_time}" 
        
        try:
            client_sock.sendto(message.encode('utf-8'), (SERVER_HOST, UDP_PORT))
            data, server = client_sock.recvfrom(1024)
            recv_time = time.time()
            
            rtt = (recv_time - send_time) * 1000
            rtt_list.append(rtt)
            print(f"Reply dari {server[0]}: seq={seq} rtt={rtt:.2f} ms")
        except socket.timeout:
            print(f"Request timed out untuk seq={seq}")
            packet_loss_count += 1

    print("\n=== HASIL STATISTIK QoS ===")
    if len(rtt_list) > 0:
        print(f"RTT Min  : {min(rtt_list):.2f} ms")
        print(f"RTT Avg  : {sum(rtt_list)/len(rtt_list):.2f} ms")
        print(f"RTT Max  : {max(rtt_list):.2f} ms")
        
        if len(rtt_list) > 1:
            jitters = [abs(rtt_list[i] - rtt_list[i-1]) for i in range(1, len(rtt_list))]
            avg_jitter = sum(jitters) / len(jitters)
            print(f"Jitter   : {avg_jitter:.2f} ms")
        else:
            print("Jitter   : 0 ms (Paket sukses hanya 1)")
    else:
        print("Semua paket RTO!")
        
    loss_percent = (packet_loss_count / total_packets) * 100
    print(f"Pck Loss : {loss_percent:.1f}%")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Format salah! Gunakan:")
        print("1. python client.py -mode tcp [path_file]")
        print("2. python client.py -mode udp")
        sys.exit()
        
    mode = sys.argv[2]
    
    if mode == "tcp":
        path = sys.argv[3] if len(sys.argv) > 3 else "/index.html"
        run_tcp(path)
    elif mode == "udp":
        run_udp()
    else:
        print("Mode tidak dikenal. Pilih tcp atau udp.")