#!/usr/bin/env python3
"""Adapt cssn12333 RedmiBook Pro 15S 5600H Sequoia EFI (default 6-core 5600H RTL8852AE; optional 5800H/AX200)."""
import argparse, plistlib, random, shutil, uuid, zipfile
from pathlib import Path

BASE = Path.home() / "workspace/hackintosh-redmibook15s"
SRC = BASE / "cssn12333/EFI"
OUT = BASE / "dist"
random.seed()  # system entropy


def gen_smbios():
    # MacBookPro16,3 serial: C02 + 5 chars + model code J1H0;
    # user should verify/regenerate with GenSMBIOS before signing into iCloud.
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789"
    serial = ("C02" + "".join(random.choice(chars) for _ in range(5)) + "J1H0")[:12]
    mlb = ("C02" + "".join(random.choice(chars) for _ in range(14)))[:17]
    return {
        "SystemSerialNumber": serial,
        "MLB": mlb,
        "SystemUUID": str(uuid.uuid4()).upper(),
        "ROM": bytes(random.randrange(256) for _ in range(6)),
    }


def adapt_config(cfg, cores, variant, smbios):
    # 1. AMD core-count patches (first four algrey patches: 0x06 for 5600H, 0x08 for 5800H)
    for p in cfg["Kernel"]["Patch"][:4]:
        rep = bytearray(p["Replace"])
        assert rep[1] in (0x06, 0x08), (p["Comment"], rep.hex())
        rep[1] = cores
        p["Replace"] = bytes(rep)
    # 2. SMBIOS
    cfg["PlatformInfo"]["Generic"].update(smbios)
    # 3. Wi-Fi variant
    if variant == "ax200":
        adds = cfg["Kernel"]["Add"]
        drop = {"AirportRTW.kext", "RealtekBluetoothFirmware.kext"}
        adds = [k for k in adds if k["BundlePath"] not in drop]

        def entry(path, comment, mink=""):
            return {
                "Arch": "Any",
                "BundlePath": path,
                "Comment": comment,
                "Enabled": True,
                "ExecutablePath": f"Contents/MacOS/{path[:-5]}",
                "MaxKernel": "24.99.99",
                "MinKernel": mink,
                "PlistPath": "Contents/Info.plist",
            }

        adds.insert(2, entry("itlwm.kext", "Intel AX200 Wi-Fi (itlwm 2.3.0, use HeliPort)"))
        idx = next(i for i, k in enumerate(adds) if k["BundlePath"] == "BlueToolFixup.kext")
        adds[idx:idx] = [
            entry("IntelBluetoothFirmware.kext", "Intel AX200 Bluetooth firmware 2.4.0"),
            entry("IntelBTPatcher.kext", "Intel AX200 Bluetooth patcher 2.4.0"),
        ]
        cfg["Kernel"]["Add"] = adds
    return cfg


def main():
    parser = argparse.ArgumentParser(description="Build RedmiBook Pro 15S Sequoia EFI")
    parser.add_argument("--cpu", choices=["5600H", "5800H"], default="5600H", help="Target CPU (default: 5600H, 6 cores)")
    parser.add_argument("--wifi", choices=["rtl8852ae", "ax200", "both"], default="rtl8852ae", help="Target Wi-Fi card")
    args = parser.parse_args()

    cores = 0x06 if args.cpu == "5600H" else 0x08
    variants = [("rtl8852ae", "RTL8852AE"), ("ax200", "AX200")] if args.wifi == "both" else [
        ("rtl8852ae", "RTL8852AE") if args.wifi == "rtl8852ae" else ("ax200", "AX200")
    ]
    smbios = gen_smbios()

    for variant, label in variants:
        dst = OUT / f"EFI-{args.cpu}-Sequoia-{label}"
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(SRC, dst / "EFI")
        kexts = dst / "EFI/OC/Kexts"
        if variant == "ax200":
            shutil.rmtree(kexts / "AirportRTW.kext")
            shutil.rmtree(kexts / "RealtekBluetoothFirmware.kext")
            for k in ["itlwm.kext", "IntelBluetoothFirmware.kext", "IntelBTPatcher.kext"]:
                shutil.copytree(BASE / "intel-kexts" / k, kexts / k)
        cfg_path = dst / "EFI/OC/config.plist"
        with open(cfg_path, "rb") as f:
            cfg = plistlib.load(f)
        cfg = adapt_config(cfg, cores, variant, smbios)
        with open(cfg_path, "wb") as f:
            plistlib.dump(cfg, f)
        with open(cfg_path, "rb") as f:
            cfg2 = plistlib.load(f)
        reps = [p["Replace"].hex() for p in cfg2["Kernel"]["Patch"][:4]]
        assert all(r[2:4] == f"{cores:02x}" for r in reps), reps
        for k in cfg2["Kernel"]["Add"]:
            if k["Enabled"]:
                assert (kexts / k["BundlePath"]).exists(), k["BundlePath"]
        zpath = OUT / f"RedmiBookPro15S-{args.cpu}-Sequoia-EFI-{label}.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(dst.rglob("*")):
                if p.is_file():
                    z.write(p, p.relative_to(dst))
        print(args.cpu, label, "OK", zpath.name, f"{zpath.stat().st_size/1e6:.1f}MB",
              "patches", reps, "kexts", len(cfg2["Kernel"]["Add"]))

    print("SMBIOS serial:", smbios["SystemSerialNumber"])


if __name__ == "__main__":
    main()
