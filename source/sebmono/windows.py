"""Register per-user or machine fonts after file publication on Windows."""


def register(changes, system):
    import ctypes
    import winreg

    hive = winreg.HKEY_LOCAL_MACHINE if system else winreg.HKEY_CURRENT_USER
    key = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"
    with winreg.CreateKeyEx(
        hive, key, access=winreg.KEY_READ | winreg.KEY_WRITE
    ) as fonts:
        undo = []
        try:
            for change in changes:
                if change.target.suffix.lower() != ".ttf":
                    continue
                name = change.target.stem + " (TrueType)"
                target = change.target.name if system else str(change.target)
                try:
                    old = winreg.QueryValueEx(fonts, name)
                except FileNotFoundError:
                    old = None
                if old and old[0] != target:
                    raise ValueError(
                        f"Existing registration for {name} points to {old[0]}"
                    )
                if change.source is None:
                    if not old:
                        continue
                    winreg.DeleteValue(fonts, name)
                else:
                    winreg.SetValueEx(fonts, name, 0, winreg.REG_SZ, target)
                undo.append((name, old))
        except BaseException:
            for name, old in reversed(undo):
                if old:
                    winreg.SetValueEx(fonts, name, 0, old[1], old[0])
                else:
                    winreg.DeleteValue(fonts, name)
            raise
    # Notify applications without hanging on unresponsive windows.
    ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001D, 0, 0, 2, 2000, None)
