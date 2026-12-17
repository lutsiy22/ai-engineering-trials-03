"""Check the SHA-256 fingerprints from LOCK_LOG.md against the files in this repository.

Run from the repository root:  python verify_fingerprints.py
Each file is read at the git tag where its fingerprint was recorded, and again at HEAD.
"""
import hashlib, subprocess

CHECKS = {
    # Locked 2026-12-17 09:10:13 -0500, before any model saw the task
    'lock-1': {
        'rockfall.py':      '2a39593d80d96a98cb823a1541493e231c2bd9ededd1e2ef9cfb62c75a7ae653',
        'validate.py':      '7f060ea755b3afae01147cf3bbf12eb1ec33a02063c7cd8980c82df21eabfb60',
        'score.py':         '6d036b3b968bf104460d67e494e25fefaf991c796e1a1f73dd11708c11c5fa8c',
        'run_round.py':     'eed6e73072043a0a669a731a866c5f7d8d9105c6b18d591be308e430c4260ae2',
        'prompt_round1.md': '727339c7ab71d11ae85933816eb5b8c414238b8f99316d8e33bd98f3230927f7',
        'prompt_round2.md': '7ff51fda18894766e163ba1e5b55ff5b7b874682e84637abdea94316162d66bf',
        'models.json':      'a1993bf8a6742899db53311dcfcb8d1050af68e234b3a41ca41ebfe4f3eb2fa8',
    },
}
CHECKS['HEAD'] = CHECKS['lock-1']

ok = True
for ref, files in CHECKS.items():
    for name, want in files.items():
        data = subprocess.run(['git', 'show', f'{ref}:engine/{name}'], capture_output=True, check=True).stdout
        got = hashlib.sha256(data).hexdigest()
        good = got == want
        ok &= good
        print(f"{'OK  ' if good else 'FAIL'} {ref:6} {name:17} {got}")
print('\nAll fingerprints match.' if ok else '\nSome fingerprints do NOT match.')
raise SystemExit(0 if ok else 1)
