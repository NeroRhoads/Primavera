#!/usr/bin/env python3
"""Primavera: convierte el codigo de Fossify Calendar (FossifyOrg/Calendar) en Primavera.

Uso: python3 preparar.py <carpeta del codigo>
Si el codigo original cambio y algo no se encuentra, falla diciendo que.
"""
import pathlib
import re
import sys

# Empieza con org.fossify.calendar a proposito: Fossify Commons revisa
# "org.fossify." (aviso de version falsa). No choca con el original (org.fossify.calendar).
APP_ID = "org.fossify.calendar.primavera"
NOMBRE = "Primavera"

raiz = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")


def falla(msg):
    print(f"::error::preparar.py: {msg}")
    sys.exit(1)


def leer(rel):
    ruta = raiz / rel
    if not ruta.exists():
        falla(f"no existe {rel}")
    return ruta, ruta.read_text(encoding="utf-8")


def cambiar(rel, viejo_regex, nuevo, minimo=1, desc=""):
    ruta, t = leer(rel)
    t2, n = re.subn(viejo_regex, nuevo, t)
    if n < minimo:
        falla(f"no encontre {desc or viejo_regex} en {rel} ({n} de {minimo})")
    ruta.write_text(t2, encoding="utf-8")
    return n


# 1. ID de la app
cambiar("gradle.properties", r"(?m)^APP_ID=.*$", f"APP_ID={APP_ID}", desc="APP_ID")
# El namespace salia del APP_ID; se deja fijo para que Kotlin encuentre R y BuildConfig
cambiar("app/build.gradle.kts", r'namespace = project\.property\("APP_ID"\)\.toString\(\)',
        'namespace = "org.fossify.calendar"', desc="namespace")
print(f"[1] ID = {APP_ID}")

# 2. Alias de color del icono: Commons arma el nombre con el ID de la app
n = cambiar("app/src/main/AndroidManifest.xml",
            r'android:name="\.activities\.SplashActivity\.',
            'android:name="${applicationId}.activities.SplashActivity.',
            minimo=19, desc="los 19 alias de color del icono")
print(f"[2] {n} alias de color ajustados")

# 3. Nombre visible
res = raiz / "app/src/main/res"
n = 0
for f in res.glob("values*/strings.xml"):
    t = f.read_text(encoding="utf-8")
    t2 = re.sub(r'(<string name="app_launcher_name"[^>]*>)[^<]*(</string>)',
                lambda m: m.group(1) + NOMBRE + m.group(2), t)
    if t2 != t:
        f.write_text(t2, encoding="utf-8")
        n += 1
if n < 2:
    falla("no encontre app_launcher_name en los textos")
cambiar("app/src/main/res/values/donottranslate.xml",
        r'(<string name="app_name"[^>]*>)Fossify Calendar(</string>)',
        lambda m: m.group(1) + NOMBRE + m.group(2), desc="app_name")
print(f"[3] nombre cambiado en {n} idiomas")

# 4. Icono: mirlo primavera (dorso gris, pecho naranja, pico amarillo)
#    parado sobre una hoja de calendario, fondo verde primavera
CELDAS = ("M160 318h24v18h-24ZM202 318h24v18h-24ZM244 318h24v18h-24ZM286 318h24v18h-24ZM328 318h24v18h-24Z"
          "M160 348h24v18h-24ZM202 348h24v18h-24ZM244 348h24v18h-24ZM286 348h24v18h-24ZM328 348h24v18h-24Z"
          "M160 378h24v18h-24ZM202 378h24v18h-24ZM244 378h24v18h-24ZM286 378h24v18h-24ZM328 378h24v18h-24Z")
HOJA = "M140 278a14 14 0 0 1 14-14h204a14 14 0 0 1 14 14v118a14 14 0 0 1-14 14h-204a14 14 0 0 1-14-14Z"
CABEZA = "M161 150A44 44 0 1 0 249 150A44 44 0 1 0 161 150Z"
OJO = "M184 142A11 11 0 1 0 206 142A11 11 0 1 0 184 142Z"
PATAS = "M234 254h8v14h-8ZM264 254h8v14h-8Z"
COLA = "M300 196L408 144L420 168L316 230Z"
CUERPO = "M180 190C190 140 270 130 320 170C350 196 340 248 300 258C250 270 196 250 180 190Z"
PICO = "M164 144L126 156L166 164Z"
GRUPO = '<group android:pivotX="256" android:pivotY="256" android:scaleX="0.82" android:scaleY="0.82">'
VEC = '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="512" android:viewportHeight="512">'


