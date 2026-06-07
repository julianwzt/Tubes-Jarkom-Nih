import socket
import threading
import os
import datetime

# Berubah: 0.0.0.0 agar bisa diakses dari IP Wi-Fi / perangkat lain
HOST = '0.0.0.0' 
TCP_PORT = 8000
UDP_PORT = 9000
LOG_FILE = "log_error_webserver.txt"

def catat_log(pesan):
    """Fungsi untuk nge-print ke terminal sekaligus save ke file TXT"""
    print(pesan)
    with open(LOG_FILE, "a") as f:
        f.write(pesan + "\n")

def tangani_klien_tcp(client_socket, alamat):
    try:
        request = client_socket.recv(1024).decode('utf-8')
        if not request:
            return

        baris_pertama = request.split('\r\n')[0]
        method = baris_pertama.split(' ')[0]
        path = baris_pertama.split(' ')[1]

        if method != 'GET':
            client_socket.close()
            return

        if '?' in path:
            path = path.split('?')[0]
        if path == '/':
            path = '/index.html'

        nama_file = path.lstrip('/')
        waktu_sekarang = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        waktu_http = datetime.datetime.utcnow().strftime("%a, %d %b %Y %H:%M:%S GMT")

        if os.path.exists(nama_file):
            with open(nama_file, 'rb') as f:
                isi_file = f.read()

            ekstensi = nama_file.lower()
            if ekstensi.endswith('.png'):
                tipe_konten = "image/png"
            elif ekstensi.endswith('.jpg') or ekstensi.endswith('.jpeg'):
                tipe_konten = "image/jpeg"
            elif ekstensi.endswith('.css'):
                tipe_konten = "text/css"
            else:
                tipe_konten = "text/html; charset=utf-8"

            # REVISI 2: HEADER DILENGKAPI BIAR WIRESHARK SENENG
            header = "HTTP/1.1 200 OK\r\n"
            header += f"Date: {waktu_http}\r\n"
            header += "Server: PythonSocket-Webserver/1.0\r\n"
            header += f"Content-Type: {tipe_konten}\r\n"
            header += f"Content-Length: {len(isi_file)}\r\n"
            header += "Connection: keep-alive\r\n\r\n" 

            client_socket.sendall(header.encode('utf-8') + isi_file)
            catat_log(f"[TCP LOG] {waktu_sekarang} | {alamat[0]}:{alamat[1]} sukses akses {path} (200 OK)")

        else:
            pesan_error = "<h1>404 File Tidak Ditemukan</h1>"
            header = "HTTP/1.1 404 Not Found\r\n"
            header += f"Date: {waktu_http}\r\n"
            header += "Server: PythonSocket-Webserver/1.0\r\n"
            header += "Content-Type: text/html; charset=utf-8\r\n"
            header += f"Content-Length: {len(pesan_error)}\r\n"
            header += "Connection: close\r\n\r\n"

            client_socket.sendall(header.encode('utf-8') + pesan_error.encode('utf-8'))
            catat_log(f"[TCP LOG] {waktu_sekarang} | {alamat[0]}:{alamat[1]} gagal akses {path} (404 Not Found)")

    except Exception as e:
        # REVISI 1: LOG ERROR DISIMPAN KE FILE
        waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        catat_log(f"[ERROR] {waktu} | Terjadi kesalahan dari {alamat}: {e}")
    finally:
        client_socket.close()

def jalankan_server_tcp():
    sock_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock_tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) 
    sock_tcp.bind((HOST, TCP_PORT))
    sock_tcp.listen(5)
    catat_log(f"[*] Web Server (TCP) listening on {HOST}:{TCP_PORT}")

    while True:
        klien, alamat = sock_tcp.accept()
        thread_baru = threading.Thread(target=tangani_klien_tcp, args=(klien, alamat))
        thread_baru.start()

def jalankan_server_udp():
    sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock_udp.bind((HOST, UDP_PORT))
    catat_log(f"[*] QoS Echo Server (UDP) listening on {HOST}:{UDP_PORT}")

    while True:
        try:
            pesan, alamat = sock_udp.recvfrom(1024)
            sock_udp.sendto(pesan, alamat)
        except Exception as e:
            waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            catat_log(f"[UDP ERROR] {waktu} | Error dari {alamat}: {e}")

if __name__ == "__main__":
    catat_log("\n" + "="*30)
    catat_log("--- Memulai Sistem ---")
    
    t1 = threading.Thread(target=jalankan_server_tcp)
    t2 = threading.Thread(target=jalankan_server_udp)
    
    t1.start()
    t2.start()