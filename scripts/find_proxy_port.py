import socket
import requests

def check_port(port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1)
    result = sock.connect_ex(('127.0.0.1', port))
    sock.close()
    return result == 0

def test_proxy(port):
    proxies = {
        "http": f"http://127.0.0.1:{port}",
        "https": f"http://127.0.0.1:{port}",
    }
    try:
        print(f"Testing port {port} with Google...", end=" ", flush=True)
        resp = requests.get("https://www.google.com", proxies=proxies, timeout=3)
        if resp.status_code == 200:
            print("SUCCESS!")
            return True
        else:
            print(f"Failed (Status {resp.status_code})")
    except Exception:
        print("Failed (Exception)")
    return False

common_ports = [7890, 7897, 1080, 1087, 10808, 10809, 8080, 3128, 4780, 51837]

print("Scanning for open proxy ports...")
found_port = None
for port in common_ports:
    if check_port(port):
        print(f"Port {port} is OPEN.")
        if test_proxy(port):
            found_port = port
            break
    else:
        # print(f"Port {port} is closed.")
        pass

if found_port:
    print(f"\nFOUND WORKING PROXY PORT: {found_port}")
else:
    print("\nNO WORKING PROXY PORT FOUND.")
