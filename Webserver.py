import socket
import threading
import os
import datetime

HOST = '127.0.0.1'
TCP_PORT = 8000
UDP_PORT = 9000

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
        waktu_sekarang = datetime.datetime.now().strftime("%H:%M:%S")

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

            header = "HTTP/1.1 200 OK\r\n"
            header += f"Content-Type: {tipe_konten}\r\n"
            header += f"Content-Length: {len(isi_file)}\r\n"
            header += "Connection: close\r\n\r\n"

            client_socket.sendall(header.encode('utf-8') + isi_file)
            print(f"[TCP LOG] {waktu_sekarang} | {alamat[0]} minta {path} -> Status 200 OK")

        else:
            pesan_error = "<h1>404 File Tidak Ditemukan</h1>"
            header = "HTTP/1.1 404 Not Found\r\n"
            header += "Content-Type: text/html; charset=utf-8\r\n"
            header += f"Content-Length: {len(pesan_error)}\r\n"
            header += "Connection: close\r\n\r\n"

            client_socket.sendall(header.encode('utf-8') + pesan_error.encode('utf-8'))
            print(f"[TCP LOG] {waktu_sekarang} | {alamat[0]} minta {path} -> Status 404 Not Found")

    except Exception as e:
        print(f"[TCP Error] dari {alamat}: {e}")
    finally:
        client_socket.close()

def jalankan_server_tcp():
    sock_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock_tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) 
    sock_tcp.bind((HOST, TCP_PORT))
    sock_tcp.listen(5)
    print(f"[*] Web Server (TCP) siap nerima tamu di port {TCP_PORT}")

    while True:
        klien, alamat = sock_tcp.accept()
        thread_baru = threading.Thread(target=tangani_klien_tcp, args=(klien, alamat))
        thread_baru.start()

def jalankan_server_udp():
    sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock_udp.bind((HOST, UDP_PORT))
    print(f"[*] QoS Echo Server (UDP) siap ditabrak di port {UDP_PORT}")

    while True:
        pesan, alamat = sock_udp.recvfrom(1024)
        sock_udp.sendto(pesan, alamat)

if __name__ == "__main__":
    print("--- Memulai Sistem ---")
    
    t1 = threading.Thread(target=jalankan_server_tcp)
    t2 = threading.Thread(target=jalankan_server_udp)
    
    t1.start()
    t2.start()