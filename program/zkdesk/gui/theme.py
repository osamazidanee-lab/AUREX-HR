"""مظهر زجاجي (Glassmorphism) + أيقونات مرسومة بالكود (بلا ملفات خارجية)."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap

QSS = """
QMainWindow, QDialog { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #0f1c3f, stop:0.5 #24305e, stop:1 #4b2a6b); }
QWidget { color: #eef2ff; font-size: 13px; }
QStackedWidget, QStackedWidget > QWidget { background: transparent; }
QLabel { background: transparent; }
QGroupBox { background: rgba(255,255,255,0.10); border: 1px solid rgba(255,255,255,0.28); border-radius: 14px; margin-top: 16px; padding: 14px 10px 10px 10px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top right; right: 16px; padding: 0 8px; color: #a5d8ff; }
QListWidget, QTableWidget, QPlainTextEdit, QTextEdit { background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.25); border-radius: 12px; gridline-color: rgba(255,255,255,0.12); selection-background-color: rgba(120,170,255,0.45); alternate-background-color: rgba(255,255,255,0.04); }
QHeaderView::section { background: rgba(255,255,255,0.14); color: #dbe6ff; border: none; padding: 6px; font-weight: 600; }
QLineEdit, QSpinBox, QComboBox, QDateEdit { background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.30); border-radius: 10px; padding: 6px 10px; selection-background-color: #5b8cff; }
QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QDateEdit:focus, QPlainTextEdit:focus { border: 1px solid #8fb4ff; background: rgba(255,255,255,0.18); }
QComboBox QAbstractItemView { background: #1d2a55; color: #eef2ff; selection-background-color: #4b6fe0; border-radius: 8px; }
QPushButton { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 rgba(255,255,255,0.28), stop:1 rgba(255,255,255,0.10)); border: 1px solid rgba(255,255,255,0.38); border-radius: 11px; padding: 7px 16px; font-weight: 600; }
QPushButton:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 rgba(150,190,255,0.50), stop:1 rgba(120,150,255,0.25)); border-color: #bcd2ff; }
QPushButton:pressed { background: rgba(90,130,255,0.55); }
QPushButton:disabled { color: rgba(255,255,255,0.4); }
QCheckBox { spacing: 8px; background: transparent; }
QListWidget#side { background: rgba(255,255,255,0.10); border: 1px solid rgba(255,255,255,0.30); border-radius: 18px; padding: 8px; outline: none; }
QListWidget#side::item { padding: 11px 10px; margin: 3px 2px; border-radius: 12px; }
QListWidget#side::item:hover { background: rgba(255,255,255,0.14); }
QListWidget#side::item:selected { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 rgba(120,170,255,0.55), stop:1 rgba(170,120,255,0.45)); border: 1px solid rgba(255,255,255,0.45); color: white; }
QScrollBar:vertical { background: transparent; width: 10px; } QScrollBar::handle:vertical { background: rgba(255,255,255,0.30); border-radius: 5px; min-height: 24px; }
QScrollBar:horizontal { background: transparent; height: 10px; } QScrollBar::handle:horizontal { background: rgba(255,255,255,0.30); border-radius: 5px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QMessageBox, QMessageBox QLabel { background: #1d2a55; }
QFrame#card { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 rgba(255,255,255,0.20), stop:1 rgba(255,255,255,0.07)); border: 1px solid rgba(255,255,255,0.34); border-radius: 18px; }
QFrame#card QLabel#big { font-size: 34px; font-weight: 700; color: #ffffff; }
QFrame#card QLabel#cap { font-size: 13px; color: #cfe0ff; }
QLabel#title { font-size: 22px; font-weight: 700; color: #ffffff; }
QLabel#hint { color: #b9c8ee; }
QTabWidget::pane { border: 1px solid rgba(255,255,255,0.28); border-radius: 12px; background: rgba(255,255,255,0.06); top: -1px; }
QTabBar::tab { background: rgba(255,255,255,0.10); border: 1px solid rgba(255,255,255,0.22); padding: 7px 16px; margin: 2px; border-radius: 10px; }
QTabBar::tab:selected { background: rgba(120,170,255,0.45); }
QTimeEdit { background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.30); border-radius: 10px; padding: 6px 10px; }
QDoubleSpinBox { background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.30); border-radius: 10px; padding: 6px 10px; }
QScrollArea { background: transparent; border: 1px solid rgba(255,255,255,0.25); border-radius: 12px; }
QScrollArea > QWidget > QWidget { background: transparent; }
QPushButton#dock { padding: 0; border-radius: 13px; min-width: 40px; max-width: 40px; min-height: 40px; max-height: 40px; }
QPushButton#back { padding: 8px 18px; font-size: 14px; }
QToolTip { background: #1d2a55; color: white; border: 1px solid #8fb4ff; padding: 5px; }
"""


def _pix(draw, size=64, color="#ffffff"):
    pm = QPixmap(size, size); pm.fill(Qt.transparent)
    p = QPainter(pm); p.setRenderHint(QPainter.Antialiasing)
    pen = QPen(QColor(color), size / 14, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin); p.setPen(pen); p.setBrush(Qt.NoBrush)
    draw(p, size); p.end()
    return pm


def _dash(p, s):
    for i, (x, y) in enumerate(((.18, .18), (.55, .18), (.18, .55), (.55, .55))):
        p.drawRoundedRect(QRectF(x * s, y * s, .27 * s, .27 * s), s * .06, s * .06)


def _plus(p, s):
    p.drawEllipse(QRectF(.12 * s, .12 * s, .76 * s, .76 * s)); p.drawLine(QPointF(.5 * s, .3 * s), QPointF(.5 * s, .7 * s)); p.drawLine(QPointF(.3 * s, .5 * s), QPointF(.7 * s, .5 * s))


def _people(p, s):
    p.drawEllipse(QRectF(.34 * s, .14 * s, .32 * s, .32 * s))
    path = QPainterPath(); path.moveTo(.15 * s, .86 * s); path.cubicTo(.15 * s, .56 * s, .85 * s, .56 * s, .85 * s, .86 * s); p.drawPath(path)


def _db(p, s):
    p.drawEllipse(QRectF(.18 * s, .12 * s, .64 * s, .22 * s)); p.drawLine(QPointF(.18 * s, .23 * s), QPointF(.18 * s, .75 * s)); p.drawLine(QPointF(.82 * s, .23 * s), QPointF(.82 * s, .75 * s))
    path = QPainterPath(); path.moveTo(.18 * s, .5 * s); path.arcTo(QRectF(.18 * s, .39 * s, .64 * s, .22 * s), 180, 180); p.drawPath(path)
    path = QPainterPath(); path.moveTo(.18 * s, .75 * s); path.arcTo(QRectF(.18 * s, .64 * s, .64 * s, .22 * s), 180, 180); p.drawPath(path)


def _tg(p, s):
    path = QPainterPath(); path.moveTo(.88 * s, .16 * s); path.lineTo(.12 * s, .46 * s); path.lineTo(.38 * s, .56 * s); path.lineTo(.46 * s, .84 * s); path.lineTo(.6 * s, .64 * s); path.lineTo(.78 * s, .78 * s); path.closeSubpath(); p.drawPath(path)


def _gear(p, s):
    p.drawEllipse(QRectF(.34 * s, .34 * s, .32 * s, .32 * s)); p.drawEllipse(QRectF(.2 * s, .2 * s, .6 * s, .6 * s))
    for a in range(8):
        import math
        x, y = math.cos(a * math.pi / 4), math.sin(a * math.pi / 4)
        p.drawLine(QPointF((.5 + .30 * x) * s, (.5 + .30 * y) * s), QPointF((.5 + .42 * x) * s, (.5 + .42 * y) * s))


def _key(p, s):
    p.drawEllipse(QRectF(.12 * s, .3 * s, .3 * s, .3 * s)); p.drawLine(QPointF(.42 * s, .45 * s), QPointF(.88 * s, .45 * s)); p.drawLine(QPointF(.72 * s, .45 * s), QPointF(.72 * s, .62 * s)); p.drawLine(QPointF(.84 * s, .45 * s), QPointF(.84 * s, .58 * s))


def _shield(p, s):
    path = QPainterPath(); path.moveTo(.5 * s, .1 * s); path.lineTo(.84 * s, .24 * s); path.lineTo(.8 * s, .55 * s); path.cubicTo(.76 * s, .75 * s, .6 * s, .86 * s, .5 * s, .92 * s)
    path.cubicTo(.4 * s, .86 * s, .24 * s, .75 * s, .2 * s, .55 * s); path.lineTo(.16 * s, .24 * s); path.closeSubpath(); p.drawPath(path)
    p.drawLine(QPointF(.36 * s, .5 * s), QPointF(.47 * s, .62 * s)); p.drawLine(QPointF(.47 * s, .62 * s), QPointF(.68 * s, .38 * s))


ICONS = {"dash": _dash, "new": _plus, "customers": _people, "db": _db, "telegram": _tg, "settings": _gear, "key": _key, "shield": _shield}


def _emp(p, s):
    p.drawEllipse(QRectF(.2 * s, .16 * s, .26 * s, .26 * s)); p.drawEllipse(QRectF(.56 * s, .22 * s, .22 * s, .22 * s))
    path = QPainterPath(); path.moveTo(.08 * s, .84 * s); path.cubicTo(.08 * s, .52 * s, .6 * s, .52 * s, .6 * s, .84 * s); p.drawPath(path)
    path = QPainterPath(); path.moveTo(.64 * s, .6 * s); path.cubicTo(.8 * s, .56 * s, .92 * s, .66 * s, .92 * s, .82 * s); p.drawPath(path)


def _building(p, s):
    p.drawRoundedRect(QRectF(.22 * s, .12 * s, .56 * s, .76 * s), s * .05, s * .05)
    for x in (.34, .56):
        for y in (.24, .42, .6):
            p.drawRect(QRectF(x * s, y * s, .1 * s, .08 * s))


def _clock(p, s):
    p.drawEllipse(QRectF(.12 * s, .12 * s, .76 * s, .76 * s)); p.drawLine(QPointF(.5 * s, .5 * s), QPointF(.5 * s, .28 * s)); p.drawLine(QPointF(.5 * s, .5 * s), QPointF(.66 * s, .6 * s))


def _finger(p, s):
    for i, r in enumerate((.12, .22, .32, .42)):
        path = QPainterPath(); path.moveTo((.5 - r) * s, .78 * s); path.arcTo(QRectF((.5 - r) * s, (.5 - r * 1.3) * s, 2 * r * s, 2 * r * 1.3 * s), 180, -180 if i % 2 == 0 else -180); p.drawPath(path)
    p.drawLine(QPointF(.5 * s, .5 * s), QPointF(.5 * s, .85 * s))


def _chart(p, s):
    p.drawLine(QPointF(.14 * s, .86 * s), QPointF(.86 * s, .86 * s))
    for x, h in ((.22, .3), (.42, .5), (.62, .7)):
        p.drawRect(QRectF(x * s, (.86 - h) * s, .14 * s, h * s))


def _money(p, s):
    p.drawEllipse(QRectF(.12 * s, .12 * s, .76 * s, .76 * s)); p.drawLine(QPointF(.5 * s, .26 * s), QPointF(.5 * s, .74 * s))
    path = QPainterPath(); path.moveTo(.62 * s, .38 * s); path.cubicTo(.56 * s, .3 * s, .38 * s, .32 * s, .4 * s, .44 * s); path.cubicTo(.42 * s, .54 * s, .62 * s, .5 * s, .6 * s, .62 * s); path.cubicTo(.58 * s, .7 * s, .4 * s, .7 * s, .36 * s, .6 * s); p.drawPath(path)


def _cal(p, s):
    p.drawRoundedRect(QRectF(.14 * s, .2 * s, .72 * s, .66 * s), s * .06, s * .06); p.drawLine(QPointF(.14 * s, .38 * s), QPointF(.86 * s, .38 * s))
    p.drawLine(QPointF(.34 * s, .12 * s), QPointF(.34 * s, .26 * s)); p.drawLine(QPointF(.66 * s, .12 * s), QPointF(.66 * s, .26 * s))


def _device(p, s):
    p.drawRoundedRect(QRectF(.26 * s, .1 * s, .48 * s, .8 * s), s * .07, s * .07); p.drawRect(QRectF(.34 * s, .18 * s, .32 * s, .22 * s)); p.drawEllipse(QRectF(.4 * s, .52 * s, .2 * s, .2 * s))


def _gift(p, s):
    p.drawRoundedRect(QRectF(.16 * s, .4 * s, .68 * s, .46 * s), s * .05, s * .05); p.drawRect(QRectF(.12 * s, .28 * s, .76 * s, .14 * s))
    p.drawLine(QPointF(.5 * s, .28 * s), QPointF(.5 * s, .86 * s))
    path = QPainterPath(); path.moveTo(.5 * s, .28 * s); path.cubicTo(.3 * s, .06 * s, .16 * s, .26 * s, .5 * s, .28 * s); p.drawPath(path)
    path = QPainterPath(); path.moveTo(.5 * s, .28 * s); path.cubicTo(.7 * s, .06 * s, .84 * s, .26 * s, .5 * s, .28 * s); p.drawPath(path)


def _list(p, s):
    for y in (.26, .5, .74):
        p.drawLine(QPointF(.34 * s, y * s), QPointF(.86 * s, y * s)); p.drawEllipse(QRectF(.14 * s, (y - .04) * s, .08 * s, .08 * s))


def _cycle(p, s):
    path = QPainterPath(); path.arcMoveTo(QRectF(.16 * s, .16 * s, .68 * s, .68 * s), 40); path.arcTo(QRectF(.16 * s, .16 * s, .68 * s, .68 * s), 40, 250); p.drawPath(path)
    p.drawLine(QPointF(.74 * s, .12 * s), QPointF(.8 * s, .3 * s)); p.drawLine(QPointF(.8 * s, .3 * s), QPointF(.62 * s, .34 * s))


def _leave(p, s):
    p.drawEllipse(QRectF(.54 * s, .12 * s, .26 * s, .26 * s))
    path = QPainterPath(); path.moveTo(.1 * s, .86 * s); path.cubicTo(.3 * s, .5 * s, .6 * s, .5 * s, .9 * s, .86 * s); p.drawPath(path); p.drawLine(QPointF(.1 * s, .86 * s), QPointF(.9 * s, .86 * s))


def _lock(p, s):
    p.drawRoundedRect(QRectF(.2 * s, .44 * s, .6 * s, .42 * s), s * .06, s * .06)
    path = QPainterPath(); path.moveTo(.32 * s, .44 * s); path.lineTo(.32 * s, .32 * s); path.arcTo(QRectF(.32 * s, .12 * s, .36 * s, .4 * s), 180, -180); path.lineTo(.68 * s, .44 * s); p.drawPath(path)


def _pm(p, s):
    p.drawLine(QPointF(.18 * s, .3 * s), QPointF(.5 * s, .3 * s)); p.drawLine(QPointF(.34 * s, .14 * s), QPointF(.34 * s, .46 * s)); p.drawLine(QPointF(.5 * s, .74 * s), QPointF(.82 * s, .74 * s))
    p.drawLine(QPointF(.66 * s, .58 * s), QPointF(.66 * s, .9 * s)) if False else None


def _home(p, s):
    path = QPainterPath(); path.moveTo(.12 * s, .48 * s); path.lineTo(.5 * s, .14 * s); path.lineTo(.88 * s, .48 * s); p.drawPath(path)
    p.drawRect(QRectF(.24 * s, .46 * s, .52 * s, .4 * s)); p.drawRect(QRectF(.42 * s, .62 * s, .16 * s, .24 * s))


def _wallet(p, s):
    p.drawRoundedRect(QRectF(.12 * s, .26 * s, .76 * s, .56 * s), s * .08, s * .08); p.drawLine(QPointF(.12 * s, .4 * s), QPointF(.88 * s, .4 * s)); p.drawEllipse(QRectF(.66 * s, .5 * s, .12 * s, .12 * s))


ICONS.update({"wallet": _wallet, "gift": _gift, "list": _list, "cycle": _cycle, "leave": _leave, "lock": _lock, "home": _home, "pm": _pm})
ICONS.update({"emp": _emp, "dept": _building, "shift": _clock, "finger": _finger, "chart": _chart, "money": _money, "cal": _cal, "device": _device})


def icon(name, color="#ffffff"):
    return QIcon(_pix(ICONS[name], 64, color))


def apply(app):
    app.setStyleSheet(QSS)
