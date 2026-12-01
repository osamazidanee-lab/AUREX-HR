"""مخطط الجداول (المرحلة 1) بصيغتين: T-SQL للإنتاج وSQLite للاختبار. التحديثات عبر قائمة هجرات مرقّمة."""

_COMMON_COLS = {
    "meta": "k NVARCHAR(100) PRIMARY KEY, v NVARCHAR(MAX) NOT NULL",
}

MSSQL = [
    """IF OBJECT_ID('meta') IS NULL CREATE TABLE meta(k NVARCHAR(100) PRIMARY KEY, v NVARCHAR(MAX) NOT NULL)""",
    """IF OBJECT_ID('users') IS NULL CREATE TABLE users(
        id INT IDENTITY PRIMARY KEY, username NVARCHAR(60) NOT NULL UNIQUE, full_name NVARCHAR(120) NOT NULL DEFAULT '',
        pass_hash NVARCHAR(400) NOT NULL, role NVARCHAR(20) NOT NULL DEFAULT 'viewer', perms NVARCHAR(400) NOT NULL DEFAULT '',
        active BIT NOT NULL DEFAULT 1, created NVARCHAR(20) NOT NULL DEFAULT '', last_login NVARCHAR(20) NOT NULL DEFAULT '')""",
    """IF OBJECT_ID('departments') IS NULL CREATE TABLE departments(
        id INT IDENTITY PRIMARY KEY, name_ar NVARCHAR(120) NOT NULL UNIQUE, name_en NVARCHAR(120) NOT NULL DEFAULT '', manager NVARCHAR(120) NOT NULL DEFAULT '')""",
    """IF OBJECT_ID('shifts') IS NULL CREATE TABLE shifts(
        id INT IDENTITY PRIMARY KEY, name NVARCHAR(120) NOT NULL, start_t NVARCHAR(5) NOT NULL DEFAULT '08:00', end_t NVARCHAR(5) NOT NULL DEFAULT '16:00',
        grace_min INT NOT NULL DEFAULT 10, break_min INT NOT NULL DEFAULT 0, ot_mult FLOAT NOT NULL DEFAULT 1.5,
        weekend NVARCHAR(20) NOT NULL DEFAULT '4,5', active BIT NOT NULL DEFAULT 1)""",
    """IF OBJECT_ID('employees') IS NULL CREATE TABLE employees(
        id INT IDENTITY PRIMARY KEY, code NVARCHAR(30) NOT NULL UNIQUE, name_ar NVARCHAR(120) NOT NULL DEFAULT '', name_en NVARCHAR(120) NOT NULL DEFAULT '',
        dept_id INT NULL REFERENCES departments(id) ON DELETE SET NULL, job_title NVARCHAR(120) NOT NULL DEFAULT '',
        shift_id INT NULL REFERENCES shifts(id) ON DELETE SET NULL, hire_date NVARCHAR(10) NOT NULL DEFAULT '',
        salary_type NVARCHAR(10) NOT NULL DEFAULT 'hourly',
        phone NVARCHAR(500) NOT NULL DEFAULT '', national_id NVARCHAR(500) NOT NULL DEFAULT '', email NVARCHAR(500) NOT NULL DEFAULT '',
        hourly_rate NVARCHAR(200) NOT NULL DEFAULT '', base_salary NVARCHAR(200) NOT NULL DEFAULT '', allowances NVARCHAR(200) NOT NULL DEFAULT '',
        auth_methods NVARCHAR(100) NOT NULL DEFAULT 'finger,palm,password,card,face', card_no NVARCHAR(40) NOT NULL DEFAULT '',
        device_uid INT NOT NULL DEFAULT 0, notes NVARCHAR(MAX) NOT NULL DEFAULT '', active BIT NOT NULL DEFAULT 1)""",
]

SQLITE = [
    "CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT NOT NULL)",
    """CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL UNIQUE, full_name TEXT NOT NULL DEFAULT '',
        pass_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'viewer', perms TEXT NOT NULL DEFAULT '', active INTEGER NOT NULL DEFAULT 1,
        created TEXT NOT NULL DEFAULT '', last_login TEXT NOT NULL DEFAULT '')""",
    """CREATE TABLE IF NOT EXISTS departments(id INTEGER PRIMARY KEY AUTOINCREMENT, name_ar TEXT NOT NULL UNIQUE, name_en TEXT NOT NULL DEFAULT '', manager TEXT NOT NULL DEFAULT '')""",
    """CREATE TABLE IF NOT EXISTS shifts(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, start_t TEXT NOT NULL DEFAULT '08:00', end_t TEXT NOT NULL DEFAULT '16:00',
        grace_min INTEGER NOT NULL DEFAULT 10, break_min INTEGER NOT NULL DEFAULT 0, ot_mult REAL NOT NULL DEFAULT 1.5, weekend TEXT NOT NULL DEFAULT '4,5', active INTEGER NOT NULL DEFAULT 1)""",
    """CREATE TABLE IF NOT EXISTS employees(id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT NOT NULL UNIQUE, name_ar TEXT NOT NULL DEFAULT '', name_en TEXT NOT NULL DEFAULT '',
        dept_id INTEGER REFERENCES departments(id) ON DELETE SET NULL, job_title TEXT NOT NULL DEFAULT '', shift_id INTEGER REFERENCES shifts(id) ON DELETE SET NULL,
        hire_date TEXT NOT NULL DEFAULT '', salary_type TEXT NOT NULL DEFAULT 'hourly', phone TEXT NOT NULL DEFAULT '', national_id TEXT NOT NULL DEFAULT '',
        email TEXT NOT NULL DEFAULT '', hourly_rate TEXT NOT NULL DEFAULT '', base_salary TEXT NOT NULL DEFAULT '', allowances TEXT NOT NULL DEFAULT '',
        auth_methods TEXT NOT NULL DEFAULT 'finger,palm,password,card,face', card_no TEXT NOT NULL DEFAULT '', device_uid INTEGER NOT NULL DEFAULT 0,
        notes TEXT NOT NULL DEFAULT '', active INTEGER NOT NULL DEFAULT 1)""",
]

VERSION = 1


def create(db):
    for stmt in (MSSQL if db.kind == "mssql" else SQLITE):
        db.x(stmt)
    if not db.one("SELECT v FROM meta WHERE k=?", ("schema",)):
        db.insert("meta", {"k": "schema", "v": str(VERSION)})
