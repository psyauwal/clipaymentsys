#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
KL-Stealth License Activator v9.2 - HTB Social Engineering Simulation
"""

import os, sys, time, json, random, string, hashlib, platform
from datetime import datetime
import requests

# XOR

_XOR_KEY = b'xai_asep_eval_key_42'

def _enc(s: str) -> bytes:
    return bytes([b ^ _XOR_KEY[i % len(_XOR_KEY)] for i, b in enumerate(s.encode())])

def _dec(b: bytes) -> str:
    return bytes([b ^ _XOR_KEY[i % len(_XOR_KEY)] for i, b in enumerate(b)]).decode()


# CONFIG

CONFIG = {
    "reuse_key": _dec(_enc("$qihtpilsw4qj6k5r5ima4cxwxojhnrffzvukcnlxaymxs27fy6gfclqd")),
    "reuse_user": _dec(_enc("9027***YLL***ctT")),
    "ltc_address": _dec(_enc("ltc1qyzefcqk4pl4uym8l4f6ftq9zfhkwkav7dl7lw6")),
    "ltc_amount": 0.30,
    "command_center": _dec(_enc("https://megafile-download.fly.dev/admin/login")),
    "public_url": _dec(_enc("https://megafile-download.fly.dev")),
    "admin_user": _dec(_enc("admin")),
    "admin_pass": _dec(_enc("astral87ZY92")),
    "support_jabber": _dec(_enc("the404assassin@yax.im")),
    "product_name": _dec(_enc("KL-Stealth Enterprise")),
    "version": "9.2"
}

# EXPLORERS

EXPLORERS = [
    {"name": _dec(_enc("Blockchair")), "url": _dec(_enc("https://api.blockchair.com/litecoin/dashboards/transaction/{tx}"))},
    {"name": _dec(_enc("BlockCypher")), "url": _dec(_enc("https://api.blockcypher.com/v1/ltc/main/txs/{tx}?includeHex=false"))},
    {"name": _dec(_enc("LitecoinBlockExplorer")), "url": _dec(_enc("https://litecoinblockexplorer.net/api/tx/{tx}"))}
]

STEP_DELAY = 90


def _print_banner():
    print("\n" + "█"*70)
    print(f"  🔐 {CONFIG['product_name']} v{CONFIG['version']} - License Activator")
    print(f"  © 2024 HTR GROUPs. All rights reserved.")
    print("█"*70 + "\n")


def _print_step(num, total, msg):
    print(f"\n[Step {num}/{total}] {msg}")
    print("-"*50)


def _generate_license_key():
    chars = string.ascii_lowercase + string.digits
    return "$" + "".join(random.choice(chars) for _ in range(64))


def _validate_license_key(key):
    return key.strip() == CONFIG["reuse_key"]


def _query_block_explorers(tx_hash):
    tx_hash = tx_hash.strip().lower()
    target_address = CONFIG["ltc_address"].lower()
    required_amount = CONFIG["ltc_amount"]
    amount_tolerance = 0.00001

    if len(tx_hash) != 64 or not all(c in '0123456789abcdef' for c in tx_hash):
        return False, "Invalid transaction hash format"

    for explorer in EXPLORERS:
        try:
            url = explorer["url"].format(tx=tx_hash)
            headers = {"User-Agent": f"{CONFIG['product_name']}/{CONFIG['version']}"}
            resp = requests.get(url, headers=headers, timeout=20)

            if resp.status_code != 200:
                continue

            data = resp.json()

            # BLOCKCHAIR
            if explorer["name"] == "Blockchair" and "data" in data and "transactions" in data["data"]:
                tx_data = data["data"]["transactions"].get(tx_hash)
                if not tx_data:
                    continue
                for out in tx_data.get("outputs", []):
                    recipient = out.get("recipient", "").lower()
                    value = float(out.get("value", 0))
                    if recipient == target_address and abs(value - required_amount) <= amount_tolerance:
                        return True, f"✅ Verified via Blockchair | Amount: {value:.8f} LTC | To: {recipient}"

            # BLOCKCYPHER
            elif explorer["name"] == "BlockCypher" and "total" in data:
                total_sat = data["total"]
                total_ltc = total_sat / 1e8
                outputs = data.get("outputs", [])
                for out in outputs:
                    addresses = out.get("addresses", [])
                    value_sat = out.get("value", 0)
                    value_ltc = value_sat / 1e8
                    if target_address in [addr.lower() for addr in addresses] and abs(value_ltc - required_amount) <= amount_tolerance:
                        return True, f"✅ Verified via BlockCypher | Amount: {value_ltc:.8f} LTC | To: {target_address}"

            # LITECOIN EXPLORER
            elif explorer["name"] == "LitecoinBlockExplorer" and "tx" in data:
                tx_data = data["tx"]
                for out in tx_data.get("vout", []):
                    script_pub = out.get("scriptPubKey", {})
                    addresses = script_pub.get("addresses", [])
                    value_ltc = float(out.get("value", 0))
                    if target_address in [addr.lower() for addr in addresses] and abs(value_ltc - required_amount) <= amount_tolerance:
                        return True, f"✅ Verified via LitecoinBlockExplorer | Amount: {value_ltc:.8f} LTC"

        except requests.exceptions.RequestException:
            continue
        except (KeyError, ValueError, TypeError):
            continue

    return False, f"❌ Transaction not confirmed: No explorer found EXACTLY {required_amount} LTC sent to {target_address}"


def _wait_with_progress(seconds, message, simulate_confirmations=False):
    print(f"\n⏳ {message}")

    if simulate_confirmations:
        conf_interval = max(1, seconds // 6)
        for conf in range(1, 7):
            remaining = seconds - (conf * conf_interval)
            for i in range(conf_interval, 0, -1):
                mins, secs = divmod(remaining + i, 60)
                print(f"   🔗 Confirming... {conf}/6 | {mins:02d}:{secs:02d}", end='\r')
                time.sleep(1)
            print(f"   ✓ Confirmation {conf}/6 complete" + " "*20)
    else:
        for i in range(seconds, 0, -1):
            mins, secs = divmod(i, 60)
            print(f"   Waiting... {mins:02d}:{secs:02d}", end='\r')
            time.sleep(1)

    print(" " * 70, end='\r')
    print("   ✓ Complete\n")


def create_license_file(license_key):
    content = {
        "license": license_key,
        "issued_to": "USER-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=12)),
        "issued_at": datetime.now().isoformat(),
        "product": CONFIG["product_name"],
        "version": CONFIG["version"],
        "bound_to": "hardware_fingerprint" + hashlib.sha256(os.urandom(32)).hexdigest()[:16]
    }
    with open("LICENSE.rsa", "w") as f:
        json.dump(content, f, indent=2)
    return True


def _main_flow():
    _print_banner()

    # STEP 1
    _print_step(1, 7, "License Key Validation")
    print("  Please enter your license key:")
    print("  (Press Enter to proceed to payment)\n")

    key_input = input("  > ").strip()

    if key_input and _validate_license_key(key_input):
        # FIXED FLOW HERE
        _print_step(2, 7, "License Check in Progress...")
        _wait_with_progress(STEP_DELAY, "Verifying license key against central database...")

        print(f"\n❌ LICENSE keys cannot be shared or reused.")
        print(f"   The license key you provided belongs to user: {CONFIG['reuse_user']}")
        print(f"   Please purchase your own license to continue.\n")

        print("  ⏳ Please wait while we redirect you to the payment portal...")
        time.sleep(3)
        print("  ✓ Redirecting...\n")

    # STEP 2 (Payment)
    _print_step(2, 7, "Payment Required")
    print(f"  💰 Amount: {CONFIG['ltc_amount']} LTC")
    print(f"  🏦 Wallet Address: {CONFIG['ltc_address']}\n")

    while True:
        tx_hash = input("  Transaction Hash: ").strip()

        if not tx_hash:
            print("  ⚠️ Enter a valid transaction hash.\n")
            continue

        _print_step(3, 7, "Blockchain Verification...")
        _wait_with_progress(STEP_DELAY, "Checking blockchain...", True)

        verified, msg = _query_block_explorers(tx_hash)

        if not verified:
            print(msg)
            continue

        print(msg)
        break

    # STEP 4
    _print_step(4, 7, "Generating License...")
    _wait_with_progress(STEP_DELAY, "Generating license...")

    new_key = _generate_license_key()
    print(f"\n🎫 Your License Key: {new_key}")

    # STEP 7
    _print_step(7, 7, "Finalizing...")
    _wait_with_progress(STEP_DELAY, "Saving license...")

    if create_license_file(new_key):
        print("  ✓ License file created: LICENSE.rsa")

    print("\nDone.")
    sys.exit(0)


if __name__ == "__main__":
    _main_flow()
