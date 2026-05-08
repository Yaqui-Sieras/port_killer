import subprocess
import os

class PortScanner:
    @staticmethod
    def get_extra_info(pid):
        """Obtiene el comando completo y extrae la parte más relevante."""
        try:
            # Obtiene el comando completo que lanzó el proceso
            cmd = subprocess.check_output(["ps", "-p", str(pid), "-o", "args="]).decode().strip()

            parts = cmd.split()
            if len(parts) > 1:
                # Si es algo como 'node server.js', tomamos 'server.js'
                # Si es 'python3 script.py', tomamos 'script.py'
                desc = f"{parts[0].split('/')[-1]} {' '.join(parts[1:])}"
            else:
                desc = parts[0].split('/')[-1]

            return (desc[:60] + '...') if len(desc) > 60 else desc
        except:
            return "Unknown process details"


    @staticmethod
    def get_grouped_ports():
        groups = {}
        try:
            output = subprocess.check_output(
                ["lsof", "-iTCP", "-sTCP:LISTEN", "-n", "-P"],
                stderr=subprocess.STDOUT
            ).decode()

            for line in output.strip().split('\n')[1:]:
                parts = line.split()
                if len(parts) < 9: continue

                name = parts[0]
                pid = parts[1]
                # El puerto siempre está en la última columna tras el último ':'
                # Ejemplo: *:1234 o 127.0.0.1:8080
                full_address = parts[-2] if "(LISTEN)" in parts[-1] else parts[-1]
                port = full_address.split(':')[-1].replace('(LISTEN)', '').strip()

                # ¡NUEVO! Obtenemos contexto extra del proceso
                description = PortScanner.get_extra_info(pid)

                if name not in groups:
                    groups[name] = []

                if not any(i['port'] == port and i['pid'] == pid for i in groups[name]):
                    groups[name].append({"port": port, "pid": pid, "desc": description})

        except subprocess.CalledProcessError:
            pass
        return groups

    @staticmethod
    def kill_process(pid):
        try:
            os.kill(int(pid), 9)
            return True
        except ProcessLookupError:
            return False
