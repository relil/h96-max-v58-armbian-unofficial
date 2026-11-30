# Armbian для H96 Max V58

[English](README.md) · [Проверки GitHub Actions](https://github.com/relil/h96-max-v58-armbian-unofficial/actions/workflows/check.yml)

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

Остальные команды выполняйте из `armbian-build`:

```bash
./compile.sh build h96-v58-debian-trixie-xfce PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-kde-plasma PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-resolute-server PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-minimal PREFER_DOCKER=yes
```

Профили `server` и `minimal` создают образы без оболочки.
Для оболочек доступны наборы приложений `minimal`, `mid`, `full`. По умолчанию используется `mid`.

```bash
./compile.sh build h96-v58-ubuntu-resolute-gnome DESKTOP_TIER=full PREFER_DOCKER=yes
```

Сначала выведите команды для всех профилей. Затем запустите последовательную сборку:

```bash
python3 ../h96/tools/build-all.py . --dry-run
python3 ../h96/tools/build-all.py . --tier mid
```

Сборка останавливается при первой ошибке.
Добавьте `--distribution ubuntu` или `--distribution debian` для выбора одного дистрибутива.
Обёртка `../h96/build.sh . ПРОФИЛЬ` дополнительно проверяет файлы и сохраняет параметры сборки.

Образы находятся в `output/images/`. Пакеты DEB находятся в `output/debs/`.

Для Ubuntu 26.04 и Debian Forky запустите отдельный скрипт:

```bash
../h96/build-desktops.sh . --dry-run
../h96/build-desktops.sh .
```

Скрипт собирает 22 образа: все доступные оболочки, `server` и `minimal` для обоих дистрибутивов.
Скрипт обновляет файлы поддержки перед сборкой и продолжает работу после ошибки.
Debian Forky использует testing.
Логи и результаты находятся в `output/h96-batch/`. Параметры сборки находятся в `output/h96-build-records/`.
Образы каждой серии находятся в отдельной папке внутри `output/images/h96-max-v58/`.
Задайте прокси через окружение или локальный файл `h96/.env.proxy` с командами `export`.
Git исключает этот файл.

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

Отдельные возможности проверены на H96 Max V58.
Полный образ с объединёнными настройками пока не собран и не проверен загрузкой.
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
