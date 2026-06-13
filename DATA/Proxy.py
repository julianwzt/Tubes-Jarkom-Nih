import socket
import threading
import os

PROXY_PORT = 8080
PROXY_HOST = #'isi IP Proxy'
SERVER_HOST = #'isi IP Web Server'
SERVER_PORT = 8000
CACHE_DIR = "cache_lokal"

if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR)

def handle_client(client_socket, client_addr):
    try:
        request = client_socket.recv(4096).decode('utf-8')
        if not request:
            return

        first_line = request.split('\r\n')[0]
        url_path = first_line.split(' ')[1]

        cache_filename = url_path.replace('/', '_')
        if cache_filename == '_':
            cache_filename = '_index.html'
            
        cache_path = os.path.join(CACHE_DIR, cache_filename)

        if os.path.exists(cache_path):
            print(f"[PROXY LOG] CACHE HIT! Mengirim {url_path} dari penyimpanan lokal.")
            with open(cache_path, 'rb') as f:
                data = f.read()
            client_socket.sendall(data)
            
        else:
            print(f"[PROXY LOG] CACHE MISS! Meneruskan request {url_path} ke Web Server...")
            
            server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_sock.connect((SERVER_HOST, SERVER_PORT))

            server_sock.sendall(request.encode('utf-8'))

            response_data = b""
            while True:
                chunk = server_sock.recv(4096)
                if not chunk:
                    break
                response_data += chunk
            
            server_sock.close()

            with open(cache_path, 'wb') as f:
                f.write(response_data)

            client_socket.sendall(response_data)
            print(f"[PROXY LOG] Berhasil menyimpan dan mengirim {url_path} ke client.")

    except Exception as e:
        print(f"[PROXY LOG] Error koneksi dari {client_addr}: {e}")
    finally:
        client_socket.close()

def start_proxy():
    proxy_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    proxy_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    proxy_socket.bind((PROXY_HOST, PROXY_PORT))
    proxy_socket.listen(5)
    print(f"[*] Proxy Server jalan di port {PROXY_PORT}")

    while True:
        client_sock, client_addr = proxy_socket.accept()
        t = threading.Thread(target=handle_client, args=(client_sock, client_addr))
        t.start()

if __name__ == "__main__":
    start_proxy()