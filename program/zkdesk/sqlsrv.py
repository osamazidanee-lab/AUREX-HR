"""طبقة الاتصال: SQL Server عبر pyodbc في الإنتاج، وSQLite في الاختبارات المحلية فقط (نفس واجهة Db)."""
import json, os, secrets, sqlite3, threading
from contextlib import contextmanager

DRIVERS = ("ODBC Driver 18 for SQL Server", "ODBC Driver 17 for SQL Server", "SQL Server Native Client 11.0", "SQL Server")


def pick_driver():
    import pyodbc
    have = pyodbc.drivers()
    for d in DRIVERS:
        if d in have:
            return d
    raise RuntimeError("لا يوجد تعريف ODBC لـ SQL Server على هذا الجهاز")


def conn_string(server, database, login=None, password=None, trusted=False):
    d = pick_driver()
    s = "DRIVER={%s};SERVER=%s;DATABASE=%s;" % (d, server, database)
    s += "Trusted_Connection=yes;" if trusted else "UID=%s;PWD=%s;" % (login, password)
    if "18" in d:
        s += "Encrypt=yes;TrustServerCertificate=yes;"
    return s + "APP=ZKAttendancePro;"


class Db:
    """واجهة موحّدة: q(sql, params) -> list[dict]، x(sql, params) -> عدد الصفوف، insert(table, data) -> id.
    استعلامات المشروع تستعمل علامات ? وSQL قياسي فقط (بلا LIMIT/TOP) ليعمل على المحرّكين."""

    def __init__(self, raw, kind):
        self.raw, self.kind = raw, kind
        self.lock = threading.RLock()

    # -------- إنشاء
    @classmethod
    def mssql(cls, connstr):
        import pyodbc
        return cls(pyodbc.connect(connstr, autocommit=False, timeout=15), "mssql")

    @classmethod
    def sqlite(cls, path=":memory:"):
        c = sqlite3.connect(path, check_same_thread=False)
        c.execute("PRAGMA foreign_keys=ON")
        return cls(c, "sqlite")

    # -------- تنفيذ
    def q(self, sql, params=()):
        with self.lock:
            cur = self.raw.cursor()
            cur.execute(sql, tuple(params))
            if cur.description is None:
                return []
            cols = [c[0] for c in cur.description]
            return [dict(zip(cols, r)) for r in cur.fetchall()]

    def one(self, sql, params=()):
        r = self.q(sql, params)
        return r[0] if r else None

    def x(self, sql, params=()):
        with self.lock:
            cur = self.raw.cursor()
            cur.execute(sql, tuple(params))
            n = cur.rowcount
            self.raw.commit()
            return n

    def many(self, sql, rows):
        """تنفيذ مجموعة صفوف دفعة واحدة (ذرّي)."""
        rows = [tuple(r) for r in rows]
        if not rows:
            return 0
        with self.lock:
            cur = self.raw.cursor()
            try:
                if self.kind == "mssql":
                    cur.fast_executemany = True
                cur.executemany(sql, rows)
                self.raw.commit()
            except Exception:
                self.raw.rollback()
                raise
            return len(rows)

    def insert(self, table, data):
        cols = list(data)
        marks = ",".join("?" * len(cols))
        sql = "INSERT INTO %s(%s) VALUES(%s)" % (table, ",".join(cols), marks)
        with self.lock:
            cur = self.raw.cursor()
            if self.kind == "mssql":
                cur.execute("SET NOCOUNT ON; " + sql + "; SELECT CAST(SCOPE_IDENTITY() AS INT);", tuple(data[c] for c in cols))
                row = cur.fetchone()
                new_id = row[0] if row else None
            else:
                cur.execute(sql, tuple(data[c] for c in cols))
                new_id = cur.lastrowid
            self.raw.commit()
            return new_id

    @contextmanager
    def tx(self):
        """مجموعة عمليات ذرّية: كلها أو لا شيء."""
        with self.lock:
            try:
                yield self
                self.raw.commit()
            except Exception:
                self.raw.rollback()
                raise

    def close(self):
        try:
            self.raw.close()
        except Exception:
            pass


# ------------------------------------------------------------------ تجهيز قاعدة جديدة (يعمل بصلاحية مدير مرة واحدة)
def provision(server, database, master_key, conn_file, admin_connstr=None):
    """ينشئ القاعدة وحساب SQL مخصّصاً بكلمة سر عشوائية تُحفظ مشفّرة بمفتاح الكود. يُستدعى عند أول تشغيل."""
    import pyodbc
    from . import crypto
    login = "zkapp_" + secrets.token_hex(4)
    pwd = secrets.token_urlsafe(32) + "aA1!"
    admin = admin_connstr or conn_string(server, "master", trusted=True)
    c = pyodbc.connect(admin, autocommit=True, timeout=15)
    cur = c.cursor()
    db = database.replace("]", "")
    cur.execute("IF DB_ID(N'%s') IS NULL CREATE DATABASE [%s]" % (db, db))
    cur.execute("CREATE LOGIN [%s] WITH PASSWORD=N'%s', CHECK_POLICY=OFF, DEFAULT_DATABASE=[%s]" % (login, pwd, db))
    cur.execute("USE [%s]; CREATE USER [%s] FOR LOGIN [%s]; ALTER ROLE db_owner ADD MEMBER [%s]" % (db, login, login, login))
    c.close()
    blob = crypto.seal(crypto.subkey(master_key, "sqlpw"), json.dumps({"login": login, "pwd": pwd}), b"conn")
    os.makedirs(os.path.dirname(conn_file), exist_ok=True)
    open(conn_file, "w", encoding="utf-8").write(json.dumps({"server": server, "database": database, "cred": blob}))


CANDIDATES = [r".\SQLEXPRESS", r"(local)\SQLEXPRESS", "(local)", ".", r".\MSSQLSERVER", r"(localdb)\MSSQLLocalDB", r".\SQLEXPRESS01", r".\SQL2019", r".\SQL2022"]


def detect_server(preferred=None):
    """يجرّب المرشّحين بالترتيب (المُدخل أولاً) ويرجع أول خادم يقبل الاتصال، وإلا (None, آخر خطأ)."""
    import pyodbc
    last = None
    for sv in ([preferred] if preferred else []) + [c for c in CANDIDATES if c != preferred]:
        try:
            pyodbc.connect(conn_string(sv, "master", trusted=True), timeout=5).close()
            return sv, None
        except Exception as e:
            last = e
    return None, last


def provision_local(conn_file, db_file="zkdata.db"):
    """قاعدة محلية مدمجة (SQLite) تعمل بلا تثبيت أي شيء؛ تُستعمل عند غياب SQL Server."""
    os.makedirs(os.path.dirname(conn_file), exist_ok=True)
    open(conn_file, "w", encoding="utf-8").write(json.dumps({"kind": "sqlite", "file": db_file}))


def open_db(conn_file, master_key):
    from . import crypto
    cfg = json.load(open(conn_file, encoding="utf-8"))
    if cfg.get("kind") == "sqlite":
        return Db.sqlite(os.path.join(os.path.dirname(conn_file), cfg["file"]))
    cred = json.loads(crypto.unseal(crypto.subkey(master_key, "sqlpw"), cfg["cred"], b"conn"))
    return Db.mssql(conn_string(cfg["server"], cfg["database"], cred["login"], cred["pwd"]))
