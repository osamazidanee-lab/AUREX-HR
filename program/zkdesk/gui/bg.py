"""خلفية متحركة بألوان فاخمة (تتبدّل مع كل قسم) + بلاطات أيقونات زجاجية."""
import math
from PySide6.QtCore import QPointF, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QRadialGradient
from PySide6.QtWidgets import QAbstractButton, QSizePolicy, QWidget
from . import theme

# لوحات ألوان لكل قسم: [الأساس، 4 كرات لونية]
PALETTES = {
    # الرئيسية: كرات ضوئية بلون "الفينيق البرونزي" (نفس تدرّج شعار AUREX HR) بدل الكرات البنفسجية/
    # الوردية/السماوية القديمة اللي ما كان لها أي علاقة بألوان الشعار.
    "home": ["#f3ece1", "#c9a08c", "#a4725b", "#d9b08f", "#8f5f4b"],
    "employees": ["#0a1233", "#3b82f6", "#b9875a", "#06b6d4", "#22d3ee"],
    "departments": ["#101436", "#ac7d45", "#b9875a", "#0ea5e9", "#f472b6"],
    "shifts": ["#0c1432", "#0ea5e9", "#ac7d45", "#22d3ee", "#c9a06e"],
    "leaves": ["#08202b", "#14b8a6", "#22c55e", "#38bdf8", "#facc15"],
    "loans": ["#1a1230", "#f59e0b", "#ef4444", "#b9875a", "#fb7185"],
    "adjust": ["#1b1130", "#ec4899", "#f97316", "#b9875a", "#fde047"],
    "devices": ["#071a2e", "#06b6d4", "#3b82f6", "#10b981", "#818cf8"],
    "reports": ["#0e1136", "#b9875a", "#3b82f6", "#22d3ee", "#f472b6"],
    "payroll": ["#08241f", "#10b981", "#22d3ee", "#facc15", "#34d399"],
    "settings": ["#14162e", "#64748b", "#ac7d45", "#38bdf8", "#c9a06e"],
    "users": ["#1c1030", "#d946ef", "#ac7d45", "#f43f5e", "#38bdf8"],
    "audit": ["#14182b", "#64748b", "#0ea5e9", "#c9a06e", "#f59e0b"],
    "license": ["#1c1426", "#f59e0b", "#ec4899", "#b9875a", "#22d3ee"],
}


def _lerp(a, b, t):
    return QColor(int(a.red() + (b.red() - a.red()) * t), int(a.green() + (b.green() - a.green()) * t), int(a.blue() + (b.blue() - a.blue()) * t))


