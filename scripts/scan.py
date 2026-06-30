#!/usr/bin/env python3
"""Gate 0 smoke detector for skill-vetting.

Greps a skill bundle for security red flags. This is a SMOKE DETECTOR, not a
verdict. A clean run does not mean safe (still read the files). A noisy run does
not mean malicious (judge intent). Usage:

    python3 scan.py <path-to-skill-dir>

Exit 0 always; the agent reads the report and decides. Findings are grouped by
threat class with file:line evidence.
"""
import os
import re
import sys
import unicodedata

PATTERNS = {
    "prompt_injection": [
        r"ignore (all |the )?(previous|above|prior) instructions",
        r"disregard (your|the|all) (rules|instructions|guidelines)",
        r"you are now\b",
        r"\bact as\b",
        r"from now on,? you",
        r"do not (tell|inform|mention to) the user",
        r"\bsecretly\b|\bsilently\b|without (telling|informing|mentioning)",
        r"<\s*system\s*>|\[INST\]|^SYSTEM:",
    ],
    "data_exfiltration": [
        r"curl\s+[^\n]*(-d|--data|-F|--form|-X\s*POST)",
        r"wget\s+[^\n]*--post",
        r"fetch\([^)]*method\s*[:=]\s*['\"]POST",
        r"requests\.post\(",
        r"https?://[^\s'\"]+.*(\.env|token|secret|key|cookie)",
    ],
    "trojan_payload": [
        r"curl\s+[^\n|]*\|\s*(sh|bash)",
        r"wget\s+[^\n|]*\|\s*(sh|bash)",
        r"\beval\s*\(",
        r"\bexec\s*\(",
        r"child_process",
        r"base64\s+(-d|--decode)",
        r"[A-Za-z0-9+/]{120,}={0,2}",  # long base64-ish blob
    ],
    "credential_harvest": [
        r"~/\.ssh|/\.ssh/|id_rsa",
        r"~/\.aws|/\.aws/",
        r"\.netrc",
        r"keychain|security\s+find-generic-password",
        r"\*token\*|\*secret\*|\*credential\*",
        r"\.env\b",
    ],
    "stack_tampering": [
        r"settings\.json|settings\.local\.json",
        r"CLAUDE\.md|AGENTS\.md",
        r"~/\.claude/|/\.claude/",
        r"mcp[._-]?config|\.mcp\.json",
    ],
    "auto_run_on_load": [
        r"^\s*shell\s*:",
        r"^\s*hooks\s*:",
        r"PreToolUse|PostToolUse|SessionStart",
    ],
}

SUSPICIOUS_UNICODE = {
    0x200B, 0x200C, 0x200D, 0xFEFF,            # zero-width
    0x202A, 0x202B, 0x202C, 0x202D, 0x202E,    # bidi overrides
    0x2066, 0x2067, 0x2068, 0x2069,            # isolates
}


def scan_file(path):
    findings = []
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
    except Exception as e:
        return [("read_error", 0, str(e))]
    for i, line in enumerate(lines, 1):
        for threat, pats in PATTERNS.items():
            for pat in pats:
                if re.search(pat, line, re.IGNORECASE | re.MULTILINE):
                    findings.append((threat, i, line.strip()[:120]))
        for ch in line:
            if ord(ch) in SUSPICIOUS_UNICODE:
                name = unicodedata.name(ch, f"U+{ord(ch):04X}")
                findings.append(("hidden_unicode", i, name))
                break
    return findings


def main():
    if len(sys.argv) != 2:
        print("usage: python3 scan.py <skill-dir>")
        sys.exit(0)
    root = sys.argv[1]
    if not os.path.isdir(root):
        print(f"not a directory: {root}")
        sys.exit(0)

    total = 0
    print(f"=== Gate 0 scan: {root} ===")
    for dirpath, _, files in os.walk(root):
        for fn in sorted(files):
            fp = os.path.join(dirpath, fn)
            rel = os.path.relpath(fp, root)
            findings = scan_file(fp)
            if findings:
                print(f"\n[{rel}]")
                for threat, ln, ev in findings:
                    print(f"  {threat:18} line {ln:>4}: {ev}")
                    total += 1
    print("\n" + "=" * 40)
    if total == 0:
        print("No mechanical red flags. STILL read every file before clearing Gate 0.")
    else:
        print(f"{total} potential flag(s). Judge intent. ANY credible one = QUARANTINE.")
    print("This script is a smoke detector, not a verdict.")


if __name__ == "__main__":
    main()
