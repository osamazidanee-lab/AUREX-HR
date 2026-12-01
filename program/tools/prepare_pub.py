"""يضع المفتاح العام (لا سر فيه) داخل البرنامج. المصدر الوحيد: مدير التراخيص.
الترتيب: %ZKM_DATA_DIR% ثم %APPDATA%\\ZKLicenseManager ثم public_key.txt بجانب المشروع."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
TARGET = os.path.join(ROOT, "zkapp", "license_pub.py")
sys.path.insert(0, ROOT)
from zkapp import licformat as lf

dirs = []
if os.environ.get("ZKM_DATA_DIR"):
    dirs.append(os.environ["ZKM_DATA_DIR"])
dirs.append(os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~/.local/share"), "ZKLicenseManager"))
dirs.append(ROOT)
for d in dirs:
    p = os.path.join(d, "public_key.txt")
    if os.path.exists(p):
        key = open(p).read().strip()
        try:
            lf.pub_from_text(key)
        except Exception:
            print("ERROR: the public key in %s is damaged." % p)
            sys.exit(1)
        open(TARGET, "w", encoding="utf-8").write('PUBLIC_KEY = "%s"\n' % key)
        print("Public key embedded from:", p)
        sys.exit(0)
print("ERROR: public_key.txt not found.")
print("Open 'ZK License Manager' once and create your owner password - it creates your key automatically")
print("then run this build again (build.bat opens the manager for you automatically).")
sys.exit(1)