def p(color, datos, par=False):
    tipo = ' android:fillType="evenOdd"' if par else ""
    return f'        <path android:fillColor="{color}"{tipo} android:pathData="{datos}"/>\n'


FRENTE = (VEC + "\n    " + GRUPO + "\n"
          + p("#FFFFFF", HOJA)
          + p("#4E8C3A", "M140 278a14 14 0 0 1 14-14h204a14 14 0 0 1 14 14v22h-232Z")
          + p("#DCD3C7", CELDAS)
          + p("#D9642B", "M244 348h24v18h-24Z")
          + p("#C9A27A", PATAS)
          + p("#3A3D45", COLA)
          + p("#4A4E57", CUERPO)
          + p("#D9642B", "M186 168C176 210 200 252 252 258C276 260 296 252 300 240C262 236 222 214 206 164Z")
          + p("#3A3D45", "M232 192C262 178 310 188 330 216C300 224 262 218 240 208Z")
          + p("#2F3138", CABEZA)
          + p("#F2B632", PICO)
          + p("#FFFFFF", OJO)
          + p("#111111", "M189 142A6 6 0 1 0 201 142A6 6 0 1 0 189 142Z")
          + "    </group>\n</vector>\n")
MONO = (VEC + "\n    " + GRUPO + "\n"
        + p("#FFFFFF", HOJA + CELDAS, par=True)
        + p("#FFFFFF", PATAS)
        + p("#FFFFFF", COLA)
        + p("#FFFFFF", CUERPO)
        + p("#FFFFFF", PICO)
        + p("#FFFFFF", CABEZA + OJO, par=True)
        + "    </group>\n</vector>\n")
FONDO = VEC + '\n    <path android:fillColor="#CFE8B8" android:pathData="M0 0h512v512H0z"/>\n</vector>\n'

dr = res / "drawable"
for nombre, texto in (("ic_launcher_foreground.xml", FRENTE),
                      ("ic_launcher_monochrome.xml", MONO),
                      ("ic_launcher_background.xml", FONDO)):
    leer(f"app/src/main/res/drawable/{nombre}")
    (dr / nombre).write_text(texto, encoding="utf-8")
# El fondo verde solo lo usa el icono principal; los de colores conservan su color
leer("app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml")
print("[4] icono de mirlo primavera listo")

# 5. Tema Primavera de fabrica (una sola vez): crema claro con el naranja del pecho
#    y verde de hojas nuevas. Despues se puede cambiar en Ajustes -> Personalizar colores.
TEMA = '''
    private fun primaveraTemaInicial() {
        val prefs = getSharedPreferences("primavera", MODE_PRIVATE)
        if (prefs.getBoolean("tema_listo", false)) return
        baseConfig.isSystemThemeEnabled = false
        baseConfig.backgroundColor = 0xFFFAF7F0.toInt()
        baseConfig.textColor = 0xFF2F3138.toInt()
        baseConfig.primaryColor = 0xFFD9642B.toInt()
        baseConfig.accentColor = 0xFF4E8C3A.toInt()
        prefs.edit().putBoolean("tema_listo", true).apply()
    }
'''
rel = "app/src/main/kotlin/org/fossify/calendar/activities/MainActivity.kt"
cambiar(rel, r"(override fun onCreate\(savedInstanceState: Bundle\?\) \{\n)(\s*)(super\.onCreate\(savedInstanceState\))",
        lambda m: m.group(1) + m.group(2) + "primaveraTemaInicial()\n" + m.group(2) + m.group(3),
        desc="onCreate de MainActivity")
cambiar(rel, r"(\n    private fun setupOptionsMenu\(\))",
        lambda m: "\n" + TEMA.rstrip("\n") + "\n" + m.group(1), desc="setupOptionsMenu")
print("[5] tema Primavera de fabrica")
print("Listo: codigo preparado para Primavera")
