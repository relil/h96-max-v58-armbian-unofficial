# Build profiles

All profiles target arm64, Linux 7.3.6, and U-Boot v2026.10.
Desktop profiles accept minimal, mid, and full application tiers.
The default desktop tier is mid.
Server profiles contain no desktop.
Forky uses Debian testing. Xmonad carries the upstream unsupported status.

| Profile | Desktop | Status |
|---|---|---|
| `h96-v58-ubuntu-noble-budgie` | budgie | community |
| `h96-v58-ubuntu-noble-cinnamon` | cinnamon | supported |
| `h96-v58-ubuntu-noble-enlightenment` | enlightenment | community |
| `h96-v58-ubuntu-noble-gnome` | gnome | supported |
| `h96-v58-ubuntu-noble-i3-wm` | i3-wm | community |
| `h96-v58-ubuntu-noble-kde-plasma` | kde-plasma | supported |
| `h96-v58-ubuntu-noble-lxqt` | lxqt | community |
| `h96-v58-ubuntu-noble-mate` | mate | community |
| `h96-v58-ubuntu-noble-xfce` | xfce | supported |
| `h96-v58-ubuntu-noble-xmonad` | xmonad | unsupported |
| `h96-v58-ubuntu-noble-server` | server | server |
| `h96-v58-ubuntu-noble-minimal` | minimal server | server |
| `h96-v58-ubuntu-resolute-cinnamon` | cinnamon | supported |
| `h96-v58-ubuntu-resolute-enlightenment` | enlightenment | community |
| `h96-v58-ubuntu-resolute-gnome` | gnome | supported |
| `h96-v58-ubuntu-resolute-i3-wm` | i3-wm | community |
| `h96-v58-ubuntu-resolute-kde-plasma` | kde-plasma | supported |
| `h96-v58-ubuntu-resolute-mate` | mate | community |
| `h96-v58-ubuntu-resolute-xfce` | xfce | supported |
| `h96-v58-ubuntu-resolute-xmonad` | xmonad | unsupported |
| `h96-v58-ubuntu-resolute-server` | server | server |
| `h96-v58-ubuntu-resolute-minimal` | minimal server | server |
| `h96-v58-debian-trixie-budgie` | budgie | community |
| `h96-v58-debian-trixie-cinnamon` | cinnamon | supported |
| `h96-v58-debian-trixie-enlightenment` | enlightenment | community |
| `h96-v58-debian-trixie-gnome` | gnome | supported |
| `h96-v58-debian-trixie-i3-wm` | i3-wm | community |
| `h96-v58-debian-trixie-kde-plasma` | kde-plasma | supported |
| `h96-v58-debian-trixie-lxqt` | lxqt | community |
| `h96-v58-debian-trixie-mate` | mate | community |
| `h96-v58-debian-trixie-xfce` | xfce | supported |
| `h96-v58-debian-trixie-xmonad` | xmonad | unsupported |
| `h96-v58-debian-trixie-server` | server | server |
| `h96-v58-debian-trixie-minimal` | minimal server | server |
| `h96-v58-debian-forky-cinnamon` | cinnamon | supported |
| `h96-v58-debian-forky-enlightenment` | enlightenment | community |
| `h96-v58-debian-forky-gnome` | gnome | supported |
| `h96-v58-debian-forky-hyprland` | hyprland | supported |
| `h96-v58-debian-forky-i3-wm` | i3-wm | community |
| `h96-v58-debian-forky-kde-plasma` | kde-plasma | supported |
| `h96-v58-debian-forky-lxqt` | lxqt | community |
| `h96-v58-debian-forky-mate` | mate | community |
| `h96-v58-debian-forky-xfce` | xfce | supported |
| `h96-v58-debian-forky-xmonad` | xmonad | unsupported |
| `h96-v58-debian-forky-server` | server | server |
| `h96-v58-debian-forky-minimal` | minimal server | server |

Unavailable arm64 combinations appear in [excluded.json](../catalog/excluded.json).
The selected releases contain no available Deepin, KDE Neon, or Bianbu arm64 profile.
Desktop availability confirms catalog support. Package installation and hardware sessions require image builds.
