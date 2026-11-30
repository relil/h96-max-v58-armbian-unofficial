# Armbian для H96 Max V58

Репозиторий добавляет поддержку платы в отдельный клон Armbian Builder.

```bash
git clone https://github.com/armbian/build.git armbian-build
git clone https://github.com/relil/h96-max-v58-armbian-unofficial.git h96
git -C armbian-build checkout --detach 591920430babfb1ba787cda12749e28079b6f671
./h96/install.sh armbian-build
./h96/build.sh armbian-build ubuntu-resolute-gnome
```

Установите Git, Python 3, python3-yaml и Docker на сборочном компьютере.
Запускайте сборку обычным пользователем с доступом к Docker.

Доступны 46 профилей: 38 с оболочками и 8 серверных, включая минимальные.
Профили охватывают Ubuntu 24.04/26.04 и Debian 13/Forky.

[Список профилей](docs/PROFILES.md) содержит точные имена и статус поддержки.
Образы используют штатную Mesa дистрибутива.
Экспериментальные PanVK и libmali устанавливаются отдельно.
Разгон GPU отключён по умолчанию.

[Сборка](docs/BUILD.md) · [Графика](docs/GRAPHICS.md) · [Releases](docs/RELEASES.md) · [Проверки](docs/STATUS.md)