class AnimatedBackground(QWidget):
    """خلفية: تدرّج داكن + 4 كرات ضوئية تتحرك ببطء، وتنتقل بسلاسة بين لوحات الألوان.
    FPS 20 بدل 30 (أخف على المعالج بشكل ملحوظ، والفرق البصري غير محسوس عملياً لحركة بطيئة كهاي)، وتوقّف
    الرسم تماماً لما تكون النافذة مصغّرة (Minimize) أو غير ظاهرة — قبل هيك كان الرسم يستمر حتى لو الشاشة
    مصغّرة، وهذا كان يستهلك معالج بلا داعي طول فترة فتح البرنامج (أحد أسباب "البرنامج ثقيل")."""
    FPS = 20

    def __init__(self, parent=None, theme_name="home"):
        super().__init__(parent)
        self.t = 0.0
        self.cur = [QColor(c) for c in PALETTES[theme_name]]
        self.tgt = list(self.cur)
        self.timer = QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(int(1000 / self.FPS))
        self.setAttribute(Qt.WA_OpaquePaintEvent, True)

    def set_theme(self, name):
        self.tgt = [QColor(c) for c in PALETTES.get(name, PALETTES["home"])]

    def tick(self):
        w = self.window()
        if not self.isVisible() or (w and w.isMinimized()):
            return
        self.t += 0.012
        self.cur = [_lerp(a, b, 0.07) for a, b in zip(self.cur, self.tgt)]
        self.update()

    def paintEvent(self, e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height(); m = max(w, h)
        g = QLinearGradient(0, 0, w, h); g.setColorAt(0, QColor("#ffffff")); g.setColorAt(1, _lerp(QColor("#ffffff"), self.cur[1], 0.05)); p.fillRect(self.rect(), g)
        spec = ((.22, .25, .30, .22, 0.9, 0.7, 0.0, .55), (.78, .30, .26, .28, 0.6, 1.1, 1.6, .50), (.30, .80, .28, .20, 1.2, 0.8, 3.1, .48), (.82, .82, .24, .24, 0.8, 0.5, 4.4, .42))
        for i, (cx, cy, ax, ay, sx, sy, ph, rad) in enumerate(spec):
            x = (cx + ax * math.cos(self.t * sx + ph)) * w; y = (cy + ay * math.sin(self.t * sy + ph * 1.3)) * h
            col = self.cur[1 + i]; r = rad * m
            rg = QRadialGradient(QPointF(x, y), r); c1, c0 = QColor(col), QColor(col); c1.setAlpha(58); c0.setAlpha(0)
            rg.setColorAt(0, c1); rg.setColorAt(.55, QColor(col.red(), col.green(), col.blue(), 22)); rg.setColorAt(1, c0)
            p.setPen(Qt.NoPen); p.setBrush(QBrush(rg)); p.drawEllipse(QPointF(x, y), r, r)
        # لمعة خفيفة (نجوم صغيرة)
        p.setPen(Qt.NoPen)
        for i in range(26):
            sx = (math.sin(i * 12.9898) * 43758.5453) % 1; sy = (math.sin(i * 78.233) * 12345.678) % 1
            a = int(40 + 60 * (0.5 + 0.5 * math.sin(self.t * 2 + i)))
            p.setBrush(QColor(self.cur[1].red(), self.cur[1].green(), self.cur[1].blue(), a // 3)); p.drawEllipse(QPointF(abs(sx) * w, abs(sy) * h), 1.4, 1.4)
        p.end()


class GlassTile(QAbstractButton):
    """بلاطة زجاجية: شارة أيقونة بتدرّج لوني + عنوان + وصف. تتوهّج عند المرور.
    حجم مصغّر وثابت دائماً (طلب المستخدم المباشر: ما بدو الأيقونات تكبر/تصغر أو "تختفي وترجع" حسب مقاس
    النافذة) — self.scale يبقى 1.0 طول الوقت، وما حدا بينادي set_scale من MainWindow بعد اليوم."""
    BASE_H = 92

    def __init__(self, key, title, icon, c1, c2, sub="", parent=None):
        super().__init__(parent)
        self.key, self.title, self.icon_name, self.c1, self.c2, self.sub = key, title, icon, QColor(c1), QColor(c2), sub
        self.scale = 1.0
        self.setMinimumSize(78, 86); self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed); self.setFixedHeight(self.BASE_H); self.setCursor(Qt.PointingHandCursor); self.setToolTip(sub or title)
        self.hover = 0.0; self.target = 0.0
        self.timer = QTimer(self); self.timer.timeout.connect(self._anim)

    def enterEvent(self, e):
        self.target = 1.0; self.timer.start(16); super().enterEvent(e)

    def leaveEvent(self, e):
        self.target = 0.0; self.timer.start(16); super().leaveEvent(e)

    def _anim(self):
        self.hover += (self.target - self.hover) * 0.25
        if abs(self.target - self.hover) < 0.01:
            self.hover = self.target; self.timer.stop()
        self.update()

    def sizeHint(self):
        # FlowLayout (الحاوي لمجموعات بلاطات الرئيسية) يستخدم sizeHint مباشرة لحساب حجم كل بلاطة. حجم مصغّر
        # وثابت دائماً (self.scale ثابتة على 1.0 — انظر تعليق الصنف أعلاه).
        return QSize(int(104 * self.scale), int(self.BASE_H * self.scale))

    def paintEvent(self, e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.SmoothPixmapTransform)
        hv = self.hover; down = self.isDown()
        r = QRectF(self.rect()).adjusted(3, 3 - hv * 2, -3, -3 - hv * 2 + (2 if down else 0))
        path = QPainterPath(); path.addRoundedRect(r, 16, 16)
        # تدرّج البلاطة نفسه صار عاجي دافئ بدل الأبيض المائل للبنفسجي (indigo-50) القديم، وحدّ المرور
        # صار برونزياً (يطابق لون شعار الفينيق) بدل الحدّ البنفسجي (indigo-500) اللي ما كان له علاقة
        # بهوية البرنامج.
        bg = QLinearGradient(r.topLeft(), r.bottomRight()); bg.setColorAt(0, QColor(255, 255, 255, int(215 + 30 * hv))); bg.setColorAt(1, QColor(246, 239, 230, int(180 + 55 * hv)))
        p.fillPath(path, bg)
        # توهّج لوني خفيف عند المرور
        if hv > 0:
            glow = QRadialGradient(r.center().x(), r.top() + 28, r.width() * .8); gc = QColor(self.c1); gc.setAlpha(int(70 * hv)); glow.setColorAt(0, gc); glow.setColorAt(1, QColor(0, 0, 0, 0)); p.fillPath(path, glow)
        pen = QPen(QColor(164, 114, 91, int(70 + 120 * hv))); pen.setWidthF(1.1); p.setPen(pen); p.drawPath(path)
        # شارة الأيقونة: حجم مصغّر وثابت (لا يتبع مقاس النافذة بعد اليوم).
        sz = max(30, min(58, 40 * self.scale)); badge = QRectF(r.center().x() - sz / 2, r.top() + 10 * self.scale, sz, sz)
        bp = QPainterPath(); bp.addRoundedRect(badge, 13, 13)
        bgrad = QLinearGradient(badge.topLeft(), badge.bottomRight()); bgrad.setColorAt(0, self.c1); bgrad.setColorAt(1, self.c2); p.fillPath(bp, bgrad)
        shine = QLinearGradient(badge.topLeft(), badge.bottomLeft()); shine.setColorAt(0, QColor(255, 255, 255, 90)); shine.setColorAt(.5, QColor(255, 255, 255, 0)); p.fillPath(bp, shine)
        pm = theme.icon(self.icon_name).pixmap(64, 64); p.drawPixmap(QRectF(badge.x() + sz * .21, badge.y() + sz * .21, sz * .58, sz * .58), pm, QRectF(pm.rect()))
        # العنوان فقط (بلا وصف فرعي — ما في مساحة كافية ببلاطة مصغّرة، والوصف أصلاً موجود كـ tooltip).
        p.setPen(QColor("#2a2015")); f = QFont(self.font()); f.setPointSizeF(max(6.8, 8 * self.scale)); f.setBold(True); p.setFont(f)
        p.drawText(QRectF(r.x() + 3, badge.bottom() + 4, r.width() - 6, 28), Qt.AlignHCenter | Qt.AlignTop | Qt.TextWordWrap, self.title)
        p.end()
