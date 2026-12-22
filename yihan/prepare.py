"""Apply 依涵RustDesk defaults to a clean recursive checkout before compiling."""
import base64
import os
import sys
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "libs/hbb_common/src/config.rs"


def prepare(host, key, check=False):
    host, key = host.strip().lower(), key.strip()
    if not host or len(host) > 253 or not all(
        re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
        for label in host.split(".")
    ):
        raise ValueError("YIHAN_HOST must be a hostname or IPv4 without a port")
    if len(base64.b64decode(key, validate=True)) != 32:
        raise ValueError("YIHAN_KEY must be the 32-byte id_ed25519.pub in base64")

    if check:
        return
    edits = {}

    def replace(path, old, new):
        source = edits.get(path)
        if source is None:
            source = (ROOT / path).read_text(encoding="utf-8")
        if source.count(old) != 1:
            raise RuntimeError(f"Expected exactly one match in {path}: {old}")
        edits[path] = source.replace(old, new)

    replace(CONFIG,
            "pub static ref DEFAULT_SETTINGS: RwLock<HashMap<String, String>> = Default::default();",
            '''pub static ref DEFAULT_SETTINGS: RwLock<HashMap<String, String>> =
        RwLock::new(HashMap::from([
            ("custom-rendezvous-server".to_owned(), "%s".to_owned()),
            ("relay-server".to_owned(), "%s:21117".to_owned()),
            ("key".to_owned(), "%s".to_owned()),
        ]));''' % (host, host, key))
    # Preserve the upstream service, IPC and permission identifiers.
    replace("flutter/lib/common.dart", "Widget loadLogo() => const _Logo();",
            """Widget loadLogo() => const Padding(
      padding: EdgeInsets.symmetric(vertical: 12, horizontal: 12),
      child: Row(mainAxisSize: MainAxisSize.min, children: [
        Icon(Icons.connected_tv_rounded, color: Color(0xFF3385FF), size: 28),
        SizedBox(width: 8),
        Flexible(child: Text('依涵RustDesk', overflow: TextOverflow.ellipsis,
            style: TextStyle(fontSize: 20, fontWeight: FontWeight.w700))),
      ]),
    );""")
    replace("flutter/lib/main.dart", ": bind.mainGetAppNameSync(),",
            ": '依涵RustDesk',")
    replace("flutter/lib/mobile/pages/home_page.dart",
            "return Text(bind.mainGetAppNameSync());",
            "return const Text('依涵RustDesk');")
    replace("flutter/android/app/src/main/AndroidManifest.xml",
            'android:label="RustDesk"', 'android:label="依涵RustDesk"')
    replace("flutter/windows/runner/main.cpp",
            '  HWND hwnd = ::FindWindowW(getWindowClassName(), app_name.c_str());',
            r'''  if (app_name == L"RustDesk") app_name = L"\u4F9D\u6DB5RustDesk";
  HWND hwnd = ::FindWindowW(getWindowClassName(), app_name.c_str());''')
    replace("flutter/windows/runner/Runner.rc",
            '"FileDescription", "RustDesk Remote Desktop"',
            '"FileDescription", "依涵RustDesk"')
    replace("flutter/windows/runner/Runner.rc",
            '"ProductName", "RustDesk"', '"ProductName", "依涵RustDesk"')
    replace("flutter/macos/Runner/Info.plist", "<key>CFBundleName</key>",
            "<key>CFBundleDisplayName</key>\n\t<string>依涵RustDesk</string>\n\t<key>CFBundleName</key>")
    for path, source in edits.items():
        (ROOT / path).write_bytes(source.encode("utf-8"))


if __name__ == "__main__":
    prepare(os.getenv("YIHAN_HOST") or "rd.zzyihan.cn",
            os.getenv("YIHAN_KEY") or "iQmkPjU0ygs5YkYjK5CQ16tdeLIRRBHvmlkHK2jlK2U=",
            "--check" in sys.argv)
