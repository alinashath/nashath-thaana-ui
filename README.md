# Nashath Thaana UI

A free, open source Thaana (Dhivehi) typeface for apps and websites, designed by Ali Nashath.

![Nashath Thaana UI in five weights](specimen.png)

![Admin panel components in Dhivehi: form, table, menu, calendar, switches, buttons, tabs and more, set in Nashath Thaana UI](marketing.png)

- **One variable font**, Light (300) to Bold (700). The web file is about 60 KB.
- **Every Thaana letter and fili in Unicode**, including ޱ, plus ﷲ and Dhivehi punctuation.
- **Matching English letters, numbers and symbols.**
- **Spacing made for Thaana.** Kerning between letters and between words, and extra room where two fili would touch.
- **Commas and dashes centred on Thaana letters** in right-to-left text, and in their normal place in English and in numbers such as 1,250.

## Download

| File | Use it for |
|---|---|
| [`NashathThaanaUI-Variable.woff2`](fonts/NashathThaanaUI-Variable.woff2) | Websites and web apps |
| [`NashathThaanaUI-Variable.ttf`](fonts/NashathThaanaUI-Variable.ttf) | Apps that support variable fonts |
| [Light](fonts/NashathThaanaUILight.ttf), [Regular](fonts/NashathThaanaUI.ttf), [Medium](fonts/NashathThaanaUIMedium.ttf), [SemiBold](fonts/NashathThaanaUISemiBold.ttf), [Bold](fonts/NashathThaanaUIBold.ttf) | Apps that need one file per weight |

## Use it on the web

Copy the `fonts` folder and [`nashath-thaana-ui.css`](nashath-thaana-ui.css) to your site, then:

```html
<link rel="stylesheet" href="nashath-thaana-ui.css">
<p lang="dv" dir="rtl" style="font-family: 'Nashath Thaana UI', sans-serif">ދިވެހިރާއްޖެ</p>
```

- Keep `letter-spacing` at 0 for Dhivehi. Spacing is built into the font.
- Use a `line-height` of about 1.7, so fili on neighbouring lines stay apart.
- For numbers in tables, use `font-variant-numeric: tabular-nums`.

## Preview

Download [`preview.html`](preview.html) and open it in a browser. It compares the first version with this one at any weight and size, and you can type your own text.

## Build

You need Python 3.9 or later. `check.py` and `rhythm.py` also need [HarfBuzz](https://harfbuzz.github.io) (`hb-shape`).

```sh
pip install -r requirements.txt
python3 build.py      # writes fonts/
python3 check.py      # looks for touching letters and fili in every weight
python3 preview.py    # writes preview.html
```

| File | What it holds |
|---|---|
| `thaana.py` | Thaana letters and fili, as pen paths |
| `latin.py` | English letters, numbers, symbols, and the pen that draws every path |
| `build.py` | Spacing, kerning, fili positions and font files. The settings are at the top. |
| `fit.py` | Measuring tools |
| `rhythm.py` | Measures how even the spacing is in a text file you give it |
| `original/` | The first version of the font, which the build starts from |

## Status

`check.py` tests every letter and fili next to every other, 219,024 combinations in each weight, and none touch. The font has been viewed in Chromium on macOS. Reports from other browsers, phones and design apps are welcome in [Issues](https://github.com/alinashath/nashath-thaana-ui/issues).

## License

[SIL Open Font License 1.1](OFL.txt). You can use, change and share the font for free, including in commercial work. You cannot sell the font by itself, and changed versions must keep the same license.
