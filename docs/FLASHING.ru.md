# Прошивка H96 Max V58 из Ubuntu и Windows

[English](FLASHING.md)

## Вход в режим прошивки (Loader)

### Из заводского Android

Последовательность из поста 4PDA:

1. Отключите питание бокса и USB-кабель.
2. Зажмите кнопку Reset в отверстии корпуса.
3. Подключите штатное питание.
4. Отпустите Reset.
5. Подключите кабель USB-A — USB-A к чёрному USB 2.0 бокса и компьютеру.
6. Проверьте обнаружение устройства. Обычно заводской загрузчик сообщает режим `Loader`.

Если компьютер не обнаруживает бокс, повторите вход с USB, подключённым до подачи питания.
Удерживайте Reset при подключении USB и питания. Отпустите Reset после обнаружения устройства.

### Из нашей сборки Armbian

В новых образах загрузчик переводит бокс в MaskROM по Reset при включении:

1. Отключите питание и USB.
2. Зажмите Reset.
3. Подключите USB-кабель к чёрному USB 2.0 и компьютеру.
4. Подключите штатное питание.
5. Дождитесь обнаружения `Maskrom` и отпустите Reset.

### Перезагрузка из работающего Armbian

Бокс можно перезагрузить из Armbian прямо в режим прошивки Maskrom, без нажатия Reset.
Подключите чёрный USB 2.0 бокса к компьютеру кабелем USB-A — USB-A.
Выполните на боксе, например через SSH:

```bash
sudo env SYSTEMCTL_SKIP_AUTO_KEXEC=1 SYSTEMCTL_SKIP_AUTO_SOFT_REBOOT=1 \
    systemctl reboot --reboot-argument=maskrom
```

После перезагрузки компьютер обнаружит бокс в режиме Maskrom.
Команда требует установленной поддержки MaskROM из нашего проекта.
Подробности: [MaskROM](maskrom.md).
Вход кнопкой зависит от исправного раннего загрузчика. Он не гарантирует восстановление после повреждения загрузчика.

### Если ранний загрузчик повреждён

Может потребоваться аппаратный вход в MaskROM через контакты платы.
Используйте схему именно вашей ревизии платы.
Фото контактов для аппаратного входа в Maskrom и раскирпичивания:

