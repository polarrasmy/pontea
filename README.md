# HSK 1 — Complete Reference / المرجع الكامل

تطبيق ويب لتعلّم الصيني (HSK1) — كلمات + جُمل + قواعد + أرقام + مواضيع + نُطق + مراجعة (SRS) + اختبار + امتحان.
بـ ٣ لغات (عربي / English / Français)، نطق صوتي، ترتيب شخطات، وقابل للتثبيت كتطبيق (PWA).

Open `index.html` or visit the GitHub Pages link.

## Maintenance check

Run `python3 scripts/check_static.py` before opening a pull request. The check validates local entry links, the web app manifest, the service-worker precache contract, and HTTP status/content types without third-party packages.

Core learning pages are precached. The printable writing workbook is runtime-cached after its first online visit because of its file size.
