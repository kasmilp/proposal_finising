#!/usr/bin/env python3
"""
Kolektor baseline read-only untuk RouterOS.

Prinsip:
- Hanya memanggil endpoint /print dan /ping (test).
- Tidak ada add/set/remove/disable/enable.
- Kredensial dibaca dari environment atau .env lokal.
- Output JSONL, satu baris per observasi.

Catatan operasional:
- Hanya satu instance yang boleh berjalan per folder (dijaga oleh
  ``logs/collector.lock``). Dua proses pada folder yang sama akan menulis ke
  berkas yang sama dan menghasilkan baris JSON yang robek/duplikat.
- Setiap sesi menulis ke berkas baru ``<tag>_<router>_<waktu>_p<pid>.jsonl``
  (mode eksklusif), sehingga data antar-sesi tidak pernah bercampur.
"""

import argparse
import atexit
import ctypes
import json
import logging
import os
import re
import signal
import ssl
import sys
import time
import warnings
from datetime import datetime, timezone
from pathlib import Path

try:
    import librouteros
except ImportError:
    sys.exit("librouteros belum terpasang. Jalankan: pip install librouteros")

READ_PATHS = {
    "/system/resource/print": "resource",
    "/system/identity/print": "identity",
    "/interface/print": "interface",
    "/interface/ethernet/print": "ethernet",
    "/ip/address/print": "address",
    "/ip/route/print": "route",
    "/ip/firewall/mangle/print": "mangle",
    "/ip/firewall/nat/print": "nat",
    "/ip/service/print": "service",
    "/user/group/print": "group",
    "/tool/netwatch/print": "netwatch",
}

RUNNING = True


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def load_env(path: Path):
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def env(name, default=None):
    return os.environ.get(name, default)


def env_bool(name, default=False):
    value = env(name)
    if value is None:
        return default
    return str(value).strip().lower() in ("1", "true", "yes", "y", "on")


def env_int(name, default):
    value = env(name)
    if value is None or str(value).strip() == "":
        return int(default)
    return int(str(value).strip())


def parse_duration(value):
    if value is None or str(value).strip() in ("", "0"):
        return 0
    text = str(value).strip().lower()
    match = re.fullmatch(r"(\d+(?:\.\d+)?)([smhd])", text)
    if not match:
        raise ValueError(f"Durasi tidak valid: {value}")
    number, unit = match.groups()
    factor = {"s": 1, "m": 60, "h": 3600, "d": 86400}[unit]
    return float(number) * factor


def parse_ros_duration(text):
    """Ubah '45ms793us' atau '1s23ms' menjadi milidetik."""
    if text is None:
        return None
    if isinstance(text, (int, float)):
        return float(text)
    text = str(text).strip()
    if not text:
        return None
    units = {
        "w": 604800000.0,
        "d": 86400000.0,
        "h": 3600000.0,
        "ms": 1.0,
        "us": 0.001,
        "ns": 0.000001,
        "m": 60000.0,
        "s": 1000.0,
    }
    found = re.findall(r"(\d+(?:\.\d+)?)(ms|us|ns|w|d|h|m|s)", text)
    if not found:
        return None
    total = 0.0
    for number, unit in found:
        total += float(number) * units[unit]
    return round(total, 3)


def parse_int(value, default=0):
    """Konversi field RouterOS ke int tanpa melempar exception."""
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


def make_ssl_wrapper(host):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        try:
            ctx.minimum_version = ssl.TLSVersion.TLSv1
        except Exception:
            pass
    # RouterOS API-SSL sering memakai cipher ADH tanpa sertifikat.
    ctx.set_ciphers("ALL:@SECLEVEL=0")
    ctx.options |= getattr(ssl, "OP_LEGACY_SERVER_CONNECT", 0)

    def wrap(sock):
        return ctx.wrap_socket(sock, server_hostname=host)

    return wrap


