import os
from pyftpdlib.authorizers import DummyAuthorizer
from pyftpdlib.handlers import FTPHandler
from pyftpdlib.servers import FTPServer

def start_ftp_server():
    print("=" * 60)
    print("FTP SERVER MULTI USER")
    print("=" * 60)

    # Folder server
    server_dir = os.path.join(os.getcwd(), "ftp_data")
    os.makedirs(server_dir, exist_ok=True)

    # File dummy
    dummy_file = os.path.join(server_dir, "baca_saya.txt")
    if not os.path.exists(dummy_file):
        with open(dummy_file, "w") as f:
            f.write("Halo! Ini file dari FTP server.\n")

    # =============================
    # MULTI USER
    # =============================
    authorizer = DummyAuthorizer()

    # ADMIN (akses penuh)
    authorizer.add_user(
    "admin",
    "admin123",
    server_dir,
    perm="elradfmw"
)


    # USER BIASA (tanpa delete & rename)
    authorizer.add_user(
        "user",
        "12345",
        server_dir,
        perm="elr"  # list & download saja
    )

    # Handler
    handler = FTPHandler
    handler.authorizer = authorizer
    handler.banner = "FTP Server Multi User (Admin & User)"

    # Server
    address = ("127.0.0.1", 2122)
    server = FTPServer(address, handler)

    print("Server aktif di ftp://127.0.0.1:2122")
    print("\nDAFTAR USER:")
    print("ADMIN -> admin / admin123 (akses penuh)")
    print("USER  -> user / 12345 (akses terbatas)")
    print("\nCTRL + C untuk mematikan server\n")

    server.serve_forever()

if __name__ == "__main__":
    start_ftp_server()
