# Armbian для H96 Max V58

[English](README.md) · [Прошивка бокса](docs/FLASHING.ru.md) · [Проверки GitHub Actions](https://github.com/relil/h96-max-v58-armbian-unofficial/actions/workflows/check.yml)

Репозиторий добавляет поддержку платы в отдельный клон Armbian Builder.

Плата: H96 Max V58, RK3588, Mali-G610.
Ядро: Linux 7.3.6. Загрузчик: U-Boot v2026.10.

## Сборка

Установите Git, Python 3, python3-yaml и Docker на сборочном компьютере.
Запускайте сборку обычным пользователем с доступом к Docker.
Используйте новый клон сборщика. Установщик отклоняет конфликтующие старые патчи H96.

```bash
git clone https://github.com/armbian/build.git armbian-build
git clone https://github.com/relil/h96-max-v58-armbian-unofficial.git h96
git -C armbian-build checkout --detach 591920430babfb1ba787cda12749e28079b6f671
./h96/install.sh armbian-build
cd armbian-build
./compile.sh build h96-v58-ubuntu-resolute-gnome PREFER_DOCKER=yes
```

### Все варианты сборки

Раскройте нужный выпуск и выполните команду выбранного профиля из `armbian-build`.

Ниже приведены команды для всех 46 профилей.

<details>
<summary>Ubuntu 24.04 LTS Noble — 12 профилей</summary>

```bash
./compile.sh build h96-v58-ubuntu-noble-budgie PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-noble-cinnamon PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-noble-enlightenment PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-noble-gnome PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-noble-i3-wm PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-noble-kde-plasma PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-noble-lxqt PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-noble-mate PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-noble-xfce PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-noble-xmonad PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-noble-server PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-noble-minimal PREFER_DOCKER=yes
```

</details>

<details>
<summary>Ubuntu 26.04 LTS Resolute — 10 профилей</summary>

```bash
./compile.sh build h96-v58-ubuntu-resolute-cinnamon PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-resolute-enlightenment PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-resolute-gnome PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-resolute-i3-wm PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-resolute-kde-plasma PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-resolute-mate PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-resolute-xfce PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-resolute-xmonad PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-resolute-server PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-resolute-minimal PREFER_DOCKER=yes
```

</details>

<details>
<summary>Debian 13 Trixie — 12 профилей</summary>

```bash
./compile.sh build h96-v58-debian-trixie-budgie PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-cinnamon PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-enlightenment PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-gnome PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-i3-wm PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-kde-plasma PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-lxqt PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-mate PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-xfce PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-xmonad PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-server PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-minimal PREFER_DOCKER=yes
```

</details>

<details>
<summary>Debian Forky (testing) — 12 профилей</summary>

```bash
./compile.sh build h96-v58-debian-forky-cinnamon PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-forky-enlightenment PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-forky-gnome PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-forky-hyprland PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-forky-i3-wm PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-forky-kde-plasma PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-forky-lxqt PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-forky-mate PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-forky-xfce PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-forky-xmonad PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-forky-server PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-forky-minimal PREFER_DOCKER=yes
```

</details>

Статус каждого профиля указан в [списке профилей](docs/PROFILES.md). Xmonad имеет статус `unsupported` в Armbian.

Профили `server` и `minimal` создают образы без оболочки.
Для оболочек доступны наборы приложений `minimal`, `mid`, `full`. По умолчанию используется `mid`.

```bash
./compile.sh build h96-v58-ubuntu-resolute-gnome DESKTOP_TIER=full PREFER_DOCKER=yes
```

Обёртка `../h96/build.sh . ПРОФИЛЬ` дополнительно проверяет файлы и сохраняет параметры сборки.

Образы находятся в `output/images/`. Пакеты DEB находятся в `output/debs/`.

## Профили и возможности

Доступны 46 профилей: 38 с оболочками и 8 серверных, включая минимальные.
Профили охватывают Ubuntu 24.04/26.04 и Debian 13/Forky.

[Список профилей](docs/PROFILES.md) содержит точные имена и статус поддержки.
Образы используют штатную Mesa дистрибутива.
Экспериментальные PanVK и libmali устанавливаются отдельно.
Разгон GPU отключён по умолчанию.

Конфигурация включает HDMI audio, три ядра NPU Rocket, часы и значки передней панели.
Эти дополнения и программный MaskROM используют четыре DTBO в `/boot/overlay-user/`.
Обновление пакета DTB сохраняет пользовательские DTBO. Новое ядро требует проверки совместимости и нужных драйверов.
Сборщик проверяет применение overlays до создания образа.
См. [устройство overlays и перенос существующей системы](docs/OVERLAYS.md).
Подсветка гаснет после загрузки. Загрузчик проверяет USB перед eMMC.
Переход в MaskROM проверен программно и кнопкой Reset при включении.
См. [инструкцию MaskROM](docs/maskrom.md).
ИК-приёмник получает шесть заводских таблиц и девять дополнительных профилей пультов.
Команды выбора и список пультов: [IR](docs/ir-remote.md).

## Первый запуск и отключение устройств

Новые образы включают IR, цифровой индикатор, управление подсветкой и MaskROM.
Индикатор показывает время и значки состояния. Подсветка гаснет после загрузки.

Чтобы отключить устройства, выполните нужные команды и перезагрузитесь:

```bash
sudo h96-hardware disable ir
sudo h96-hardware disable panel
sudo h96-hardware disable backlight
sudo reboot
```

Для включения замените `disable` на `enable`.
Команда `h96-hardware status` показывает сохранённые настройки.
Остальные overlays и параметры загрузки сохраняются.
Резервные копии находятся в `/boot/armbianEnv.txt.h96-backup-*`.

При сборке доступны параметры `H96_IR=no`, `H96_FRONT_PANEL=no`, `H96_BOOT_LIGHT=no`.
По умолчанию все три параметра равны `yes`.

Разовое отключение подсветки в загруженной системе:

```bash
echo 0 | sudo tee /sys/class/leds/blue:status/brightness
```

Для MaskROM удерживайте Reset при подаче питания до обнаружения устройства по USB.
Из Armbian:

```bash
sudo env SYSTEMCTL_SKIP_AUTO_KEXEC=1 SYSTEMCTL_SKIP_AUTO_SOFT_REBOOT=1 \
    systemctl reboot --reboot-argument=maskrom
```

Для выхода отключите и снова подключите питание без Reset.

[Управление устройствами](docs/HARDWARE.md) · [Пульты](docs/ir-remote.md) · [MaskROM](docs/maskrom.md)

## Проверки и пакеты

[Релиз образов Ubuntu и Debian](https://github.com/relil/h96-max-v58-armbian-unofficial/releases/tag/v2026.12.02) содержит 22 образа, MiniLoader и соответствующие пакеты ядра и U-Boot.
Образ Debian Forky Cinnamon добавлен в релиз 04.12.2026.

Отдельные возможности проверены на H96 Max V58.
Собраны все десять образов Ubuntu 26.04 и двенадцать образов Debian Forky.
Проверка загрузки новых образов ещё не выполнена.
Для Debian Forky Server и оболочек добавлена замена пакета `iotop` на `iotop-c`.
Профили прошли проверку конфигурации. Проверка профилей не подтверждает установку пакетов или работу оболочки.
Forky использует Debian testing. Xmonad имеет статус unsupported в каталоге Armbian.

Пакеты PanVK, libmali, Mesa и Xwayland доступны в [релизе экспериментов](https://github.com/relil/h96-max-v58-armbian-unofficial/releases/tag/experiments-v0.1.0).
Релиз содержит 12 DEB-пакетов, исходники и контрольные суммы.
Релиз не содержит пакетов ядра или образов.
Экспериментальные пакеты libmali требуют отдельного совместимого ядра.

## Лицензии

Скрипты и конфигурации проекта используют [GPL-2.0-or-later](LICENSE).
Исходники Device Tree допускают GPL-2.0-or-later или [MIT](LICENSES/MIT.txt).
Сторонние компоненты сохраняют свои лицензии. libmali сохраняет лицензию ARM.
Источники и лицензии перечислены в [THIRD_PARTY.md](THIRD_PARTY.md).

[Сборка](docs/BUILD.md) · [Графика](docs/GRAPHICS.md) · [Releases](docs/RELEASES.md) · [Проверки](docs/STATUS.md)