def pid_alive(pid):
    """Cek proses hidup tanpa mengirim sinyal (aman di Windows)."""
    if not pid or pid <= 0:
        return False
    if os.name == "nt":
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        process_query_limited_information = 0x1000
        still_active = 259
        handle = kernel32.OpenProcess(process_query_limited_information, False, int(pid))
        if not handle:
            # ERROR_ACCESS_DENIED (5) berarti proses ada tapi tidak bisa dibuka.
            return ctypes.get_last_error() == 5
        try:
            code = ctypes.c_ulong()
            if kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
                return code.value == still_active
            return True
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


class AlreadyRunning(RuntimeError):
    pass


class InstanceLock:
    """Kunci sederhana agar satu folder hanya dijalankan satu kolektor."""

    def __init__(self, path: Path, log=None):
        self.path = path
        self.log = log
        self.held = False

    def _read_owner(self):
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except Exception:
            return {}

    def acquire(self):
        info = {
            "pid": os.getpid(),
            "host": os.uname().nodename if hasattr(os, "uname") else os.environ.get("COMPUTERNAME", ""),
            "started": now_utc(),
        }
        for _ in range(2):
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            except FileExistsError:
                pass
            else:
                with os.fdopen(fd, "w", encoding="utf-8") as fh:
                    fh.write(json.dumps(info))
                self.held = True
                atexit.register(self.release)
                return
            owner = self._read_owner()
            pid = parse_int(owner.get("pid"), 0)
            if pid and pid != os.getpid() and pid_alive(pid):
                raise AlreadyRunning(
                    f"Kolektor lain masih berjalan (PID {pid}, mulai {owner.get('started', '?')}). "
                    f"Hapus {self.path} hanya jika proses itu sudah benar-benar berhenti."
                )
            if not pid:
                # Berkas baru dibuat tetapi isinya belum sempat ditulis proses lain.
                try:
                    age = time.time() - self.path.stat().st_mtime
                except OSError:
                    age = 0.0
                if age < 5:
                    raise AlreadyRunning(
                        f"Lock {self.path} baru dibuat dan belum terbaca; "
                        "kemungkinan kolektor lain sedang start. Coba lagi sebentar."
                    )
            if self.log:
                self.log.warning(
                    "Menghapus lock basi %s (PID %s tidak aktif)", self.path, pid or "?"
                )
            try:
                self.path.unlink()
            except FileNotFoundError:
                pass

    def release(self):
        if not self.held:
            return
        self.held = False
        try:
            owner = self._read_owner()
            if parse_int(owner.get("pid"), 0) == os.getpid():
                self.path.unlink()
        except FileNotFoundError:
            pass
        except Exception:
            pass


