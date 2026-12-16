#!/usr/bin/env python3
"""Simulador didatico de autenticacao HTTP. Escuta somente em 127.0.0.1."""
import csv
import http.client
import json
import threading
from datetime import datetime, timezone, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
WORDLISTS = ROOT / "wordlists"
HOST = "127.0.0.1"
ACCOUNTS = {
    "ana": "LabOnly!2026",
    "bruno": "RedeDemo!2026",
    "carla": "OutraSenha!2026",
    "davi": "DaviLab!2026",
}


def times():
    utc = datetime.now(timezone.utc)
    try:
        local = utc.astimezone(ZoneInfo("America/Sao_Paulo"))
    except ZoneInfoNotFoundError:
        local = utc.astimezone(timezone(timedelta(hours=-3)))
    return local.isoformat(timespec="seconds"), utc.isoformat(timespec="seconds")


class LoginHandler(BaseHTTPRequestHandler):
    accounts = {}
    failures = {}
    locked = set()
    lock_after = None

    def log_message(self, *_):
        pass

    def do_POST(self):
        if self.path != "/login":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(size))
            user, password = str(data["username"]), str(data["password"])
        except Exception:
            self.send_error(400)
            return

        if user in self.locked:
            status, result = 423, "locked"
        elif self.accounts.get(user) == password:
            status, result = 200, "authenticated"
        else:
            self.failures[user] = self.failures.get(user, 0) + 1
            if self.lock_after and self.failures[user] >= self.lock_after:
                self.locked.add(user)
                status, result = 423, "locked"
            else:
                status, result = 401, "invalid_credentials"

        body = json.dumps({"status": result}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run_scenario(accounts, lock_after, attempts, scenario, records):
    LoginHandler.accounts = dict(accounts)
    LoginHandler.failures = {}
    LoginHandler.locked = set()
    LoginHandler.lock_after = lock_after
    server = ThreadingHTTPServer((HOST, 0), LoginHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    outcomes = []
    try:
        for number, (user, password) in enumerate(attempts, 1):
            conn = http.client.HTTPConnection(HOST, server.server_port, timeout=3)
            payload = json.dumps({"username": user, "password": password})
            conn.request("POST", "/login", payload, {"Content-Type": "application/json"})
            response = conn.getresponse()
            status = response.status
            result = json.loads(response.read())["status"]
            conn.close()
            local, utc = times()
            records.append([local, utc, scenario, user, number, status, result])
            outcomes.append(status)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
    return outcomes


def read_list(name):
    return [line.strip() for line in (WORDLISTS / name).read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")]


def main():
    RESULTS.mkdir(exist_ok=True)
    records = []

    candidates = read_list("bruteforce_candidates.txt")
    first = run_scenario(ACCOUNTS, None, [("ana", p) for p in candidates],
                         "lista_de_senhas_simulada", records)
    assert first == [401, 401, 401, 200]

    spray_users = read_list("spraying_users.txt")
    spray_passwords = read_list("spraying_candidate.txt")
    if len(spray_passwords) != 1:
        raise ValueError("A lista de spraying deve conter uma senha.")
    second = run_scenario(ACCOUNTS, None, [(u, spray_passwords[0]) for u in spray_users],
                          "password_spraying_simulado", records)
    assert second.count(200) == 1

    third = run_scenario(ACCOUNTS, 3,
                         [("carla", "incorreta-" + str(i)) for i in range(1, 5)],
                         "bloqueio_defensivo", records)
    assert third == [401, 401, 423, 423]

    with (RESULTS / "attempts.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp_local", "timestamp_utc", "scenario", "username",
                         "candidate_number", "http_status", "result"])
        writer.writerows(records)

    local, utc = times()
    report = {
        "generated_at_local": local, "timezone": "America/Sao_Paulo",
        "generated_at_utc": utc, "target": "127.0.0.1 (loopback only)",
        "execution": "Simulador HTTP local em Python, sem dependencias externas",
        "attempts_total": len(records),
        "results": {
            "lista_de_senhas": {"attempts": len(first), "status": first,
                                "success_at": first.index(200) + 1},
            "password_spraying": {"accounts": len(second), "accepted": second.count(200)},
            "lockout": {"status": third, "locked": 423 in third}
        },
        "not_tested": ["Kali Linux", "Medusa", "FTP", "SMB", "DVWA", "Metasploitable 2"],
        "validation": "PASS - respostas HTTP observadas conferem com os cenarios"
    }
    (RESULTS / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    lines = [
        "RELATORIO - SIMULADOR LOCAL DE AUTENTICACAO",
        f"Data/hora local (America/Sao_Paulo): {local}",
        f"Data/hora UTC: {utc}",
        "Alvo: 127.0.0.1 (loopback; porta local temporaria)",
        "",
        f"Lista de senhas: {len(first)} tentativas; sucesso na tentativa {first.index(200) + 1}.",
        f"Password spraying: {len(second)} contas testadas; {second.count(200)} autenticacao(oes) aceita(s).",
        f"Bloqueio: respostas HTTP {third}.",
        "",
        "VALIDACAO: PASS.",
        "LIMITACAO: simulacao HTTP local. Nao comprova testes com Medusa, FTP, SMB ou DVWA."
    ]
    (RESULTS / "execution_report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
