"""Ставит полный лаунчер Lawnchair (Launcher3 14) и на второй экран."""
import re, sys
from pathlib import Path

root = Path(sys.argv[1])
src = root / "lawnchair/src/app/lawnchair"

def sub(path, old, new):
    text = path.read_text()
    assert text.count(old) == 1, f"{path}: не найдено '{old}'"
    path.write_text(text.replace(old, new))

# 1. Разрешаем наследоваться от главного лаунчера
sub(src / "LawnchairLauncher.kt",
    "class LawnchairLauncher : QuickstepLauncher()",
    "open class LawnchairLauncher : QuickstepLauncher()")

(src / "SecondaryMainLauncher.kt").write_text(
    "package app.lawnchair\n\nclass SecondaryMainLauncher : LawnchairLauncher()\n")

# 2. Копия главной activity: singleTop (singleTask система на второй экран не пустит) + SECONDARY_HOME
main = (root / "quickstep/AndroidManifest-launcher.xml").read_text()
blocks = [b for b in re.findall(r"<activity\b.*?</activity>", main, re.S)
          if '"app.lawnchair.LawnchairLauncher"' in b]
assert len(blocks) == 1, "главная activity не найдена"
act = blocks[0].replace('"app.lawnchair.LawnchairLauncher"', '"app.lawnchair.SecondaryMainLauncher"')
assert 'android:launchMode="singleTask"' in act
act = act.replace('android:launchMode="singleTask"', 'android:launchMode="singleTop"')
act = re.sub(r"\s*<intent-filter.*?</intent-filter>", "", act, flags=re.S)
act = re.sub(r"\s*<meta-data.*?/>", "", act, flags=re.S)
act = act.replace("</activity>", """    <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.SECONDARY_HOME" />
                <category android:name="android.intent.category.DEFAULT" />
            </intent-filter>
        </activity>""")

manifest = root / "lawnchair/AndroidManifest.xml"
text = manifest.read_text()
assert "</application>" in text
manifest.write_text(text.replace("</application>", f"    {act}\n    </application>"))
print(act)
