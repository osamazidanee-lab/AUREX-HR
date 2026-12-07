"""مظهر زجاجي (Glassmorphism) + أيقونات مرسومة بالكود (بلا ملفات خارجية)."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap

QSS = """
/* نمط "زجاجي باستيل" (Pastel Glass) — هوية اللون الأساسية تحوّلت من الذهبي القديم لبنفسجي/وردي ناعم مع
   خلفية فاتحة لافندر-وردي-نعناعي، حسب التصميم اللي اختاره المستخدم من 3 مقترحات. */
QMainWindow, QDialog { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #f3e7d4, stop:0.5 #fdf2f8, stop:1 #ecfeff); }
QWidget { color: #1e293b; font-size: 13px; }
QStackedWidget, QStackedWidget > QWidget { background: transparent; }
QLabel { background: transparent; }
QGroupBox { background: rgba(255,255,255,0.75); border: 1px solid rgba(201,160,110,0.35); border-radius: 14px; margin-top: 16px; padding: 14px 10px 10px 10px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top right; right: 16px; padding: 0 8px; color: #7a5230; }
QListWidget, QTableWidget, QPlainTextEdit, QTextEdit, QTextBrowser { background: rgba(255,255,255,0.88); border: 1px solid rgba(201,160,110,0.32); border-radius: 12px; gridline-color: rgba(201,160,110,0.18); selection-background-color: rgba(201,160,110,0.32); selection-color: #2a2015; alternate-background-color: rgba(201,160,110,0.06); }
QHeaderView::section { background: rgba(201,160,110,0.18); color: #7a5230; border: none; padding: 6px; font-weight: 700; }
QTableCornerButton::section { background: rgba(201,160,110,0.18); border: none; }
QLineEdit, QSpinBox, QComboBox, QDateEdit, QTimeEdit, QDoubleSpinBox { background: rgba(255,255,255,0.95); border: 1px solid rgba(201,160,110,0.45); border-radius: 10px; padding: 6px 10px; selection-background-color: #9a6a3c; selection-color: white; }
QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QDateEdit:focus, QPlainTextEdit:focus, QTimeEdit:focus, QDoubleSpinBox:focus { border: 1px solid #9a6a3c; background: #ffffff; }
QComboBox QAbstractItemView { background: #ffffff; color: #1e293b; selection-background-color: #f3e7d4; selection-color: #4a3220; border: 1px solid #d9b98a; border-radius: 8px; }
QPushButton { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 rgba(255,255,255,0.98), stop:1 rgba(243,231,212,0.85)); border: 1px solid rgba(201,160,110,0.5); border-radius: 11px; padding: 7px 16px; font-weight: 600; color: #2a2015; }
QPushButton:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #f3e7d4, stop:1 #e8d2ab); border-color: #9a6a3c; }
QPushButton:pressed { background: #c9a06e; }
QPushButton:disabled { color: rgba(30,41,59,0.38); border-color: rgba(150,125,95,0.2); background: rgba(241,245,249,0.8); }
QPushButton:default { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #c9a06e, stop:1 #9a6a3c); color: #ffffff; border: 1px solid #7a5230; }
/* أزرار أيقونة صغيرة بحجم ثابت (🔌✏️🗑 ببطاقة الجهاز، 🔄 سحب اسم الجهاز، EN/AR): padding الافتراضي أعلاه
   (7px 16px) يعني 32px حشو أفقي وحده — أكبر من عرض هذه الأزرار (30-40px) بالكامل، فما يضل أي مساحة لرسم
   الرمز/النص، ويظهر الزر فارغاً تماماً بلا أي أيقونة ظاهرة. حشو أصغر بكثير يحل المشكلة. */
QPushButton#iconbtn { padding: 2px; }
QCheckBox, QRadioButton { spacing: 8px; background: transparent; }
QListWidget#side { background: rgba(255,255,255,0.8); border: 1px solid rgba(201,160,110,0.35); border-radius: 18px; padding: 8px; outline: none; }
QListWidget#side::item { padding: 11px 10px; margin: 3px 2px; border-radius: 12px; }
QListWidget#side::item:hover { background: rgba(201,160,110,0.12); }
QListWidget#side::item:selected { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 rgba(201,160,110,0.35), stop:1 rgba(244,114,182,0.28)); border: 1px solid rgba(154,106,60,0.5); color: #2a2015; }
QScrollBar:vertical { background: transparent; width: 10px; } QScrollBar::handle:vertical { background: rgba(201,160,110,0.4); border-radius: 5px; min-height: 24px; }
QScrollBar:horizontal { background: transparent; height: 10px; } QScrollBar::handle:horizontal { background: rgba(201,160,110,0.4); border-radius: 5px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QMessageBox, QMessageBox QLabel { background: #ffffff; color: #1e293b; }
QFrame#card { background: rgba(255,255,255,0.72); border: 1px solid rgba(255,255,255,0.9); border-radius: 18px; }
QFrame#card QLabel#big { font-size: 34px; font-weight: 700; color: #7a5230; }
QFrame#card QLabel#cap { font-size: 13px; color: #475569; }
/* بطاقات إحصائية بشارة أيقونة فوق الرقم: زجاجية باهتة (شبه شفافة) تناسب الخلفية الفاتحة الجديدة بدل
   الأبيض الناصع القديم (كان مصمَّم ليبرز فوق شريط علوي داكن ما عاد موجوداً). */
QFrame#statcard { background: rgba(255,255,255,0.78); border: 1px solid rgba(255,255,255,0.9); border-radius: 20px; }
QFrame#statcard QLabel#big { font-size: 30px; font-weight: 700; color: #2a2015; }
QFrame#statcard QLabel#cap { font-size: 12px; color: #9a6a3c; }
/* نسخة مصغّرة من statcard (صف الإحصائيات بالشاشة الرئيسية بعد طلب المستخدم تصغيرها وجعلها قابلة
   للإخفاء) — شارة ورقم وتسمية أصغر بكثير وحشو أقل. */
QFrame#statcardmini { background: rgba(255,255,255,0.78); border: 1px solid rgba(255,255,255,0.9); border-radius: 14px; }
QFrame#statcardmini QLabel#big { font-size: 17px; font-weight: 700; color: #2a2015; }
QFrame#statcardmini QLabel#cap { font-size: 9.5px; color: #9a6a3c; }
/* الشريط العلوي: زجاجي فاتح شبه شفاف (Pastel Glass) بدل الخلفية الكحلية الداكنة القديمة — يبرز فوق خلفية
   اللافندر/الوردي المتحركة بدل التضارب معها. التسميات تحته صارت نصوص داكنة/بنفسجية بدل الفاتحة القديمة. */
QFrame#navheader { background: rgba(255,255,255,0.65); border: 1px solid rgba(255,255,255,0.8); border-radius: 22px; }
QFrame#navheader QLabel#title { color: #4a3220; }
QFrame#navheader QLabel#hint { color: #9a6a3c; }
QFrame#navheader QLabel#clock { color: #9a6a3c; }
QFrame#navheader QLabel#date { color: #c9a06e; }
/* شريط رفيع زخرفي بتدرّج بنفسجي-وردي-سماوي تحت الشريط العلوي مباشرة (بدل الشريط الذهبي القديم). */
QFrame#brandstrip { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #c9a06e, stop:0.5 #f472b6, stop:1 #67e8f9); border: none; border-radius: 3px; }
/* فاصل رفيع + تسمية صغيرة بين كل مجموعة أقسام وأخرى بالدرج الجانبي. */
QFrame#navdivider { background: rgba(154,106,60,0.16); border: none; }
QLabel#navgrouptag { color: rgba(74,50,32,0.55); font-size: 10px; font-weight: 700; background: transparent; }
/* تذييل بأسفل الصفحة الرئيسية بتدرّج بنفسجي-وردي (بدل الكحلي الداكن القديم) — نفس روح الفوتر بالتصميم
   المرجعي "الزجاجي الباستيل". */
QFrame#navfooter { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #9a6a3c, stop:1 #ec4899); border-radius: 16px; }
QFrame#navfooter QLabel { color: rgba(255,255,255,0.92); font-size: 12px; }
/* الدرج الجانبي (القوائم + الإحصائيات): مخفي افتراضياً، يظهر فقط بزر ☰. */
/* شريط التنقّل العلوي (navrow) — بدل الدرج الجانبي القديم، خلفية زجاجية فاتحة متناسقة مع navheader. */
QFrame#navrow { background: rgba(255,255,255,0.55); border: none; border-bottom: 1px solid rgba(201,160,110,0.28); }
QFrame#navsep { background: rgba(201,160,110,0.3); border: none; }
/* شريط القوائم الكلاسيكي الجديد (بدل شبكة الأيقونات): زر نصّي لكل مجموعة + قائمة منسدلة أيقونة/عنوان تحته —
   تصميم مستوحى من البرنامج القديم المرجعي، بألوان Pastel Glass بدل الرمادي الافتراضي لـ Qt. */
QToolButton#navmenubtn { background: transparent; border: none; border-radius: 9px; padding: 6px 12px; font-size: 13px; font-weight: 600; color: #4a3220; }
QToolButton#navmenubtn:hover { background: rgba(201,160,110,0.18); }
QToolButton#navmenubtn::menu-indicator { image: none; }
QMenu { background: rgba(255,255,255,0.98); border: 1px solid rgba(201,160,110,0.35); border-radius: 12px; padding: 6px; }
QMenu::item { padding: 7px 14px; border-radius: 8px; color: #4a3220; font-size: 13px; }
QMenu::item:selected { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #f3e7d4, stop:1 #f6e2c4); color: #4a3220; }
QMenu::separator { height: 1px; background: rgba(201,160,110,0.25); margin: 4px 8px; }
/* مربع البحث العام بالشريط العلوي. */
QLineEdit#gsearch { background: rgba(255,255,255,0.85); border: 1px solid rgba(201,160,110,0.35); border-radius: 9px; padding: 5px 10px; font-size: 12px; color: #4a3220; }
QLineEdit#gsearch:focus { border: 1px solid #c9a06e; background: #ffffff; }
QPushButton#menubtn { font-size: 18px; font-weight: 700; padding: 4px; border-radius: 10px; }
QPushButton#primary { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #c9a06e, stop:1 #9a6a3c); color: #ffffff; border: 1px solid #7a5230; padding: 9px 22px; font-size: 14px; }
QPushButton#primary:hover { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #d9b98a, stop:1 #c9a06e); }
/* بانر ترحيبي أعلى الصفحة الرئيسية: زجاجي باستيل بتدرّج بنفسجي-وردي شفاف (بدل الكحلي/الذهبي الداكن القديم)
   — التصميم المرجعي اللي اختاره المستخدم (زجاجي باستيل). */
QFrame#hero { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 rgba(201,160,110,0.4), stop:1 rgba(244,114,182,0.32)); border-radius: 16px; border: 1px solid rgba(255,255,255,0.75); }
QFrame#hero QLabel#herotitle { color: #4a3220; font-size: 16px; font-weight: 800; }
QFrame#hero QLabel#herosub { color: #9a6a3c; font-size: 11px; font-weight: 700; }
QFrame#hero QLabel#herotag { color: rgba(122,82,48,0.75); font-size: 9.5px; }
/* واجهة تسجيل الدخول: بطاقة زجاجية بتدرّج باستيل بدل نموذج رمادي بسيط. */
QWidget#loginwin { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #f3e7d4, stop:0.5 #fdf2f8, stop:1 #ecfeff); }
QFrame#logincard { background: rgba(255,255,255,0.85); border: 1px solid rgba(201,160,110,0.35); border-radius: 20px; }
QLabel#logintitle { color: #4a3220; font-size: 15px; font-weight: 800; margin-top: 2px; margin-bottom: 4px; }
QLineEdit#logininput { background: rgba(255,255,255,0.9); border: 1px solid rgba(201,160,110,0.3); border-radius: 10px; padding: 6px 10px; font-size: 13px; color: #4a3220; }
QLineEdit#logininput:focus { border: 1px solid #c9a06e; }
QLabel#title { font-size: 22px; font-weight: 700; color: #0f172a; }
QLabel#hint { color: #64748b; }
QLabel#clock { font-size: 20px; font-weight: 700; color: #9a6a3c; }
QLabel#date { font-size: 11px; color: #64748b; }
QTabWidget::pane { border: 1px solid rgba(201,160,110,0.35); border-radius: 12px; background: rgba(255,255,255,0.7); top: -1px; }
QTabBar::tab { background: rgba(255,255,255,0.8); border: 1px solid rgba(201,160,110,0.32); padding: 7px 16px; margin: 2px; border-radius: 10px; }
QTabBar::tab:selected { background: #f3e7d4; color: #7a5230; font-weight: 700; }
QScrollArea { background: transparent; border: 1px solid rgba(201,160,110,0.28); border-radius: 12px; }
QScrollArea > QWidget > QWidget { background: transparent; }
/* أيقونات الدرج الجانبي: حبّة زجاجية بنفسجية فاتحة فوق خلفية شبه شفافة (تناسب الخلفية الفاتحة الجديدة
   بدل الزجاج الأبيض على خلفية داكنة القديم). */
QPushButton#dock { padding: 0; border-radius: 14px;
  background: rgba(154,106,60,0.08); border: 1px solid rgba(154,106,60,0.18); }
QPushButton#dock:hover { background: rgba(154,106,60,0.16); border-color: rgba(154,106,60,0.35); }
QPushButton#dock:pressed { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #c9a06e, stop:1 #9a6a3c); border-color: #9a6a3c; }
QLabel#dockcap { color: #4a3220; font-size: 11px; font-weight: 700; background: transparent; }
/* زر إظهار/إخفاء صف الإحصائيات المصغّرة بالشاشة الرئيسية — حبّة صغيرة خفيفة بدل زر عادي بحجم كامل. */
QPushButton#statstoggle { background: rgba(154,106,60,0.1); border: 1px solid rgba(154,106,60,0.25); border-radius: 12px; padding: 4px 12px; font-size: 11px; font-weight: 700; color: #7a5230; }
QPushButton#statstoggle:hover { background: rgba(154,106,60,0.2); }
QPushButton#back { padding: 8px 18px; font-size: 14px; }
QPushButton#bk { padding: 6px 12px; }
QToolTip { background: #2a2015; color: #f3e7d4; border: 1px solid #9a6a3c; padding: 5px; }
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button { width: 0; border: none; }
QProgressBar { border: 1px solid rgba(201,160,110,0.45); border-radius: 8px; text-align: center; background: white; }
QProgressBar::chunk { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #c9a06e, stop:1 #9a6a3c); border-radius: 7px; }
"""

QSS_DARK = """
/* نمط "زجاجي باستيل" (Pastel Glass) — هوية اللون الأساسية تحوّلت من الذهبي القديم لبنفسجي/وردي ناعم مع
   خلفية فاتحة لافندر-وردي-نعناعي، حسب التصميم اللي اختاره المستخدم من 3 مقترحات. */
QMainWindow, QDialog { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #1b140d, stop:0.5 #2a1f14, stop:1 #17120d); }
QWidget { color: #e2e8f0; font-size: 13px; }
QStackedWidget, QStackedWidget > QWidget { background: transparent; }
QLabel { background: transparent; }
QGroupBox { background: rgba(42,31,20,0.78); border: 1px solid rgba(201,160,110,0.35); border-radius: 14px; margin-top: 16px; padding: 14px 10px 10px 10px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top right; right: 16px; padding: 0 8px; color: #d9b98a; }
QListWidget, QTableWidget, QPlainTextEdit, QTextEdit, QTextBrowser { background: rgba(42,31,20,0.88); border: 1px solid rgba(201,160,110,0.32); border-radius: 12px; gridline-color: rgba(201,160,110,0.18); selection-background-color: rgba(201,160,110,0.32); selection-color: #f3e7d4; alternate-background-color: rgba(201,160,110,0.06); }
QHeaderView::section { background: rgba(201,160,110,0.18); color: #d9b98a; border: none; padding: 6px; font-weight: 700; }
QTableCornerButton::section { background: rgba(201,160,110,0.18); border: none; }
QLineEdit, QSpinBox, QComboBox, QDateEdit, QTimeEdit, QDoubleSpinBox { background: rgba(42,31,20,0.92); border: 1px solid rgba(201,160,110,0.45); border-radius: 10px; padding: 6px 10px; selection-background-color: #9a6a3c; selection-color: white; }
QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QDateEdit:focus, QPlainTextEdit:focus, QTimeEdit:focus, QDoubleSpinBox:focus { border: 1px solid #9a6a3c; background: #332517; }
QComboBox QAbstractItemView { background: #332517; color: #e2e8f0; selection-background-color: #5c3e22; selection-color: #f3e7d4; border: 1px solid #d9b98a; border-radius: 8px; }
QPushButton { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 rgba(60,42,27,0.92), stop:1 rgba(42,31,20,0.8)); border: 1px solid rgba(201,160,110,0.5); border-radius: 11px; padding: 7px 16px; font-weight: 600; color: #f3e7d4; }
QPushButton:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #f3e7d4, stop:1 #e8d2ab); border-color: #9a6a3c; }
QPushButton:pressed { background: #c9a06e; }
QPushButton:disabled { color: rgba(30,41,59,0.38); border-color: rgba(150,125,95,0.2); background: rgba(255,255,255,0.05); }
QPushButton:default { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #c9a06e, stop:1 #9a6a3c); color: #ffffff; border: 1px solid #7a5230; }
/* أزرار أيقونة صغيرة بحجم ثابت (🔌✏️🗑 ببطاقة الجهاز، 🔄 سحب اسم الجهاز، EN/AR): padding الافتراضي أعلاه
   (7px 16px) يعني 32px حشو أفقي وحده — أكبر من عرض هذه الأزرار (30-40px) بالكامل، فما يضل أي مساحة لرسم
   الرمز/النص، ويظهر الزر فارغاً تماماً بلا أي أيقونة ظاهرة. حشو أصغر بكثير يحل المشكلة. */
QPushButton#iconbtn { padding: 2px; }
QCheckBox, QRadioButton { spacing: 8px; background: transparent; }
QListWidget#side { background: rgba(36,26,17,0.82); border: 1px solid rgba(201,160,110,0.35); border-radius: 18px; padding: 8px; outline: none; }
QListWidget#side::item { padding: 11px 10px; margin: 3px 2px; border-radius: 12px; }
QListWidget#side::item:hover { background: rgba(201,160,110,0.12); }
QListWidget#side::item:selected { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 rgba(201,160,110,0.35), stop:1 rgba(244,114,182,0.28)); border: 1px solid rgba(154,106,60,0.5); color: #f3e7d4; }
QScrollBar:vertical { background: transparent; width: 10px; } QScrollBar::handle:vertical { background: rgba(201,160,110,0.4); border-radius: 5px; min-height: 24px; }
QScrollBar:horizontal { background: transparent; height: 10px; } QScrollBar::handle:horizontal { background: rgba(201,160,110,0.4); border-radius: 5px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QMessageBox, QMessageBox QLabel { background: #332517; color: #e2e8f0; }
QFrame#card { background: rgba(36,26,17,0.72); border: 1px solid rgba(42,31,20,0.9); border-radius: 18px; }
QFrame#card QLabel#big { font-size: 34px; font-weight: 700; color: #d9b98a; }
QFrame#card QLabel#cap { font-size: 13px; color: #94a3b8; }
/* بطاقات إحصائية بشارة أيقونة فوق الرقم: زجاجية باهتة (شبه شفافة) تناسب الخلفية الفاتحة الجديدة بدل
   الأبيض الناصع القديم (كان مصمَّم ليبرز فوق شريط علوي داكن ما عاد موجوداً). */
QFrame#statcard { background: rgba(36,26,17,0.78); border: 1px solid rgba(42,31,20,0.9); border-radius: 20px; }
QFrame#statcard QLabel#big { font-size: 30px; font-weight: 700; color: #f3e7d4; }
QFrame#statcard QLabel#cap { font-size: 12px; color: #9a6a3c; }
/* نسخة مصغّرة من statcard (صف الإحصائيات بالشاشة الرئيسية بعد طلب المستخدم تصغيرها وجعلها قابلة
   للإخفاء) — شارة ورقم وتسمية أصغر بكثير وحشو أقل. */
QFrame#statcardmini { background: rgba(36,26,17,0.78); border: 1px solid rgba(42,31,20,0.9); border-radius: 14px; }
QFrame#statcardmini QLabel#big { font-size: 17px; font-weight: 700; color: #f3e7d4; }
QFrame#statcardmini QLabel#cap { font-size: 9.5px; color: #9a6a3c; }
/* الشريط العلوي: زجاجي فاتح شبه شفاف (Pastel Glass) بدل الخلفية الكحلية الداكنة القديمة — يبرز فوق خلفية
   اللافندر/الوردي المتحركة بدل التضارب معها. التسميات تحته صارت نصوص داكنة/بنفسجية بدل الفاتحة القديمة. */
QFrame#navheader { background: rgba(23,18,13,0.72); border: 1px solid rgba(36,26,17,0.82); border-radius: 22px; }
QFrame#navheader QLabel#title { color: #f3e7d4; }
QFrame#navheader QLabel#hint { color: #9a6a3c; }
QFrame#navheader QLabel#clock { color: #9a6a3c; }
QFrame#navheader QLabel#date { color: #c9a06e; }
/* شريط رفيع زخرفي بتدرّج بنفسجي-وردي-سماوي تحت الشريط العلوي مباشرة (بدل الشريط الذهبي القديم). */
QFrame#brandstrip { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #c9a06e, stop:0.5 #f472b6, stop:1 #67e8f9); border: none; border-radius: 3px; }
/* فاصل رفيع + تسمية صغيرة بين كل مجموعة أقسام وأخرى بالدرج الجانبي. */
QFrame#navdivider { background: rgba(154,106,60,0.16); border: none; }
QLabel#navgrouptag { color: rgba(217,185,138,0.6); font-size: 10px; font-weight: 700; background: transparent; }
/* تذييل بأسفل الصفحة الرئيسية بتدرّج بنفسجي-وردي (بدل الكحلي الداكن القديم) — نفس روح الفوتر بالتصميم
   المرجعي "الزجاجي الباستيل". */
QFrame#navfooter { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #9a6a3c, stop:1 #ec4899); border-radius: 16px; }
QFrame#navfooter QLabel { color: rgba(255,255,255,0.92); font-size: 12px; }
/* الدرج الجانبي (القوائم + الإحصائيات): مخفي افتراضياً، يظهر فقط بزر ☰. */
/* شريط التنقّل العلوي (navrow) — بدل الدرج الجانبي القديم، خلفية زجاجية فاتحة متناسقة مع navheader. */
QFrame#navrow { background: rgba(23,18,13,0.6); border: none; border-bottom: 1px solid rgba(201,160,110,0.28); }
QFrame#navsep { background: rgba(201,160,110,0.3); border: none; }
/* شريط القوائم الكلاسيكي الجديد (بدل شبكة الأيقونات): زر نصّي لكل مجموعة + قائمة منسدلة أيقونة/عنوان تحته —
   تصميم مستوحى من البرنامج القديم المرجعي، بألوان Pastel Glass بدل الرمادي الافتراضي لـ Qt. */
QToolButton#navmenubtn { background: transparent; border: none; border-radius: 9px; padding: 6px 12px; font-size: 13px; font-weight: 600; color: #f3e7d4; }
QToolButton#navmenubtn:hover { background: rgba(201,160,110,0.18); }
QToolButton#navmenubtn::menu-indicator { image: none; }
QMenu { background: rgba(27,20,14,0.98); border: 1px solid rgba(201,160,110,0.35); border-radius: 12px; padding: 6px; }
QMenu::item { padding: 7px 14px; border-radius: 8px; color: #f3e7d4; font-size: 13px; }
QMenu::item:selected { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #7a5230, stop:1 #5c3e22); color: #f6eee0; }
QMenu::separator { height: 1px; background: rgba(201,160,110,0.25); margin: 4px 8px; }
/* مربع البحث العام بالشريط العلوي. */
QLineEdit#gsearch { background: rgba(36,26,17,0.85); border: 1px solid rgba(201,160,110,0.35); border-radius: 9px; padding: 5px 10px; font-size: 12px; color: #f3e7d4; }
QLineEdit#gsearch:focus { border: 1px solid #c9a06e; background: #332517; }
QPushButton#menubtn { font-size: 18px; font-weight: 700; padding: 4px; border-radius: 10px; }
QPushButton#primary { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #c9a06e, stop:1 #9a6a3c); color: #ffffff; border: 1px solid #7a5230; padding: 9px 22px; font-size: 14px; }
QPushButton#primary:hover { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #d9b98a, stop:1 #c9a06e); }
/* بانر ترحيبي أعلى الصفحة الرئيسية: زجاجي باستيل بتدرّج بنفسجي-وردي شفاف (بدل الكحلي/الذهبي الداكن القديم)
   — التصميم المرجعي اللي اختاره المستخدم (زجاجي باستيل). */
QFrame#hero { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 rgba(201,160,110,0.4), stop:1 rgba(244,114,182,0.32)); border-radius: 16px; border: 1px solid rgba(42,31,20,0.78); }
QFrame#hero QLabel#herotitle { color: #f3e7d4; font-size: 16px; font-weight: 800; }
QFrame#hero QLabel#herosub { color: #9a6a3c; font-size: 11px; font-weight: 700; }
QFrame#hero QLabel#herotag { color: rgba(217,185,138,0.75); font-size: 9.5px; }
/* واجهة تسجيل الدخول: بطاقة زجاجية بتدرّج باستيل بدل نموذج رمادي بسيط. */
QWidget#loginwin { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #1b140d, stop:0.5 #2a1f14, stop:1 #17120d); }
QFrame#logincard { background: rgba(36,26,17,0.85); border: 1px solid rgba(201,160,110,0.35); border-radius: 20px; }
QLabel#logintitle { color: #f3e7d4; font-size: 15px; font-weight: 800; margin-top: 2px; margin-bottom: 4px; }
QLineEdit#logininput { background: rgba(42,31,20,0.9); border: 1px solid rgba(201,160,110,0.3); border-radius: 10px; padding: 6px 10px; font-size: 13px; color: #f3e7d4; }
QLineEdit#logininput:focus { border: 1px solid #c9a06e; }
QLabel#title { font-size: 22px; font-weight: 700; color: #f1f5f9; }
QLabel#hint { color: #94a3b8; }
QLabel#clock { font-size: 20px; font-weight: 700; color: #9a6a3c; }
QLabel#date { font-size: 11px; color: #94a3b8; }
QTabWidget::pane { border: 1px solid rgba(201,160,110,0.35); border-radius: 12px; background: rgba(36,26,17,0.7); top: -1px; }
QTabBar::tab { background: rgba(36,26,17,0.82); border: 1px solid rgba(201,160,110,0.32); padding: 7px 16px; margin: 2px; border-radius: 10px; }
QTabBar::tab:selected { background: #5c3e22; color: #f3e7d4; font-weight: 700; }
QScrollArea { background: transparent; border: 1px solid rgba(201,160,110,0.28); border-radius: 12px; }
QScrollArea > QWidget > QWidget { background: transparent; }
/* أيقونات الدرج الجانبي: حبّة زجاجية بنفسجية فاتحة فوق خلفية شبه شفافة (تناسب الخلفية الفاتحة الجديدة
   بدل الزجاج الأبيض على خلفية داكنة القديم). */
QPushButton#dock { padding: 0; border-radius: 14px;
  background: rgba(154,106,60,0.08); border: 1px solid rgba(154,106,60,0.18); }
QPushButton#dock:hover { background: rgba(154,106,60,0.16); border-color: rgba(154,106,60,0.35); }
QPushButton#dock:pressed { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #c9a06e, stop:1 #9a6a3c); border-color: #9a6a3c; }
QLabel#dockcap { color: #f3e7d4; font-size: 11px; font-weight: 700; background: transparent; }
/* زر إظهار/إخفاء صف الإحصائيات المصغّرة بالشاشة الرئيسية — حبّة صغيرة خفيفة بدل زر عادي بحجم كامل. */
QPushButton#statstoggle { background: rgba(154,106,60,0.1); border: 1px solid rgba(154,106,60,0.25); border-radius: 12px; padding: 4px 12px; font-size: 11px; font-weight: 700; color: #d9b98a; }
QPushButton#statstoggle:hover { background: rgba(154,106,60,0.2); }
QPushButton#back { padding: 8px 18px; font-size: 14px; }
QPushButton#bk { padding: 6px 12px; }
QToolTip { background: #2a2015; color: #f3e7d4; border: 1px solid #9a6a3c; padding: 5px; }
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button { width: 0; border: none; }
QProgressBar { border: 1px solid rgba(201,160,110,0.45); border-radius: 8px; text-align: center; background: #2a1f14; }
QProgressBar::chunk { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #c9a06e, stop:1 #9a6a3c); border-radius: 7px; }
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


def badge(name, c1, c2, size=44):
    """أيقونة زجاجية ملوّنة: مربع بتدرّج لوني + لمعة + رمز أبيض."""
    pm = QPixmap(size, size); pm.fill(Qt.transparent)
    p = QPainter(pm); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.SmoothPixmapTransform)
    r = QRectF(1.5, 1.5, size - 3, size - 3); path = QPainterPath(); path.addRoundedRect(r, size * .3, size * .3)
    g = QLinearGradient(r.topLeft(), r.bottomRight()); g.setColorAt(0, QColor(c1)); g.setColorAt(1, QColor(c2)); p.fillPath(path, g)
    sh = QLinearGradient(r.topLeft(), r.bottomLeft()); sh.setColorAt(0, QColor(255, 255, 255, 110)); sh.setColorAt(.55, QColor(255, 255, 255, 0)); p.fillPath(path, sh)
    p.setPen(QPen(QColor(255, 255, 255, 150), 1.2)); p.drawPath(path)
    glyph = _pix(ICONS[name], 64, "#ffffff").scaled(int(size * .56), int(size * .56), Qt.KeepAspectRatio, Qt.SmoothTransformation)
    p.drawPixmap(int((size - glyph.width()) / 2), int((size - glyph.height()) / 2), glyph); p.end()
    return QIcon(pm)


def apply(app, dark=False):
    app.setStyleSheet(QSS_DARK if dark else QSS)