- [Фото контактов: сообщение №121113204](https://4pda.to/forum/index.php?showtopic=1055082&st=960#entry121113204).
- [Дополнительные фото контактов](https://4pda.to/forum/index.php?showtopic=1055082&st=3460).

Сверьте расположение контактов с вашей ревизией платы перед замыканием.

Скачайте [MiniLoaderAll.bin](https://github.com/relil/h96-max-v58-armbian-unofficial/releases/download/v2026.12.02/MiniLoaderAll.bin) из релиза с образами.

## Ubuntu

<details>
<summary>Установка rkdeveloptool</summary>

Выполните на компьютере Ubuntu:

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
Используйте [исходники Rockchip](https://github.com/rockchip-linux/rkdeveloptool).
При наличии версии Snap используйте `/usr/local/bin/rkdeveloptool` в командах ниже.

</details>

Перейдите в папку с архивом образа и совместимым `MiniLoaderAll.bin` для H96 Max V58.
В примере используется собранный образ Ubuntu 26.04 GNOME. Для другой сборки подставьте её имя.
Распакуйте `.xz`, сохранив исходный архив:

```bash
xz -dk Armbian-unofficial_26.11.0-trunk_H96-max-v58_resolute_edge_7.3.6_gnome_desktop.img.xz
```

Войдите в режим прошивки.
Подключите только один бокс Rockchip.
Если `ld` показывает `Loader`, перед `db` выполните `sudo rkdeveloptool rd 3` и повторите `ld`.

Необязательно: после `db`, перед `ef`, сохраните резервную копию.
Команда `sudo rkdeveloptool rfi` показывает размер eMMC в секторах.
Выполните `sudo rkdeveloptool rl 0 ЧИСЛО_СЕКТОРОВ h96-backup.img`, подставив число из `Flash Size: ... Sectors`.
Для дампа потребуется место размером со всю eMMC.
Для восстановления используйте свой дамп вместо образа Armbian в команде `wl`.

```bash
sudo rkdeveloptool ld                       # Список устройств
sudo rkdeveloptool db MiniLoaderAll.bin     # Загрузить USB-загрузчик
sudo rkdeveloptool ef                       # Полностью стереть eMMC
sudo rkdeveloptool wl 0 Armbian-unofficial_26.11.0-trunk_H96-max-v58_resolute_edge_7.3.6_gnome_desktop.img  # Записать полный образ
sudo rkdeveloptool rd                       # Перезагрузить бокс
```

Во время стирания и записи не отключайте USB и питание.
Если после перезагрузки система не запускается, отключите USB и питание. Включите бокс без нажатия Reset.

## Windows: установка RKDevTool

Используйте RKDevTool для Rockchip. Это отдельная программа, не Linux-утилита `rkdeveloptool`.

Скачайте с сервера Radxa:

- [RKDevTool 2.96](https://dl.radxa.com/tools/windows/RKDevTool_Release_v2.96-20221121.rar).
- [DriverAssistant 5.14](https://dl.radxa.com/tools/windows/DriverAssitant_v5.14.zip).

1. Распакуйте оба архива.
2. Запустите `DriverInstall.exe` от имени администратора.
3. Нажмите `Install Driver`.
4. При конфликте старого драйвера используйте `Uninstall Driver`, затем установите драйвер заново.
5. Распакуйте RKDevTool в короткий путь, например `C:\H96\RKDevTool`.
6. Запустите `RKDevTool.exe` от имени администратора.

Ссылки на программы и установку драйвера: [инструкция Radxa](https://docs.radxa.com/en/rock5/rock5b/low-level-dev/install-os/rkdevtool_use).

## Windows: запись полного образа

1. Распакуйте `Armbian-unofficial_26.11.0-trunk_H96-max-v58_resolute_edge_7.3.6_gnome_desktop.img.xz` через 7-Zip. Для записи выберите полученный `.img`.
2. Войдите в режим прошивки.
3. Дождитесь `Found One MASKROM Device` внизу RKDevTool.
4. Если обнаружен `LOADER`, откройте `Advanced Function` и нажмите `Go Maskrom`.
5. Дождитесь повторного обнаружения `MASKROM`.
6. В `Advanced Function` укажите совместимый `MiniLoaderAll.bin` в поле `Boot` и нажмите `Download`.
7. Выберите `EMMC`, нажмите `Switch Storage`, затем **EraseAll**. Стирание обязательно и уничтожает все данные.
8. Дождитесь успешного стирания. При потере связи повторите вход в Maskrom.
9. Откройте вкладку **Download Image**.
10. Нажмите правой кнопкой в таблице и выберите `Load Config`.
11. Загрузите файл **`rock-5b-emmc.cfg`** из архива RKDevTool 2.96.
12. Замените оба пути к файлам по таблице ниже.

Этот CFG задаёт две строки записи. Он не делает образ ROCK 5B совместимым с H96 Max V58.
Выберите собственные файлы H96 Max V58 в обеих строках.
Файл `rock-5b-spinor.cfg` для этой процедуры не используйте.

| Строка | Name | Storage | Address | Path |
|---|---|---|---|---|
| 1 | `Loader` | Оставьте настройку CFG | `0x00000000` | `MiniLoaderAll.bin` |
| 2 | `Image` | **`EMMC`** | **`0x00000000`** | `Armbian-unofficial_26.11.0-trunk_H96-max-v58_resolute_edge_7.3.6_gnome_desktop.img` |

13. Отметьте только эти две строки.
14. Включите **Write by Address**.
15. Нажмите **Run**.
16. Дождитесь успешного завершения всех операций в журнале справа.
17. После завершения отключите USB и питание.
18. Подключите питание без нажатия Reset.

Для восстановления своего сырого дампа выберите файл дампа в строке `Image` вместо образа Armbian.

Стирание через Advanced Function описано у [Radxa](https://docs.radxa.com/en/e/e24c/getting-started/install-os/maskrom/rkdevtool).
Порядок выбора Loader, Image, eMMC и Write by Address подтверждает [инструкция Radxa](https://docs.radxa.com/en/rock5/rock5b/low-level-dev/install-os/rkdevtool-emmc).

Для обычного образа Armbian используйте `Download Image`.
Вкладка `Upgrade Firmware` предназначена для упакованной прошивки Rockchip, например Android `update.img`.
Одинаковое расширение `.img` не означает одинаковый формат.
Описание вкладок: [документация ArmSoM](https://docs.armsom.org/aim-family-started).