class Collector:
    def __init__(self, args):
        self.host = env("ROS_HOST")
        self.port = int(env("ROS_PORT", "8729"))
        self.user = env("ROS_USER")
        self.password = env("ROS_PASS")
        if not all([self.host, self.user, self.password]):
            raise SystemExit("ROS_HOST, ROS_USER, dan ROS_PASS harus diisi")

        self.site = env("SITE_LABEL", "site")
        self.router = env("ROUTER_LABEL", "router")
        self.tag = args.tag
        self.probe = not args.no_probe
        self.connections = args.connections or env_bool("READ_CONNECTIONS", False)
        self.connect_attempts = max(1, env_int("CONNECT_RETRIES", 5))
        self.timeout = float(env("ROS_TIMEOUT", "10"))
        self.probe_targets = [x.strip() for x in env("PROBE_TARGETS", "1.1.1.1").split(",") if x.strip()]
        self.probe_interfaces = [
            x.strip() for x in env(
                "PROBE_INTERFACES",
                "ether1-ISP-A,ether2-ISP-B,ether3-ISP-C"
            ).split(",") if x.strip()
        ]

        self.intervals = {
            "resource": env_int("INTERVAL_RESOURCE", 10),
            "identity": 3600,
            "interface": env_int("INTERVAL_INTERFACE", 10),
            "ethernet": 300,
            "address": 60,
            "route": env_int("INTERVAL_ROUTE", 60),
            "mangle": env_int("INTERVAL_MANGLE", 60),
            "nat": 300,
            "service": env_int("INTERVAL_SERVICE", 3600),
            "group": env_int("INTERVAL_SERVICE", 3600),
            "netwatch": 60,
        }
        if self.connections:
            self.intervals["connections"] = env_int("INTERVAL_CONNECTIONS", 120)
        self.probe_interval = float(env("INTERVAL_PROBE", "2"))

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base = Path(__file__).resolve().parent
        self.out_dir = Path(args.out_dir or env("OUT_DIR", str(base / "data")))
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir = base / "logs"
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.out_path = self.out_dir / f"{self.tag}_{self.router}_{stamp}_p{os.getpid()}.jsonl"
        self.log_path = self.log_dir / f"collector_{stamp}_p{os.getpid()}.log"
        self.lock_path = self.log_dir / "collector.lock"

        root = logging.getLogger()
        for handler in list(root.handlers):
            root.removeHandler(handler)
            handler.close()
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(message)s",
            handlers=[
                logging.FileHandler(self.log_path, encoding="utf-8"),
                logging.StreamHandler(sys.stdout),
            ],
        )
        self.log = logging.getLogger("collector")
        self.api = None
        self.fh = None
        self.lock = InstanceLock(self.lock_path, self.log)
        self._reconnect_at = 0.0
        self._reconnect_delay = 2.0
        self._suppressed_errors = 0

    # -- output ---------------------------------------------------------
    def open_output(self):
        try:
            self.fh = self.out_path.open("x", encoding="utf-8")
        except FileExistsError:
            self.out_path = self.out_path.with_name(
                f"{self.out_path.stem}_{int(time.time())}{self.out_path.suffix}"
            )
            self.fh = self.out_path.open("x", encoding="utf-8")
        return self.fh

    def emit(self, kind, data):
        if self.fh is None:
            return
        record = {
            "ts_utc": now_utc(),
            "site": self.site,
            "router": self.router,
            "kind": kind,
            "data": data,
        }
        self.fh.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
        self.fh.flush()

    # -- koneksi --------------------------------------------------------
    def connect(self, attempts=1):
        """Hubungkan ke router; retry dengan backoff saat start-up."""
        delay = 1.0
        last_exc = None
        for attempt in range(1, attempts + 1):
            if not RUNNING:
                raise RuntimeError("Dihentikan sebelum terhubung")
            self.log.info(
                "Menghubungkan ke %s:%s (percobaan %d/%d)",
                self.host, self.port, attempt, attempts,
            )
            try:
                self.api = librouteros.connect(
                    host=self.host,
                    username=self.user,
                    password=self.password,
                    port=self.port,
                    timeout=self.timeout,
                    ssl_wrapper=make_ssl_wrapper(self.host),
                )
            except Exception as exc:
                last_exc = exc
                self.api = None
                self.log.warning(
                    "Koneksi gagal: %s: %s", type(exc).__name__, str(exc)[:200]
                )
                if attempt < attempts:
                    self.log.info("Coba lagi dalam %.0f detik", delay)
                    _sleep_interruptible(delay)
                    delay = min(delay * 2, 30.0)
                continue
            self.log.info("Terhubung (read-only)")
            self._reconnect_delay = 2.0
            self._reconnect_at = 0.0
            return
        raise ConnectionError(
            f"Tidak dapat terhubung ke {self.host}:{self.port} setelah {attempts} percobaan. "
            f"Penyebab terakhir: {type(last_exc).__name__}: {last_exc}"
        )

    def ensure_api(self):
        if self.api is not None:
            return self.api
        now = time.monotonic()
        if now < self._reconnect_at:
            raise ConnectionError(
                f"Menunggu reconnect ke {self.host}:{self.port} "
                f"({self._reconnect_at - now:.0f} detik)"
            )
        try:
            self.connect(attempts=1)
        except Exception:
            self._reconnect_at = time.monotonic() + self._reconnect_delay
            self._reconnect_delay = min(self._reconnect_delay * 2, 60.0)
            raise
        return self.api

    def close(self):
        if self.api is not None:
            try:
                self.api.close()
            except Exception:
                pass
            self.api = None

    # -- baca -----------------------------------------------------------
    def _note_error(self, payload):
        """Catat error ke JSONL, tetapi jangan banjiri saat router sedang putus.

        Selama jeda reconnect, hanya error pertama yang ditulis; jumlah yang
        ditekan dilaporkan sekali ketika koneksi pulih.
        """
        now = time.monotonic()
        if self.api is None and now < self._reconnect_at:
            self._suppressed_errors += 1
            return
        self.emit("error", payload)

    def _note_recovered(self):
        if self._suppressed_errors:
            self.emit("error", {
                "stage": "recovered",
                "suppressed_errors": self._suppressed_errors,
            })
            self.log.info(
                "Koneksi pulih; %d error selama putus ditekan", self._suppressed_errors
            )
            self._suppressed_errors = 0

    def read(self, path):
        if path not in READ_PATHS:
            raise ValueError(f"Path tidak diizinkan: {path}")
        try:
            rows = list(self.ensure_api()(path))
            self._note_recovered()
            return rows
        except Exception as exc:
            self._note_error({"path": path, "error": f"{type(exc).__name__}: {str(exc)[:200]}"})
            self.log.warning("Gagal membaca %s: %s", path, exc)
            self.close()
            return None

    def snapshot(self, kind=None):
        for path, name in READ_PATHS.items():
            if kind and name != kind:
                continue
            rows = self.read(path)
            if rows is not None:
                self.emit(name, rows)

    def router_ping(self, interface, target):
        try:
            rows = list(self.ensure_api()(
                "/ping",
                address=target,
                count="1",
                interface=interface,
            ))
        except Exception as exc:
            self._note_error({"interface": interface, "target": target,
                              "error": f"{type(exc).__name__}: {str(exc)[:160]}"})
            self.close()
            return {
                "interface": interface,
                "target": target,
                "success": False,
                "error": f"{type(exc).__name__}: {str(exc)[:160]}",
            }
        self._note_recovered()
        if not rows:
            return {"interface": interface, "target": target, "success": False, "error": "no response row"}
        row = rows[-1]
        sent = parse_int(row.get("sent"), 0)
        received = parse_int(row.get("received"), 0)
        rtt = parse_ros_duration(row.get("time") or row.get("avg-rtt") or row.get("max-rtt"))
        return {
            "interface": interface,
            "target": target,
            "success": received > 0,
            "rtt_ms": rtt,
            "packet_loss": row.get("packet-loss"),
            "sent": sent,
            "received": received,
            "raw": {k: row.get(k) for k in ("time", "min-rtt", "avg-rtt", "max-rtt")},
        }

    def probe_once(self):
        if not self.probe:
            return
        for interface in self.probe_interfaces:
            for target in self.probe_targets:
                self.emit("probe", self.router_ping(interface, target))

    def write_meta(self, duration):
        self.emit("meta", {
            "version": 2,
            "host": self.host,
            "port": self.port,
            "site": self.site,
            "router": self.router,
            "tag": self.tag,
            "probe": self.probe,
            "probe_targets": self.probe_targets,
            "probe_interfaces": self.probe_interfaces,
            "intervals": self.intervals,
            "probe_interval": self.probe_interval,
            "duration_s": duration,
            "connection_table": self.connections,
            "read_only": True,
            "pid": os.getpid(),
        })

    def read_connections(self):
        try:
            rows = list(self.ensure_api()("/ip/firewall/connection/print"))
            counts = {}
            for row in rows:
                mark = row.get("connection-mark") or row.get("mark") or "unmarked"
                counts[str(mark)] = counts.get(str(mark), 0) + 1
            self.emit("connection_stock", {
                "total": len(rows),
                "by_mark": counts,
            })
        except Exception as exc:
            self._note_error({
                "path": "/ip/firewall/connection/print",
                "error": f"{type(exc).__name__}: {str(exc)[:200]}",
            })
            self.close()

    def run_once(self):
        self.write_meta(0)
        self.snapshot()
        if self.connections:
            self.read_connections()
        self.probe_once()
        self.log.info("Snapshot selesai: %s", self.out_path)

    def run_loop(self, duration):
        self.write_meta(duration)
        next_run = {name: 0.0 for name in self.intervals}
        next_run["probe"] = 0.0
        start = time.monotonic()

        while RUNNING:
            now = time.monotonic()
            if duration and now - start >= duration:
                self.log.info("Durasi tercapai, berhenti")
                break

            for name, interval in self.intervals.items():
                if now >= next_run[name]:
                    if name == "connections":
                        self.read_connections()
                    else:
                        self.snapshot(name)
                    next_run[name] = time.monotonic() + interval

            if self.probe and now >= next_run["probe"]:
                self.probe_once()
                next_run["probe"] = time.monotonic() + self.probe_interval

            time.sleep(0.5)

    def close_all(self):
        self.close()
        if self.fh:
            self.fh.close()
            self.fh = None
        # Jangan tinggalkan berkas JSONL kosong (mis. saat --check berhasil).
        try:
            if self.out_path.exists() and self.out_path.stat().st_size == 0:
                self.out_path.unlink()
        except OSError:
            pass


