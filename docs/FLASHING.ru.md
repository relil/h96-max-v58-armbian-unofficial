# Прошивка H96 Max V58 из Ubuntu и Windows

[English](FLASHING.md)

## Вход в режим прошивки (Loader)

### Кнопкой Reset: Android и Armbian

1. Отключить питание бокса и USB-кабель.
2. Зажать кнопку Reset в отверстии корпуса.
3. Подключить кабель USB-A — USB-A к чёрному USB 2.0 бокса и компьютеру.
4. Подключить штатное питание.
5. Дождаться обнаружения устройства компьютером, затем отпустить Reset.

Заводской загрузчик Android обычно сообщает режим `Loader`.
В Armbian загрузчик с поддержкой Reset переводит бокс в `Maskrom`.
Вход кнопкой зависит от исправного раннего загрузчика.

### Перезагрузка из работающего Armbian

Бокс можно перезагрузить из Armbian прямо в режим прошивки Maskrom, без нажатия Reset.
Подключить чёрный USB 2.0 бокса к компьютеру кабелем USB-A — USB-A.
Выполнить на боксе, например через SSH:

```bash
sudo env SYSTEMCTL_SKIP_AUTO_KEXEC=1 SYSTEMCTL_SKIP_AUTO_SOFT_REBOOT=1 \
    systemctl reboot --reboot-argument=maskrom
```

После перезагрузки компьютер обнаружит бокс в режиме Maskrom.
Команда требует включённого overlay `h96-maskrom`.
Подробности: [MaskROM](maskrom.md).

### Вход в Maskrom через стирание загрузчика

