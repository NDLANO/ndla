#!/usr/bin/env python3
import platform
import sys

os_name = platform.system()

def linux():
    print("real linux up in here", file=sys.stderr)

def wsl():
    print("wsl up in here", file=sys.stderr)


def macos():
    pass


def windows():
    pass

if os_name == "Linux":
    is_wsl = "microsoft" in platform.uname()[3].lower()
    if is_wsl:
        wsl()
    else:
        linux()
elif os_name == "Darwin":
    macos()
elif os_name == "Windows":
    windows()
else:
    print("Unknown os, assuming linux", file=sys.stderr)
    linux()

