from gi.repository import Nautilus, GObject, Notify
import configparser
import os
import shutil
import subprocess
import time
import urllib.parse
import zipfile

NOTIFY_APP = "Share via Telegram"
CACHE_DIR = os.path.expanduser("~/.cache/share-to-telegram")
CONFIG_PATH = os.path.expanduser("~/.config/share-to-telegram/config.ini")

TELEGRAM_CANDIDATES = [
    "telegram-desktop",
    "Telegram",
    "org.telegram.desktop",
]

class ShareToTelegramExtension(GObject.GObject, Nautilus.MenuProvider):
    def __init__(self):
        super().__init__()
        Notify.init(NOTIFY_APP)

    def get_file_items(self, *args):
        files = args[-1]
        if not files:
            return []

        item = Nautilus.MenuItem(
            name="ShareToTelegramExtension::share",
            label="Share via Telegram",
            tip="Share selected files via Telegram Desktop",
        )
        item.connect("activate", self.on_activate, files)
        return [item]

    def get_background_items(self, *args):
        return []

    def on_activate(self, menu, files):
        paths = [self._uri_to_path(f.get_uri()) for f in files]
        paths = [p for p in paths if p]

        if not paths:
            self._notify_error("No valid files selected")
            return

        telegram = self._find_telegram()
        if not telegram:
            self._notify_error(
                "Telegram Desktop not found. Set telegram_path in "
                f"{CONFIG_PATH}"
            )
            return

        try:
            send_path = self._prepare_send_path(paths)
        except OSError as exc:
            self._notify_error(str(exc))
            return

        subprocess.Popen([telegram, "-sendpath", send_path])

    def _prepare_send_path(self, paths):
        if len(paths) == 1 and os.path.isfile(paths[0]):
            return paths[0]

        archive_path = self._create_archive(paths)
        self._cleanup_old_archives()
        return archive_path

    def _create_archive(self, paths):
        os.makedirs(CACHE_DIR, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        archive_path = os.path.join(CACHE_DIR, f"shared_{timestamp}.zip")

        with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in paths:
                if os.path.isfile(path):
                    self._add_file_to_archive(archive, path, os.path.basename(path))
                elif os.path.isdir(path):
                    self._add_directory_to_archive(archive, path)
                else:
                    raise OSError(f"Path not found: {path}")

        if os.path.getsize(archive_path) == 0:
            os.remove(archive_path)
            raise OSError("Nothing to share: selection is empty")

        return archive_path

    def _add_file_to_archive(self, archive, file_path, arcname):
        archive.write(file_path, arcname)

    def _add_directory_to_archive(self, archive, directory):
        for root, _, files in os.walk(directory):
            for filename in files:
                full_path = os.path.join(root, filename)
                arcname = os.path.relpath(full_path, directory)
                archive.write(full_path, arcname)

    def _cleanup_old_archives(self, max_age_seconds=86400):
        if not os.path.isdir(CACHE_DIR):
            return

        cutoff = time.time() - max_age_seconds
        for name in os.listdir(CACHE_DIR):
            if not name.endswith(".zip"):
                continue
            path = os.path.join(CACHE_DIR, name)
            try:
                if os.path.getmtime(path) < cutoff:
                    os.remove(path)
            except OSError:
                pass

    def _find_telegram(self):
        configured = self._read_configured_telegram_path()
        if configured:
            return configured

        for name in TELEGRAM_CANDIDATES:
            path = shutil.which(name)
            if path:
                return path

        for path in self._default_telegram_paths():
            if os.path.isfile(path) and os.access(path, os.X_OK):
                return path

        return None

    def _read_configured_telegram_path(self):
        if not os.path.isfile(CONFIG_PATH):
            return None

        config = configparser.ConfigParser()
        config.read(CONFIG_PATH)
        path = config.get("telegram", "telegram_path", fallback="").strip()
        if path and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
        return None

    def _default_telegram_paths(self):
        home = os.path.expanduser("~")
        return [
            "/usr/bin/telegram-desktop",
            "/usr/local/bin/telegram-desktop",
            "/snap/bin/telegram-desktop",
            "/var/lib/flatpak/exports/bin/org.telegram.desktop",
            os.path.join(home, ".local/share/TelegramDesktop/Telegram"),
        ]

    def _uri_to_path(self, uri):
        if not uri or not uri.startswith("file://"):
            return None
        return urllib.parse.unquote(uri[7:])

    def _notify_error(self, message):
        notification = Notify.Notification.new(NOTIFY_APP, message, "dialog-error")
        notification.show()
