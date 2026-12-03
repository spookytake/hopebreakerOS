# Куда это ложится в Android

Карта: какой элемент стайлгайда в какой части дерева исходников оказывается. Пути даны для AOSP/crDroid/LineageOS 13–14; в конкретном дереве их нужно сверить.

| Что | Где в дереве | Заметки |
| --- | --- | --- |
| Бут-анимация | `vendor/<rom>/prebuilt/common/media/bootanimation.zip` | Или через `PRODUCT_COPY_FILES` в свой makefile. |
| Обои по умолчанию | `frameworks/base/core/res/res/drawable-nodpi/default_wallpaper.png` (или overlay) | Лучше подменять через overlay, чтобы не трогать frameworks. |
| Шрифты | `external/` + `frameworks/base/data/fonts/fonts.xml` | Pixelify Sans и PT Mono добавить как отдельные семейства; системный sans переназначить на PT Mono. |
| Звуки | `frameworks/base/data/sounds/` | См. раздел «Звуки». |
| Цвета | Monet-стиль **MONOCHROMATIC** | С Android 12 цвета генерирует Material You, правка `colors.xml` почти ничего не даст. В Android 14 есть монохромный стиль; его задаёт ключ `android.theme.customization.theme_style` в Secure-настройке `theme_customization_overlay_packages`. Как выставить его по умолчанию в своей сборке — проверить. |
| Скругления | `config_...radius` в overlay `frameworks/base/core/res` и SystemUI | Радиусы диалогов, карточек, шторки и QS → 0. Угол экрана — по железу. |
| Blur | `ro.surface_flinger.supports_background_blur=0` или настройка ROM | Выключить по умолчанию. |
| Бегущая строка | Настройка crDroid «Status bar ticker», дефолт в `SettingsProvider` | Проверить, есть ли она в выбранной версии crDroid. |
| CRT при выключении экрана | Настройка ROM, если есть | В чистом AOSP эффекта давно нет; если ROM его не даёт — это отдельная доработка SystemUI. |
| Батарея | Стиль иконки батареи в настройках ROM + свои drawable | Горизонтальная сегментами, процент рядом (PT Mono, `caption`). |
| Брендинг | `vendor/<rom>/config/*.mk`, свойства сборки | Название `hopebreakerOS`, версия, maintainer `spookytake`. |

## Соответствие токенов

| Токен | Android |
| --- | --- |
| `void` | фон шторки, экрана блокировки, настроек (`?android:colorBackground`) |
| `surface-raised` | фон карточек уведомлений и QS-плиток |
| `ink` / `ink-muted` | `textColorPrimary` / `textColorSecondary` |
| `line-strong` | обводка карточек (stroke 2px) |
| `chrome-mid` | активный ползунок, сегменты батареи при зарядке |
| `signal` | точка низкого заряда, индикатор записи |
| `radius-none` | все радиусы SystemUI |
