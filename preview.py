"""Write preview.html with both versions of the font inside it.  python3 preview.py"""
from base64 import b64encode
css = ""
for fam, file, w in (("NashathOld", "original/NashathThaanaUI.ttf", "400"), ("NashathOld", "original/NashathThaanaUIMedium.ttf", "500 700"),
                     ("NashathNew", "fonts/NashathThaanaUI-Variable.ttf", "300 700")):
    data = b64encode(open(file, "rb").read()).decode()
    css += f"@font-face{{font-family:{fam};font-weight:{w};src:url(data:font/ttf;base64,{data})}}\n"
html = open("preview.template.html", encoding="utf8").read().replace("/*FONTS*/", css)
open("preview.html", "w", encoding="utf8").write(html)
