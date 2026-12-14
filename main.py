import threading
import time
import tkinter as tk
from api import app
from interfaz import EcoCirculoApp


def iniciar_servidor_http():
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)


def main():
    hilo_api = threading.Thread(target=iniciar_servidor_http, daemon=True)
    hilo_api.start()
    time.sleep(0.8)

    root = tk.Tk()
    EcoCirculoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
