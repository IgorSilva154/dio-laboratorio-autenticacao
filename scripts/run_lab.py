#!/usr/bin/env python3
"""Run a self-contained authentication lab bound exclusively to 127.0.0.1.

This is an educational HTTP authentication simulator. It does NOT implement FTP,
SMB, DVWA, Medusa, or a real vulnerable operating-system service.
Only Python's standard library is required.
"""
from __future__ import annotations

import csv
import json
import platform
import sys
import threading
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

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


class AuthState:
    def __init__(self, accounts: dict[str, str], lockout_threshold: int | None = None):
        self.accounts = accounts.copy()
        self.lockout_threshold = lockout_threshold
        self.failures: dict[str, int] = {}
        self.locked: set[str] = set()
        self.request_count = 0
        self.lock = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    server_version = "LocalAuthLab/1.0"

    def log_message(self, *_: Any) -> None:
        # Keep service diagnostics out of the evidence; the client records results.
        return

    def _send(self, status: int, body: dict[str, str]) -> None:
        payload = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/health":
            self._send(200, {"status": "ok", "service": "local-auth-simulator"})
        else:
            self._send(404, {"status": "not_found"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/login":
            self._send(404, {"status": "not_found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 4096:
                self._send(400, {"status": "invalid_request"})
                return
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            username = str(data.get("username", ""))
            password = str(data.get("password", ""))
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
            self._send(400, {"status": "invalid_request"})
            return

        state: AuthState = self.server.auth_state  # type: ignore[attr-defined]
        with state.lock:
            state.request_count += 1
            if username in state.locked:
                self._send(423, {"status": "locked", "message": "Acesso temporariamente bloqueado"})
                return

            if username in state.accounts and state.accounts[username] == password:
                self._send(200, {"status": "authenticated", "message": "Autenticacao aceita"})
                return

            state.failures[username] = state.failures.get(username, 0) + 1
            if state.lockout_threshold is not None and state.failures[username] >= state.lockout_threshold:
                state.locked.add(username)
                self._send(423, {"status": "locked", "message": "Acesso temporariamente bloqueado"})
            else:
                # Same response for unknown user and wrong password to avoid enumeration.
                self._send(401, {"status": "invalid_credentials", "message": "Usuario ou senha invalidos"})


def start_server(lockout_threshold: int | None = None):
    state = AuthState(ACCOUNTS, lockout_threshold)
    server = ThreadingHTTPServer((HOST, 0), Handler)
    server.auth_state = state  # type: ignore[attr-defined]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread, f"http://{HOST}:{server.server_port}"


def post_login(base_url: str, username: str, password: str) -> tuple[int, str]:
    payload = json.dumps({"username": username, "password": password}).encode("utf-8")
    request = Request(
        f"{base_url}/login",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=3) as response:
            body = json.loads(response.read().decode("utf-8"))
            return response.status, body.get("status", "unknown")
    except HTTPError as exc:
        try:
            body = json.loads(exc.read().decode("utf-8"))
            result = body.get("status", "http_error")
        except (ValueError, json.JSONDecodeError):
            result = "http_error"
        return exc.code, result
    except URLError as exc:
        raise RuntimeError(f"Falha ao conectar ao simulador local: {exc}") from exc


def timestamp_pair() -> tuple[str, str]:
    """Return the current time in Sao Paulo and UTC, both with explicit offsets."""
    instant = datetime.now(timezone.utc)
    try:
        local = instant.astimezone(ZoneInfo("America/Sao_Paulo"))
    except ZoneInfoNotFoundError:
        # Windows may not include the IANA timezone database by default.
        # Sao Paulo currently uses UTC-03:00; use that offset if zone data is absent.
        local = instant.astimezone(timezone(timedelta(hours=-3)))
    return local.isoformat(timespec="seconds"), instant.isoformat(timespec="seconds")


def read_lines(path: Path) -> list[str]:
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")]


def main() -> int:
    RESULTS.mkdir(exist_ok=True)
    attempts: list[dict[str, Any]] = []
    summaries: list[dict[str, Any]] = []

    # Scenario 1: a targeted password-list test against the intentionally weak lab profile.
    passwords = read_lines(WORDLISTS / "bruteforce_candidates.txt")
    server, thread, base = start_server()
    try:
        success_at = None
        for index, password in enumerate(passwords, start=1):
            code, result = post_login(base, "ana", password)
            local_time, utc_time = timestamp_pair()
            attempts.append({"timestamp_local": local_time, "timestamp_utc": utc_time,
                             "scenario": "brute_force_simulado", "username": "ana",
                             "candidate_number": index, "http_status": code, "result": result})
            if code == 200:
                success_at = index
                break
        summaries.append({"scenario": "brute_force_simulado", "attempts": index,
                          "success": success_at is not None, "successful_attempt_number": success_at,
                          "http_target": "127.0.0.1 (porta efemera)",
                          "interpretation": "Senha de laboratorio encontrada na lista de teste."})
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)

    # Scenario 2: one candidate password checked against several synthetic accounts.
    spray_passwords = read_lines(WORDLISTS / "spraying_candidate.txt")
    if len(spray_passwords) != 1:
        raise ValueError("spraying_candidate.txt deve conter exatamente uma senha de laboratorio")
    spray_password = spray_passwords[0]
    usernames = read_lines(WORDLISTS / "spraying_users.txt")
    server, thread, base = start_server()
    try:
        hits = []
        for index, username in enumerate(usernames, start=1):
            code, result = post_login(base, username, spray_password)
            local_time, utc_time = timestamp_pair()
            attempts.append({"timestamp_local": local_time, "timestamp_utc": utc_time,
                             "scenario": "password_spraying_simulado", "username": username,
                             "candidate_number": index, "http_status": code, "result": result})
            if code == 200:
                hits.append(username)
        summaries.append({"scenario": "password_spraying_simulado", "attempts": len(usernames),
                          "successful_accounts": hits, "success_count": len(hits),
                          "interpretation": "Uma mesma senha de laboratorio foi testada em varias contas."})
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)

    # Scenario 3: defensive control, lock the account after three failed attempts.
    server, thread, base = start_server(lockout_threshold=3)
    try:
        bad_candidates = ["incorreta-1", "incorreta-2", "incorreta-3", "incorreta-4"]
        observed = []
        for index, password in enumerate(bad_candidates, start=1):
            code, result = post_login(base, "carla", password)
            local_time, utc_time = timestamp_pair()
            attempts.append({"timestamp_local": local_time, "timestamp_utc": utc_time,
                             "scenario": "bloqueio_defensivo", "username": "carla",
                             "candidate_number": index, "http_status": code, "result": result})
            observed.append(code)
        summaries.append({"scenario": "bloqueio_defensivo", "attempts": len(bad_candidates),
                          "http_status_sequence": observed, "account_locked": 423 in observed,
                          "interpretation": "O simulador bloqueou a conta ao atingir o limite de falhas."})
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)

    # Verify the actual outcomes so the script fails rather than emitting misleading evidence.
    assert summaries[0]["success"] is True and summaries[0]["successful_attempt_number"] == 4
    assert summaries[1]["success_count"] == 1 and summaries[1]["successful_accounts"] == ["bruno"]
    assert summaries[2]["http_status_sequence"] == [401, 401, 423, 423]

    csv_path = RESULTS / "attempts.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["timestamp_local", "timestamp_utc", "scenario", "username",
                        "candidate_number", "http_status", "result"],
        )
        writer.writeheader()
        writer.writerows(attempts)

    generated_local, generated_utc = timestamp_pair()
    report = {
        "generated_at_local": generated_local,
        "timezone": "America/Sao_Paulo",
        "generated_at_utc": generated_utc,
        "execution_environment": "Simulador HTTP local feito com a biblioteca padrao do Python",
        "host_platform": platform.platform(),
        "python_version": sys.version.split()[0],
        "target": "127.0.0.1 only; loopback interface; ephemeral local port",
        "real_protocols_tested": ["HTTP local simulator"],
        "not_tested": ["FTP", "SMB", "DVWA", "Kali Linux", "Medusa", "Metasploitable 2"],
        "attempts_total": len(attempts),
        "scenarios": summaries,
        "validation": "PASS - assertions matched the observed HTTP responses",
        "limitations": "Results are real for this local simulator only and must not be described as Medusa/FTP/SMB/DVWA results.",
    }
    (RESULTS / "summary.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    lines = [
        "RELATORIO DE EXECUCAO - LABORATORIO LOCAL DE AUTENTICACAO",
        f"Data/hora local (America/Sao_Paulo): {generated_local}",
        f"Data/hora UTC: {generated_utc}",
        "Alvo: 127.0.0.1 (loopback; porta local efemera)",
        f"Ambiente: {platform.platform()}",
        f"Python: {sys.version.split()[0]}",
        "Ferramenta: script Python com biblioteca padrao (urllib/http.server)",
        "",
        "CENARIO 1 - TESTE DE LISTA DE SENHAS (SIMULADO)",
        f"Tentativas realizadas: {summaries[0]['attempts']}",
        f"Credencial de laboratorio encontrada: {'SIM' if summaries[0]['success'] else 'NAO'}",
        f"Numero da tentativa bem-sucedida: {summaries[0]['successful_attempt_number']}",
        "",
        "CENARIO 2 - PASSWORD SPRAYING (SIMULADO)",
        f"Contas testadas: {summaries[1]['attempts']}",
        f"Autenticacoes aceitas: {summaries[1]['success_count']}",
        f"Conta(s) de laboratorio: {', '.join(summaries[1]['successful_accounts']) or 'nenhuma'}",
        "",
        "CENARIO 3 - CONTROLE DEFENSIVO (BLOQUEIO)",
        f"Codigos HTTP observados: {summaries[2]['http_status_sequence']}",
        f"Conta bloqueada: {'SIM' if summaries[2]['account_locked'] else 'NAO'}",
        "",
        "VALIDACAO: PASS - os resultados observados corresponderam aos cenarios programados.",
        "LIMITACAO: esta execucao usa um simulador HTTP local. Nao testa FTP, SMB, DVWA, Kali ou Medusa.",
    ]
    (RESULTS / "execution_report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\n".join(lines))
    print(f"\nArquivos gerados: {csv_path.relative_to(ROOT)}, results/summary.json, results/execution_report.txt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