Если стереть загрузчик eMMC, BootROM перейдёт в Maskrom при отсутствии загрузчиков на других носителях.
Принцип описан в [документации Radxa](https://docs.radxa.com/en/e/e24c/getting-started/install-os/maskrom/rkdevtool).
После стирания Armbian не загрузится до восстановления загрузчика или перепрошивки.

Следующий вариант относится только к образам H96 Max V58 из [релиза v2026.12.02](https://github.com/relil/h96-max-v58-armbian-unofficial/releases/tag/v2026.12.02).
Под загрузчик зарезервирована область перед первым разделом: от 32 КиБ до 16 МиБ.
Выполнить на боксе в работающем Armbian, например через SSH.
Убедиться, что `/dev/mmcblk0` — нужная eMMC, а первый раздел начинается с сектора `32768`:

```bash
sudo fdisk -l /dev/mmcblk0
```

При другой разметке следующую команду не применять.
Заранее подготовить на компьютере образ Armbian и `MiniLoaderAll.bin`.
Стереть область загрузчика, сохранив таблицу разделов и содержимое первого раздела:

```bash
sudo dd if=/dev/zero of=/dev/mmcblk0 bs=512 seek=64 count=32704 conv=fsync
```

После успешного стирания выключить бокс и отключить питание и USB.
Подключить чёрный USB 2.0 к компьютеру и подать питание без нажатия Reset.
При отсутствии других загрузчиков компьютер обнаружит `Maskrom`.

Вариант `bs=1k count=8` без `seek` стирает первые 8 КиБ с таблицей разделов.
Он не стирает загрузчик этих образов, который начинается с сектора `64`.

### Если ранний загрузчик повреждён

Может потребоваться аппаратный вход в MaskROM через контакты платы.
Использовать схему именно вашей ревизии платы.
Фото контактов для аппаратного входа в Maskrom и раскирпичивания:

- [Фото контактов: сообщение №121113204](https://4pda.to/forum/index.php?showtopic=1055082&st=960#entry121113204).
- [Дополнительные фото контактов](https://4pda.to/forum/index.php?showtopic=1055082&st=3460).

Сверить расположение контактов с вашей ревизией платы перед замыканием.

Скачать [MiniLoaderAll.bin](https://github.com/relil/h96-max-v58-armbian-unofficial/releases/download/v2026.12.02/MiniLoaderAll.bin) из релиза с образами.

## Ubuntu

<details>
<summary>Установка rkdeveloptool</summary>

Выполнить на компьютере Ubuntu:

```bash
sudo apt update
sudo apt install git build-essential libudev-dev libusb-1.0-0-dev \
    dh-autoreconf pkg-config xz-utils
git clone https://github.com/rockchip-linux/rkdeveloptool.git
cd rkdeveloptool
sed -i.before-werror 's/ -Werror//g' Makefile.am
autoreconf -fi
./configure
make -j"$(nproc)"
sudo make install
rkdeveloptool -v
```

Изменение убирает `-Werror` и сохраняет исходный `Makefile.am.before-werror`.
Использовать [исходники Rockchip](https://github.com/rockchip-linux/rkdeveloptool).
При наличии версии Snap использовать `/usr/local/bin/rkdeveloptool` в командах ниже.

</details>

Перейти в папку с архивом образа и совместимым `MiniLoaderAll.bin` для H96 Max V58.
В примере используется собранный образ Ubuntu 26.04 GNOME. Для другой сборки подставить её имя.
Распаковать `.xz`, сохранив исходный архив:

```bash
xz -dk Armbian-unofficial_26.11.0-trunk_H96-max-v58_resolute_edge_7.3.6_gnome_desktop.img.xz
```

Войти в режим прошивки.
Подключить только один бокс Rockchip.
Если `ld` показывает `Loader`, перед `db` выполнить `sudo rkdeveloptool rd 3` и повторить `ld`.

Необязательно: после `db`, перед `ef`, сохранить резервную копию.
Команда `sudo rkdeveloptool rfi` показывает размер eMMC в секторах.
Выполнить `sudo rkdeveloptool rl 0 ЧИСЛО_СЕКТОРОВ h96-backup.img`, подставив число из `Flash Size: ... Sectors`.
Для дампа потребуется место размером со всю eMMC.
Для восстановления использовать свой дамп вместо образа Armbian в команде `wl`.

```bash
sudo rkdeveloptool ld                       # Список устройств
sudo rkdeveloptool db MiniLoaderAll.bin     # Загрузить USB-загрузчик
sudo rkdeveloptool ef                       # Полностью стереть eMMC
sudo rkdeveloptool wl 0 Armbian-unofficial_26.11.0-trunk_H96-max-v58_resolute_edge_7.3.6_gnome_desktop.img  # Записать полный образ
sudo rkdeveloptool rd                       # Перезагрузить бокс
```

Во время стирания и записи не отключать USB и питание.
Если после перезагрузки система не запускается, отключить USB и питание. Включить бокс без нажатия Reset.

## Windows: установка RKDevTool

Использовать RKDevTool для Rockchip. Это отдельная программа, не Linux-утилита `rkdeveloptool`.

Скачать с сервера Radxa:

- [RKDevTool 2.96](https://dl.radxa.com/tools/windows/RKDevTool_Release_v2.96-20221121.rar).
- [DriverAssistant 5.14](https://dl.radxa.com/tools/windows/DriverAssitant_v5.14.zip).

1. Распаковать оба архива.
2. Запустить `DriverInstall.exe` от имени администратора.
3. Нажать `Install Driver`.
4. При конфликте старого драйвера использовать `Uninstall Driver`, затем установить драйвер заново.
5. Распаковать RKDevTool в короткий путь, например `C:\H96\RKDevTool`.
6. Запустить `RKDevTool.exe` от имени администратора.

Ссылки на программы и установку драйвера: [инструкция Radxa](https://docs.radxa.com/en/rock5/rock5b/low-level-dev/install-os/rkdevtool_use).

## Windows: запись полного образа

1. Распаковать `Armbian-unofficial_26.11.0-trunk_H96-max-v58_resolute_edge_7.3.6_gnome_desktop.img.xz` через 7-Zip. Для записи выбрать полученный `.img`.
2. Войти в режим прошивки.
3. Дождаться `Found One MASKROM Device` внизу RKDevTool.
4. Если обнаружен `LOADER`, открыть `Advanced Function` и нажать `Go Maskrom`.
5. Дождаться повторного обнаружения `MASKROM`.
6. В `Advanced Function` указать совместимый `MiniLoaderAll.bin` в поле `Boot` и нажать `Download`.
7. Выбрать `EMMC`, нажать `Switch Storage`, затем **EraseAll**. Стирание обязательно и уничтожает все данные.
8. Дождаться успешного стирания. При потере связи повторить вход в Maskrom.
9. Открыть вкладку **Download Image**.
10. Нажать правой кнопкой в таблице и выбрать `Load Config`.
11. Загрузить файл **`rock-5b-emmc.cfg`** из архива RKDevTool 2.96.
12. Заменить оба пути к файлам по таблице ниже.

Этот CFG задаёт две строки записи. Он не делает образ ROCK 5B совместимым с H96 Max V58.
Выбрать собственные файлы H96 Max V58 в обеих строках.
Файл `rock-5b-spinor.cfg` для этой процедуры не использовать.

| Строка | Name | Storage | Address | Path |
|---|---|---|---|---|
| 1 | `Loader` | Оставить настройку CFG | `0x00000000` | `MiniLoaderAll.bin` |
| 2 | `Image` | **`EMMC`** | **`0x00000000`** | `Armbian-unofficial_26.11.0-trunk_H96-max-v58_resolute_edge_7.3.6_gnome_desktop.img` |

13. Отметить только эти две строки.
14. Включить **Write by Address**.
15. Нажать **Run**.
16. Дождаться успешного завершения всех операций в журнале справа.
17. После завершения отключить USB и питание.
18. Подключить питание без нажатия Reset.

Для восстановления своего сырого дампа выбрать файл дампа в строке `Image` вместо образа Armbian.

Стирание через Advanced Function описано у [Radxa](https://docs.radxa.com/en/e/e24c/getting-started/install-os/maskrom/rkdevtool).
Порядок выбора Loader, Image, eMMC и Write by Address подтверждает [инструкция Radxa](https://docs.radxa.com/en/rock5/rock5b/low-level-dev/install-os/rkdevtool-emmc).

Для обычного образа Armbian использовать `Download Image`.
Вкладка `Upgrade Firmware` предназначена для упакованной прошивки Rockchip, например Android `update.img`.
Одинаковое расширение `.img` не означает одинаковый формат.
Описание вкладок: [документация ArmSoM](https://docs.armsom.org/aim-family-started).
