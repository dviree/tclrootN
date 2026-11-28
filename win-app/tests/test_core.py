"""Enhetstester för Windows-kärnlogiken (ingen hårdvara krävs).

Kör:  python -m pytest win-app/tests   (eller)   python win-app/tests/test_core.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tclroot import device, runner  # noqa: E402


def test_parse_adb_devices():
    out = "List of devices attached\nABC123\tdevice\nDEF456\toffline\n"
    assert device.parse_adb_devices(out) == ["ABC123"]


def test_parse_adb_devices_empty():
    assert device.parse_adb_devices("List of devices attached\n\n") == []


def test_parse_fastboot_devices():
    assert device.parse_fastboot_devices("XYZ999\tfastboot\n") == ["XYZ999"]


def test_parse_getvar():
    out = "unlocked: yes\nfinished. total time: 0.001s"
    assert device.parse_getvar(out, "unlocked") == "yes"


def test_is_unlocked():
    assert device.is_unlocked("unlocked: yes") is True
    assert device.is_unlocked("unlocked: no") is False
    assert device.is_unlocked("something else") is None


def test_parse_getprop():
    out = "[ro.product.model]: [NXTPAPER 11 Plus]\n[ro.board.platform]: [mt6789]\n"
    props = device.parse_getprop(out)
    assert props["ro.product.model"] == "NXTPAPER 11 Plus"
    assert props["ro.board.platform"] == "mt6789"


def test_guess_platform_mediatek():
    assert device.guess_platform({"ro.board.platform": "mt6789"}) == "mediatek"


def test_guess_platform_qualcomm():
    assert device.guess_platform({"ro.board.platform": "sm6375"}) == "qualcomm"


def test_guess_platform_unknown():
    assert device.guess_platform({"ro.board.platform": "exynos"}) == "unknown"


def test_format_command_quotes():
    assert runner.format_command(["fastboot", "flash", "boot", "my file.img"]) == \
        'fastboot flash boot "my file.img"'


def test_run_missing_command():
    res = runner.run(["definitely-not-a-real-binary-xyz"])
    assert res.returncode == 127
    assert not res.ok


def test_run_echo():
    # 'cmd /c echo' pa Windows, 'echo' pa övriga – bada skriver 'hej'.
    cmd = ["cmd", "/c", "echo", "hej"] if os.name == "nt" else ["echo", "hej"]
    res = runner.run(cmd)
    assert res.ok
    assert "hej" in res.output


if __name__ == "__main__":
    import traceback

    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for fn in fns:
        try:
            fn()
            print(f"ok   {fn.__name__}")
        except Exception:
            failed += 1
            print(f"FAIL {fn.__name__}")
            traceback.print_exc()
    print(f"\n{len(fns) - failed}/{len(fns)} tester godkända")
    sys.exit(1 if failed else 0)