def _sleep_interruptible(seconds):
    deadline = time.monotonic() + seconds
    while RUNNING and time.monotonic() < deadline:
        time.sleep(min(0.5, max(0.0, deadline - time.monotonic())))


def handle_signal(signum, frame):
    global RUNNING
    RUNNING = False


def main():
    parser = argparse.ArgumentParser(description="Kolektor baseline read-only RouterOS")
    parser.add_argument("--once", action="store_true", help="Ambil satu snapshot lalu keluar")
    parser.add_argument("--no-probe", action="store_true", help="Jangan jalankan ping")
    parser.add_argument("--connections", action="store_true", help="Baca tabel koneksi (bisa timeout)")
    parser.add_argument("--check", action="store_true", help="Uji koneksi dan baca identity lalu keluar")
    parser.add_argument("--duration", default=None, help="Durasi, mis. 7d, 24h, 3600s")
    parser.add_argument("--out-dir", default=None)
    parser.add_argument("--tag", default="baseline")
    args = parser.parse_args()

    load_env(Path(__file__).with_name(".env"))
    try:
        collector = Collector(args)
    except SystemExit as exc:
        print(f"Konfigurasi tidak lengkap: {exc}", file=sys.stderr)
        return 2

    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    exit_code = 0
    try:
        collector.lock.acquire()
    except AlreadyRunning as exc:
        print(f"Batal: {exc}", file=sys.stderr)
        return 3

    try:
        collector.open_output()
        collector.log.info("Data: %s", collector.out_path)
        try:
            collector.connect(attempts=collector.connect_attempts)
        except Exception as exc:
            exit_code = 2
            collector.log.error("Gagal terhubung: %s: %s", type(exc).__name__, exc)
            collector.emit("error", {"stage": "connect", "error": f"{type(exc).__name__}: {exc}"[:300]})
            print(
                "GAGAL: router tidak dapat dihubungi.\n"
                f"  Target : {collector.host}:{collector.port}\n"
                f"  Sebab  : {type(exc).__name__}: {exc}\n"
                "  Periksa: (1) /ip/service api-ssl aktif dan tidak dibatasi address,\n"
                "          (2) port-forward/firewall di router, (3) tunnel/VPN masih hidup,\n"
                "          (4) ROS_PORT di .env sesuai port yang diekspos.\n"
                "  Uji cepat tanpa menyentuh data: python collector.py --check",
                file=sys.stderr,
            )
        else:
            if args.check:
                rows = list(collector.api("/system/identity/print"))
                name = rows[0].get("name", "?") if rows else "?"
                print(f"OK terhubung ke {collector.host}:{collector.port} (identity: {name})")
            elif args.once:
                collector.run_once()
            else:
                duration = parse_duration(args.duration if args.duration is not None else env("DURATION", "0"))
                collector.run_loop(duration)
    except KeyboardInterrupt:
        exit_code = 130
        collector.log.info("Dihentikan oleh pengguna")
    finally:
        collector.close_all()
        collector.lock.release()

    suffix = "" if exit_code == 0 else " (tidak ada data)"
    print(f"Data: {collector.out_path}{suffix}")
    print(f"Log : {collector.log_path}")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
