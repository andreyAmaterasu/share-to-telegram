# Share via Telegram Extension for GNOME

GNOME Nautilus extension that adds **Share via Telegram** to the right-click menu.

## Technologies

- Python

## Supported file managers

- Nautilus

## How it works

| Selection | Behavior |
|-----------|----------|
| One file | Sent directly via Telegram Desktop `-sendpath` |
| Multiple files | Archived to a zip, then sent |
| One folder | Folder contents archived to a zip, then sent |

Telegram opens its **Choose recipient** UI so you can pick the chat.

You can share files in these ways:

- Right-click one file → Share via Telegram → Select recipient
- Select multiple files → Share via Telegram → Select recipient (files are archived and sent)
- Right-click one folder → Share via Telegram → Select recipient (folder contents are archived and sent)

## Install

```bash
./install.sh
nautilus -q
```

If Telegram is not found automatically, set the path in `~/.config/share-to-telegram/config.ini`:

```ini
[telegram]
telegram_path = /path/to/Telegram
```

## Dependencies

- `nautilus-python` (GNOME Nautilus Python bindings)
- `libnotify` (error notifications)
- Telegram Desktop installed on the system

## Cache

Archives are stored in `~/.cache/share-to-telegram/` and cleaned up after 24 hours.
