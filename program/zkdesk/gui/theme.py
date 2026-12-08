"""مظهر زجاجي (Glassmorphism) + أيقونات مرسومة بالكود (بلا ملفات خارجية)."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap, QRadialGradient

QSS = """
/* ===== هوية AUREX HR الصحيحة — "Aurora" (بنفسجي-كهربائي ← مرجاني) =====
   هاد النسخة بتلغي كل تجربة سابقة (الباستيل القديم، وتجربة "الفينيق البرونزي" اللي بُنيت بالغلط على
   شعار قديم باقي بالكود). الألوان هون مُستخرجة حرفياً (بمعالجة صور) من الشعار الحقيقي اللي بعته
   المستخدم نفسه: حرف A بتدرّج من بنفسجي كهربائي (#6133E7) عالطرف الأول لمرجاني-وردي (#FF5D8A) عالطرف
   التاني، ودائرة "HR" فوشيا-بنفسجية (#8C36BD)، فوق خلفية سوداء-كحلية داكنة جداً (#17141F) أو نسخة
   بخلفية بيضاء-لافندر فاتحة جداً (#F6F1FF). هاي عيّنة مطبّقة الآن على كل شاشات البرنامج، مش الرئيسية
   بس، حسب طلب المستخدم "نبني البرنامج 100% على هاي الهوية". */
QMainWindow, QDialog { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #f9f6ff, stop:0.55 #f3eeff, stop:1 #efe8fb); }
QWidget { color: #17141f; font-size: 13px; }
QStackedWidget, QStackedWidget > QWidget { background: transparent; }
QLabel { background: transparent; }
QGroupBox { background: rgba(255,255,255,0.80); border: 1px solid rgba(91,46,229,0.25); border-radius: 14px; margin-top: 16px; padding: 14px 10px 10px 10px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top right; right: 16px; padding: 0 8px; color: #6133E7; }
QListWidget, QTableWidget, QPlainTextEdit, QTextEdit, QTextBrowser { background: rgba(255,255,255,0.92); border: 1px solid rgba(91,46,229,0.22); border-radius: 12px; gridline-color: rgba(91,46,229,0.13); selection-background-color: rgba(91,46,229,0.22); selection-color: #17141f; alternate-background-color: rgba(91,46,229,0.05); }
QHeaderView::section { background: rgba(91,46,229,0.14); color: #6133E7; border: none; padding: 6px; font-weight: 700; }
QTableCornerButton::section { background: rgba(91,46,229,0.14); border: none; }
QLineEdit, QSpinBox, QComboBox, QDateEdit, QTimeEdit, QDoubleSpinBox { background: rgba(255,255,255,0.97); border: 1px solid rgba(91,46,229,0.35); border-radius: 10px; padding: 6px 10px; selection-background-color: #6133E7; selection-color: white; }
QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QDateEdit:focus, QPlainTextEdit:focus, QTimeEdit:focus, QDoubleSpinBox:focus { border: 1px solid #6133E7; background: #ffffff; }
QComboBox QAbstractItemView { background: #ffffff; color: #17141f; selection-background-color: #efe8fb; selection-color: #6133E7; border: 1px solid #c9b6ff; border-radius: 8px; }
QPushButton { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 rgba(255,255,255,0.98), stop:1 rgba(239,232,251,0.9)); border: 1px solid rgba(91,46,229,0.38); border-radius: 11px; padding: 7px 16px; font-weight: 600; color: #17141f; }
QPushButton:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #efe8fb, stop:1 #ded0ff); border-color: #6133E7; }
QPushButton:pressed { background: #c9b6ff; }
QPushButton:disabled { color: rgba(23,20,31,0.35); border-color: rgba(91,46,229,0.18); background: rgba(243,238,255,0.8); }
QPushButton:default { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #6133E7, stop:1 #FF5D8A); color: #ffffff; border: 1px solid #4a22c2; }
/* أزرار أيقونة صغيرة بحجم ثابت (🔌✏️🗑 ببطاقة الجهاز، 🔄 سحب اسم الجهاز، EN/AR): padding الافتراضي أعلاه
   (7px 16px) يعني 32px حشو أفقي وحده — أكبر من عرض هذه الأزرار (30-40px) بالكامل، فما يضل أي مساحة لرسم
   الرمز/النص، ويظهر الزر فارغاً تماماً بلا أي أيقونة ظاهرة. حشو أصغر بكثير يحل المشكلة. */
QPushButton#iconbtn { padding: 2px; }
QCheckBox, QRadioButton { spacing: 8px; background: transparent; }
QListWidget#side { background: rgba(255,255,255,0.85); border: 1px solid rgba(91,46,229,0.25); border-radius: 18px; padding: 8px; outline: none; }
QListWidget#side::item { padding: 11px 10px; margin: 3px 2px; border-radius: 12px; }
QListWidget#side::item:hover { background: rgba(91,46,229,0.1); }
QListWidget#side::item:selected { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6133E7, stop:1 #FF5D8A); border: 1px solid #4a22c2; color: #ffffff; }
QScrollBar:vertical { background: transparent; width: 10px; } QScrollBar::handle:vertical { background: rgba(91,46,229,0.32); border-radius: 5px; min-height: 24px; }
QScrollBar:horizontal { background: transparent; height: 10px; } QScrollBar::handle:horizontal { background: rgba(91,46,229,0.32); border-radius: 5px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QMessageBox, QMessageBox QLabel { background: #ffffff; color: #17141f; }
QFrame#card { background: rgba(255,255,255,0.82); border: 1px solid rgba(91,46,229,0.16); border-radius: 18px; }
QFrame#card QLabel#big { font-size: 34px; font-weight: 700; color: #6133E7; }
QFrame#card QLabel#cap { font-size: 13px; color: #6b6478; }
/* بطاقات إحصائية بشارة أيقونة فوق الرقم: سطح أبيض نظيف بحدّ بنفسجي رفيع مأخوذ من ألوان الشعار. */
QFrame#statcard { background: rgba(255,255,255,0.9); border: 1px solid rgba(91,46,229,0.18); border-radius: 20px; }
QFrame#statcard QLabel#big { font-size: 30px; font-weight: 700; color: #17141f; }
QFrame#statcard QLabel#cap { font-size: 12px; color: #8a3fd1; }
/* نسخة مصغّرة من statcard (صف الإحصائيات بالشاشة الرئيسية بعد طلب المستخدم تصغيرها وجعلها قابلة
   للإخفاء) — شارة ورقم وتسمية أصغر بكثير وحشو أقل. */
QFrame#statcardmini { background: rgba(255,255,255,0.9); border: 1px solid rgba(91,46,229,0.18); border-radius: 14px; }
QFrame#statcardmini QLabel#big { font-size: 17px; font-weight: 700; color: #17141f; }
QFrame#statcardmini QLabel#cap { font-size: 9.5px; color: #8a3fd1; }
/* الشريط العلوي: أسود-كحلي داكن جداً ثابت دائماً (نفس خلفية الشعار الرسمية بالضبط #17141F) — هوية بصرية
   واحدة "رأس داكن + محتوى فاتح" بدل التصاميم السابقة اللي ما كانت تعكس خلفية الشعار الحقيقية إطلاقاً. */
QFrame#navheader { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #1b1726, stop:1 #110f19); border: 1px solid rgba(0,0,0,0.4); border-radius: 22px; }
QFrame#navheader QLabel#title { color: #f6f1ff; }
QFrame#navheader QLabel#hint { color: #c9b6ff; }
QFrame#navheader QLabel#clock { color: #ffb199; }
QFrame#navheader QLabel#date { color: #c9b6ff; }
/* شريط رفيع زخرفي بتدرّج الشعار بالضبط: بنفسجي كهربائي ← مرجاني ← وردي. */
QFrame#brandstrip { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6133E7, stop:0.5 #FF8F7E, stop:1 #FF5D8A); border: none; border-radius: 3px; }
/* فاصل رفيع + تسمية صغيرة بين كل مجموعة أقسام وأخرى. */
QFrame#navdivider { background: rgba(91,46,229,0.18); border: none; }
QLabel#navgrouptag { color: rgba(91,46,229,0.65); font-size: 10px; font-weight: 700; background: transparent; }
/* تذييل بأسفل الصفحة الرئيسية — بنفسجي كهربائي يتلاشى للأسود-الكحلي ليغلق "إطار" الهوية حول الصفحة. */
QFrame#navfooter { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #4a22c2, stop:1 #17141f); border-radius: 16px; }
QFrame#navfooter QLabel { color: rgba(255,255,255,0.92); font-size: 12px; }
/* شريط التنقّل العلوي (navrow): خلفية بيضاء-لافندر فاتحة شبه شفافة، متناسقة مع خلفية الصفحة. */
QFrame#navrow { background: rgba(255,255,255,0.6); border: none; border-bottom: 1px solid rgba(91,46,229,0.2); }
QFrame#navsep { background: rgba(91,46,229,0.25); border: none; }
/* شريط القوائم الكلاسيكي: زر نصّي لكل مجموعة + قائمة منسدلة أيقونة/عنوان تحته — بألوان هوية Aurora
   الصحيحة بدل الرمادي الافتراضي لـ Qt أو أي تجربة سابقة. */
QToolButton#navmenubtn { background: transparent; border: none; border-radius: 9px; padding: 6px 12px; font-size: 13px; font-weight: 600; color: #2d2340; }
QToolButton#navmenubtn:hover { background: rgba(91,46,229,0.12); }
QToolButton#navmenubtn::menu-indicator { image: none; }
QMenu { background: rgba(255,255,255,0.98); border: 1px solid rgba(91,46,229,0.25); border-radius: 12px; padding: 6px; }
QMenu::item { padding: 7px 14px; border-radius: 8px; color: #2d2340; font-size: 13px; }
QMenu::item:selected { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #efe8fb, stop:1 #ded0ff); color: #6133E7; }
QMenu::separator { height: 1px; background: rgba(91,46,229,0.2); margin: 4px 8px; }
/* مربع البحث العام بالشريط العلوي. */
QLineEdit#gsearch { background: rgba(255,255,255,0.9); border: 1px solid rgba(91,46,229,0.28); border-radius: 9px; padding: 5px 10px; font-size: 12px; color: #2d2340; }
QLineEdit#gsearch:focus { border: 1px solid #6133E7; background: #ffffff; }
QPushButton#menubtn { font-size: 18px; font-weight: 700; padding: 4px; border-radius: 10px; }
QPushButton#primary { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #6133E7, stop:1 #FF5D8A); color: #ffffff; border: 1px solid #4a22c2; padding: 9px 22px; font-size: 14px; }
QPushButton#primary:hover { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #713bfa, stop:1 #ff7fa0); }
/* بانر ترحيبي أعلى الصفحة الرئيسية: زجاجي شفاف بتدرّج الشعار بالضبط فوق الخلفية الفاتحة. */
QFrame#hero { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 rgba(91,46,229,0.16), stop:1 rgba(255,92,138,0.12)); border-radius: 16px; border: 1px solid rgba(255,255,255,0.75); }
QFrame#hero QLabel#herotitle { color: #2d2340; font-size: 16px; font-weight: 800; }
QFrame#hero QLabel#herosub { color: #8a3fd1; font-size: 11px; font-weight: 700; }
QFrame#hero QLabel#herotag { color: rgba(91,46,229,0.75); font-size: 9.5px; }
/* رأس نوافذ الإضافة/التعديل: داكن ثابت دائماً (مطابق لمخطط Dialog.dc.html المعتمد)، بنفس منطق شاشة
   الدخول — لا يتبع وضع البرنامج الليلي/النهاري. */
QFrame#dialoghead { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #1b1726, stop:1 #110f19); border-top-left-radius: 14px; border-top-right-radius: 14px; }
QFrame#dialoghead QLabel#dialogheadtitle { color: #f6f1ff; font-size: 14px; font-weight: 800; }
QFrame#dialoghead QLabel#dialogheadsub { color: #c9b6ff; font-size: 10.5px; }
/* واجهة تسجيل الدخول: دائماً داكنة (مطابقة لمخطط التصميم المعتمد Login.dc.html) بغض النظر عن وضع
   البرنامج العام ليلي/نهاري — شاشة الدخول هوية ثابتة لا تتبع تبديل الوضع. */
QWidget#loginwin { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #1b1726, stop:0.5 #161320, stop:1 #110f19); }
QFrame#logincard { background: rgba(31,27,46,0.88); border: 1px solid rgba(255,255,255,0.12); border-radius: 20px; }
QLabel#logintitle { color: #f6f1ff; font-size: 15px; font-weight: 800; margin-top: 2px; margin-bottom: 4px; }
QLineEdit#logininput { background: rgba(45,39,64,0.92); border: 1px solid rgba(255,255,255,0.14); border-radius: 10px; padding: 6px 10px; font-size: 13px; color: #f6f1ff; }
QLineEdit#logininput:focus { border: 1px solid #8a5cff; }
QLabel#title { font-size: 22px; font-weight: 700; color: #17141f; }
QLabel#hint { color: #6b6478; }
QLabel#clock { font-size: 20px; font-weight: 700; color: #8a3fd1; }
QLabel#date { font-size: 11px; color: #6b6478; }
QTabWidget::pane { border: 1px solid rgba(91,46,229,0.25); border-radius: 12px; background: rgba(255,255,255,0.78); top: -1px; }
QTabBar::tab { background: rgba(255,255,255,0.85); border: 1px solid rgba(91,46,229,0.22); padding: 7px 16px; margin: 2px; border-radius: 10px; }
QTabBar::tab:selected { background: #efe8fb; color: #6133E7; font-weight: 700; }
QScrollArea { background: transparent; border: 1px solid rgba(91,46,229,0.2); border-radius: 12px; }
QScrollArea > QWidget > QWidget { background: transparent; }
/* حبّة زجاجية بنفسجية بدل أي لون سابق. */
QPushButton#dock { padding: 0; border-radius: 14px;
  background: rgba(91,46,229,0.07); border: 1px solid rgba(91,46,229,0.18); }
QPushButton#dock:hover { background: rgba(91,46,229,0.14); border-color: rgba(91,46,229,0.32); }
QPushButton#dock:pressed { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #6133E7, stop:1 #FF5D8A); border-color: #4a22c2; }
QLabel#dockcap { color: #2d2340; font-size: 11px; font-weight: 700; background: transparent; }
/* زر إظهار/إخفاء صف الإحصائيات المصغّرة بالشاشة الرئيسية — حبّة صغيرة خفيفة بدل زر عادي بحجم كامل. */
QPushButton#statstoggle { background: rgba(91,46,229,0.09); border: 1px solid rgba(91,46,229,0.22); border-radius: 12px; padding: 4px 12px; font-size: 11px; font-weight: 700; color: #6133E7; }
QPushButton#statstoggle:hover { background: rgba(91,46,229,0.18); }
QPushButton#back { padding: 8px 18px; font-size: 14px; }
QPushButton#bk { padding: 6px 12px; }
QToolTip { background: #1b1726; color: #f6f1ff; border: 1px solid #6133E7; padding: 5px; }
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button { width: 0; border: none; }
QProgressBar { border: 1px solid rgba(91,46,229,0.35); border-radius: 8px; text-align: center; background: white; }
QProgressBar::chunk { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6133E7, stop:1 #FF5D8A); border-radius: 7px; }
"""

QSS_DARK = """
/* هوية AUREX HR الجديدة — "الفينيق البرونزي" (نسخة الوضع الداكن): نفس الشريط العلوي البنّي الغامق
   بالضبط (ليضل عنصر التعرّف على الهوية ثابت بكل الحالات)، وخلفية/أسطح اسبريسو داكنة دافئة بدل الأسود/
   البنّي الباهت القديم، مع نفس اللمسة الذهبية-البرونزية لكل عنصر نشط. */
QMainWindow, QDialog { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #17110c, stop:0.5 #120d09, stop:1 #0d0a07); }
QWidget { color: #f6f1ff; font-size: 13px; }
QStackedWidget, QStackedWidget > QWidget { background: transparent; }
QLabel { background: transparent; }
QGroupBox { background: rgba(37,32,54,0.80); border: 1px solid rgba(255,255,255,0.12); border-radius: 14px; margin-top: 16px; padding: 14px 10px 10px 10px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top right; right: 16px; padding: 0 8px; color: #c9b6ff; }
QListWidget, QTableWidget, QPlainTextEdit, QTextEdit, QTextBrowser { background: rgba(37,32,54,0.9); border: 1px solid rgba(255,255,255,0.1); border-radius: 12px; gridline-color: rgba(255,255,255,0.08); selection-background-color: rgba(91,46,229,0.45); selection-color: #f6f1ff; alternate-background-color: rgba(255,255,255,0.03); }
QHeaderView::section { background: rgba(91,46,229,0.28); color: #e4d9ff; border: none; padding: 6px; font-weight: 700; }
QTableCornerButton::section { background: rgba(91,46,229,0.28); border: none; }
QLineEdit, QSpinBox, QComboBox, QDateEdit, QTimeEdit, QDoubleSpinBox { background: rgba(37,32,54,0.94); border: 1px solid rgba(255,255,255,0.14); border-radius: 10px; padding: 6px 10px; selection-background-color: #6133E7; selection-color: white; }
QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QDateEdit:focus, QPlainTextEdit:focus, QTimeEdit:focus, QDoubleSpinBox:focus { border: 1px solid #8a5cff; background: #2d2740; }
QComboBox QAbstractItemView { background: #2d2740; color: #f6f1ff; selection-background-color: #4a22c2; selection-color: #f6f1ff; border: 1px solid #6133E7; border-radius: 8px; }
QPushButton { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 rgba(55,48,74,0.92), stop:1 rgba(37,32,54,0.82)); border: 1px solid rgba(255,255,255,0.14); border-radius: 11px; padding: 7px 16px; font-weight: 600; color: #f6f1ff; }
QPushButton:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #4a22c2, stop:1 #3a1b96); border-color: #8a5cff; color: #ffffff; }
QPushButton:pressed { background: #6133E7; }
QPushButton:disabled { color: rgba(246,241,255,0.32); border-color: rgba(255,255,255,0.08); background: rgba(255,255,255,0.03); }
QPushButton:default { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #6133E7, stop:1 #FF5D8A); color: #ffffff; border: 1px solid #8a5cff; }
/* أزرار أيقونة صغيرة بحجم ثابت (🔌✏️🗑 ببطاقة الجهاز، 🔄 سحب اسم الجهاز، EN/AR): padding الافتراضي أعلاه
   (7px 16px) يعني 32px حشو أفقي وحده — أكبر من عرض هذه الأزرار (30-40px) بالكامل، فما يضل أي مساحة لرسم
   الرمز/النص، ويظهر الزر فارغاً تماماً بلا أي أيقونة ظاهرة. حشو أصغر بكثير يحل المشكلة. */
QPushButton#iconbtn { padding: 2px; }
QCheckBox, QRadioButton { spacing: 8px; background: transparent; }
QListWidget#side { background: rgba(31,27,46,0.85); border: 1px solid rgba(255,255,255,0.12); border-radius: 18px; padding: 8px; outline: none; }
QListWidget#side::item { padding: 11px 10px; margin: 3px 2px; border-radius: 12px; }
QListWidget#side::item:hover { background: rgba(255,255,255,0.07); }
QListWidget#side::item:selected { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6133E7, stop:1 #FF5D8A); border: 1px solid #8a5cff; color: #ffffff; }
QScrollBar:vertical { background: transparent; width: 10px; } QScrollBar::handle:vertical { background: rgba(255,255,255,0.18); border-radius: 5px; min-height: 24px; }
QScrollBar:horizontal { background: transparent; height: 10px; } QScrollBar::handle:horizontal { background: rgba(255,255,255,0.18); border-radius: 5px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QMessageBox, QMessageBox QLabel { background: #2d2740; color: #f6f1ff; }
QFrame#card { background: rgba(31,27,46,0.78); border: 1px solid rgba(255,255,255,0.1); border-radius: 18px; }
QFrame#card QLabel#big { font-size: 34px; font-weight: 700; color: #c9b6ff; }
QFrame#card QLabel#cap { font-size: 13px; color: #a79cc2; }
QFrame#statcard { background: rgba(31,27,46,0.84); border: 1px solid rgba(255,255,255,0.1); border-radius: 20px; }
QFrame#statcard QLabel#big { font-size: 30px; font-weight: 700; color: #f6f1ff; }
QFrame#statcard QLabel#cap { font-size: 12px; color: #c9b6ff; }
QFrame#statcardmini { background: rgba(31,27,46,0.84); border: 1px solid rgba(255,255,255,0.1); border-radius: 14px; }
QFrame#statcardmini QLabel#big { font-size: 17px; font-weight: 700; color: #f6f1ff; }
QFrame#statcardmini QLabel#cap { font-size: 9.5px; color: #c9b6ff; }
/* نفس الشريط العلوي (نفس خلفية الشعار الرسمية #17141F بالضبط) — هوية ثابتة بكل الحالات، فاتح أو داكن. */
QFrame#navheader { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #17141f, stop:1 #0e0c14); border: 1px solid rgba(255,255,255,0.08); border-radius: 22px; }
QFrame#navheader QLabel#title { color: #f6f1ff; }
QFrame#navheader QLabel#hint { color: #c9b6ff; }
QFrame#navheader QLabel#clock { color: #ffb199; }
QFrame#navheader QLabel#date { color: #c9b6ff; }
QFrame#brandstrip { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6133E7, stop:0.5 #FF8F7E, stop:1 #FF5D8A); border: none; border-radius: 3px; }
QFrame#navdivider { background: rgba(255,255,255,0.12); border: none; }
QLabel#navgrouptag { color: rgba(201,182,255,0.6); font-size: 10px; font-weight: 700; background: transparent; }
QFrame#navfooter { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #4a22c2, stop:1 #17141f); border-radius: 16px; }
QFrame#navfooter QLabel { color: rgba(255,255,255,0.92); font-size: 12px; }
QFrame#navrow { background: rgba(23,20,31,0.6); border: none; border-bottom: 1px solid rgba(255,255,255,0.1); }
QFrame#navsep { background: rgba(255,255,255,0.14); border: none; }
QToolButton#navmenubtn { background: transparent; border: none; border-radius: 9px; padding: 6px 12px; font-size: 13px; font-weight: 600; color: #f6f1ff; }
QToolButton#navmenubtn:hover { background: rgba(255,255,255,0.1); }
QToolButton#navmenubtn::menu-indicator { image: none; }
QMenu { background: rgba(26,22,38,0.98); border: 1px solid rgba(255,255,255,0.12); border-radius: 12px; padding: 6px; }
QMenu::item { padding: 7px 14px; border-radius: 8px; color: #f6f1ff; font-size: 13px; }
QMenu::item:selected { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #4a22c2, stop:1 #3a1b96); color: #ffffff; }
QMenu::separator { height: 1px; background: rgba(255,255,255,0.12); margin: 4px 8px; }
/* مربع البحث العام بالشريط العلوي. */
QLineEdit#gsearch { background: rgba(31,27,46,0.88); border: 1px solid rgba(255,255,255,0.14); border-radius: 9px; padding: 5px 10px; font-size: 12px; color: #f6f1ff; }
QLineEdit#gsearch:focus { border: 1px solid #8a5cff; background: #2d2740; }
QPushButton#menubtn { font-size: 18px; font-weight: 700; padding: 4px; border-radius: 10px; }
QPushButton#primary { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #6133E7, stop:1 #FF5D8A); color: #ffffff; border: 1px solid #8a5cff; padding: 9px 22px; font-size: 14px; }
QPushButton#primary:hover { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #713bfa, stop:1 #ff7fa0); }
/* بانر ترحيبي أعلى الصفحة الرئيسية — بتدرّج الشعار فوق خلفية الوضع الداكن. */
QFrame#hero { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 rgba(91,46,229,0.35), stop:1 rgba(255,92,138,0.2)); border-radius: 16px; border: 1px solid rgba(255,255,255,0.12); }
QFrame#hero QLabel#herotitle { color: #f6f1ff; font-size: 16px; font-weight: 800; }
QFrame#hero QLabel#herosub { color: #c9b6ff; font-size: 11px; font-weight: 700; }
QFrame#hero QLabel#herotag { color: rgba(201,182,255,0.8); font-size: 9.5px; }
QFrame#dialoghead { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #1b1726, stop:1 #110f19); border-top-left-radius: 14px; border-top-right-radius: 14px; }
QFrame#dialoghead QLabel#dialogheadtitle { color: #f6f1ff; font-size: 14px; font-weight: 800; }
QFrame#dialoghead QLabel#dialogheadsub { color: #c9b6ff; font-size: 10.5px; }
QWidget#loginwin { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #1b1726, stop:0.5 #161320, stop:1 #110f19); }
QFrame#logincard { background: rgba(31,27,46,0.88); border: 1px solid rgba(255,255,255,0.12); border-radius: 20px; }
QLabel#logintitle { color: #f6f1ff; font-size: 15px; font-weight: 800; margin-top: 2px; margin-bottom: 4px; }
QLineEdit#logininput { background: rgba(45,39,64,0.92); border: 1px solid rgba(255,255,255,0.14); border-radius: 10px; padding: 6px 10px; font-size: 13px; color: #f6f1ff; }
QLineEdit#logininput:focus { border: 1px solid #8a5cff; }
QLabel#title { font-size: 22px; font-weight: 700; color: #f6f1ff; }
QLabel#hint { color: #a79cc2; }
QLabel#clock { font-size: 20px; font-weight: 700; color: #c9b6ff; }
QLabel#date { font-size: 11px; color: #a79cc2; }
QTabWidget::pane { border: 1px solid rgba(255,255,255,0.12); border-radius: 12px; background: rgba(31,27,46,0.75); top: -1px; }
QTabBar::tab { background: rgba(31,27,46,0.85); border: 1px solid rgba(255,255,255,0.1); padding: 7px 16px; margin: 2px; border-radius: 10px; }
QTabBar::tab:selected { background: #4a22c2; color: #ffffff; font-weight: 700; }
QScrollArea { background: transparent; border: 1px solid rgba(255,255,255,0.1); border-radius: 12px; }
QScrollArea > QWidget > QWidget { background: transparent; }
QPushButton#dock { padding: 0; border-radius: 14px;
  background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.12); }
QPushButton#dock:hover { background: rgba(255,255,255,0.12); border-color: rgba(255,255,255,0.22); }
QPushButton#dock:pressed { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #6133E7, stop:1 #FF5D8A); border-color: #8a5cff; }
QLabel#dockcap { color: #f6f1ff; font-size: 11px; font-weight: 700; background: transparent; }
QPushButton#statstoggle { background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.16); border-radius: 12px; padding: 4px 12px; font-size: 11px; font-weight: 700; color: #c9b6ff; }
QPushButton#statstoggle:hover { background: rgba(255,255,255,0.14); }
QPushButton#back { padding: 8px 18px; font-size: 14px; }
QPushButton#bk { padding: 6px 12px; }
QToolTip { background: #17141f; color: #f6f1ff; border: 1px solid #8a5cff; padding: 5px; }
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button { width: 0; border: none; }
QProgressBar { border: 1px solid rgba(255,255,255,0.14); border-radius: 8px; text-align: center; background: #17141f; }
QProgressBar::chunk { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6133E7, stop:1 #FF5D8A); border-radius: 7px; }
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


# ===== أيقونات حالة الحضور اليومي (مطابقة لمخطط التصميم المعتمد: ست حالات مميّزة شكلاً ولوناً) =====
def _active(p, s):
    p.drawEllipse(QRectF(.1 * s, .1 * s, .8 * s, .8 * s))
    path = QPainterPath(); path.moveTo(.3 * s, .51 * s); path.lineTo(.44 * s, .65 * s); path.lineTo(.72 * s, .35 * s); p.drawPath(path)


def _present(p, s):
    p.drawEllipse(QRectF(.3 * s, .08 * s, .3 * s, .3 * s))
    path = QPainterPath(); path.moveTo(.1 * s, .9 * s); path.cubicTo(.1 * s, .64 * s, .34 * s, .54 * s, .5 * s, .58 * s); p.drawPath(path)
    p.drawEllipse(QRectF(.54 * s, .54 * s, .38 * s, .38 * s))
    path2 = QPainterPath(); path2.moveTo(.62 * s, .73 * s); path2.lineTo(.7 * s, .81 * s); path2.lineTo(.85 * s, .64 * s); p.drawPath(path2)


def _late(p, s):
    p.drawEllipse(QRectF(.06 * s, .22 * s, .68 * s, .68 * s))
    p.drawLine(QPointF(.4 * s, .56 * s), QPointF(.4 * s, .38 * s)); p.drawLine(QPointF(.4 * s, .56 * s), QPointF(.56 * s, .66 * s))
    p.drawLine(QPointF(.82 * s, .06 * s), QPointF(.76 * s, .28 * s))
    dot = QPainterPath(); dot.addEllipse(QRectF(.74 * s, .32 * s, .09 * s, .09 * s)); p.fillPath(dot, QBrush(p.pen().color()))


def _pending(p, s):
    p.drawLine(QPointF(.26 * s, .1 * s), QPointF(.74 * s, .1 * s)); p.drawLine(QPointF(.26 * s, .9 * s), QPointF(.74 * s, .9 * s))
    path = QPainterPath(); path.moveTo(.28 * s, .1 * s); path.cubicTo(.28 * s, .35 * s, .48 * s, .42 * s, .52 * s, .5 * s); path.cubicTo(.48 * s, .58 * s, .28 * s, .65 * s, .28 * s, .9 * s); p.drawPath(path)
    path2 = QPainterPath(); path2.moveTo(.72 * s, .1 * s); path2.cubicTo(.72 * s, .35 * s, .52 * s, .42 * s, .48 * s, .5 * s); path2.cubicTo(.52 * s, .58 * s, .72 * s, .65 * s, .72 * s, .9 * s); p.drawPath(path2)


def _leaveday(p, s):
    p.drawLine(QPointF(.5 * s, .92 * s), QPointF(.5 * s, .46 * s))
    path = QPainterPath(); path.moveTo(.5 * s, .48 * s); path.cubicTo(.22 * s, .42 * s, .1 * s, .14 * s, .1 * s, .06 * s); path.cubicTo(.4 * s, .1 * s, .48 * s, .3 * s, .5 * s, .48 * s); p.drawPath(path)
    path2 = QPainterPath(); path2.moveTo(.5 * s, .48 * s); path2.cubicTo(.78 * s, .42 * s, .9 * s, .14 * s, .9 * s, .06 * s); path2.cubicTo(.6 * s, .1 * s, .52 * s, .3 * s, .5 * s, .48 * s); p.drawPath(path2)
    p.drawLine(QPointF(.5 * s, .58 * s), QPointF(.26 * s, .74 * s)); p.drawLine(QPointF(.5 * s, .58 * s), QPointF(.74 * s, .74 * s))


def _checkout(p, s):
    p.drawRoundedRect(QRectF(.18 * s, .1 * s, .42 * s, .8 * s), s * .07, s * .07)
    dot = QPainterPath(); dot.addEllipse(QRectF(.33 * s, .47 * s, .07 * s, .07 * s)); p.fillPath(dot, QBrush(p.pen().color()))
    p.drawLine(QPointF(.6 * s, .36 * s), QPointF(.92 * s, .5 * s)); p.drawLine(QPointF(.92 * s, .5 * s), QPointF(.6 * s, .64 * s))


def _phone(p, s):
    p.drawRoundedRect(QRectF(.3 * s, .06 * s, .4 * s, .88 * s), s * .08, s * .08)
    p.drawLine(QPointF(.44 * s, .16 * s), QPointF(.56 * s, .16 * s))
    dot = QPainterPath(); dot.addEllipse(QRectF(.465 * s, .83 * s, .07 * s, .07 * s)); p.fillPath(dot, QBrush(p.pen().color()))


ICONS.update({"active": _active, "present": _present, "late": _late, "pending": _pending, "leaveday": _leaveday, "checkout": _checkout, "phone": _phone})


# ---- نظام أيقونات أزرار شريط الأدوات (طباعة/تصدير/استيراد/تعديل/حذف/تفعيل) — طلب المستخدم المباشر
# "حط لي جوا داخل التصاميم أيقونات مثل الطباعة، مثل PDF... بدي كل شيء يكون نظام أيقونات".
def _edit(p, s):
    body = QPainterPath(); body.moveTo(.62 * s, .16 * s); body.lineTo(.84 * s, .38 * s); body.lineTo(.4 * s, .82 * s); body.lineTo(.16 * s, .86 * s); body.lineTo(.2 * s, .62 * s); body.closeSubpath()
    p.drawPath(body); p.drawLine(QPointF(.55 * s, .23 * s), QPointF(.77 * s, .45 * s))


def _trash(p, s):
    p.drawLine(QPointF(.2 * s, .28 * s), QPointF(.8 * s, .28 * s)); p.drawLine(QPointF(.38 * s, .14 * s), QPointF(.62 * s, .14 * s))
    p.drawLine(QPointF(.26 * s, .28 * s), QPointF(.3 * s, .9 * s)); p.drawLine(QPointF(.74 * s, .28 * s), QPointF(.7 * s, .9 * s)); p.drawLine(QPointF(.3 * s, .9 * s), QPointF(.7 * s, .9 * s))
    p.drawLine(QPointF(.42 * s, .4 * s), QPointF(.44 * s, .78 * s)); p.drawLine(QPointF(.58 * s, .4 * s), QPointF(.56 * s, .78 * s))


def _print(p, s):
    p.drawRoundedRect(QRectF(.16 * s, .34 * s, .68 * s, .36 * s), s * .06, s * .06)
    p.drawRect(QRectF(.3 * s, .1 * s, .4 * s, .26 * s)); p.drawRect(QRectF(.28 * s, .62 * s, .44 * s, .3 * s))


def _power(p, s):
    p.drawLine(QPointF(.5 * s, .14 * s), QPointF(.5 * s, .48 * s))
    arc = QPainterPath(); arc.moveTo(.68 * s, .26 * s); arc.arcTo(QRectF(.16 * s, .22 * s, .68 * s, .68 * s), 55, 250); p.drawPath(arc)


def _upload(p, s):
    p.drawLine(QPointF(.18 * s, .86 * s), QPointF(.82 * s, .86 * s)); p.drawLine(QPointF(.5 * s, .78 * s), QPointF(.5 * s, .22 * s))
    p.drawLine(QPointF(.5 * s, .22 * s), QPointF(.3 * s, .42 * s)); p.drawLine(QPointF(.5 * s, .22 * s), QPointF(.7 * s, .42 * s))


def _download(p, s):
    p.drawLine(QPointF(.18 * s, .86 * s), QPointF(.82 * s, .86 * s)); p.drawLine(QPointF(.5 * s, .14 * s), QPointF(.5 * s, .7 * s))
    p.drawLine(QPointF(.5 * s, .7 * s), QPointF(.3 * s, .5 * s)); p.drawLine(QPointF(.5 * s, .7 * s), QPointF(.7 * s, .5 * s))


ICONS.update({"edit": _edit, "trash": _trash, "print": _print, "power": _power, "upload": _upload, "download": _download})


# ---- أيقونات إضافية: اعتماد/رفض الإجازات، تحديث القوائم، حفظ الإعدادات (نفس نظام الأيقونات أعلاه،
# توسيع للصفحات خارج الموظفين: الإجازات والسلف والمستخدمون وسجل التدقيق وقواعد الرواتب)
def _check(p, s):
    p.drawLine(QPointF(.18 * s, .52 * s), QPointF(.4 * s, .76 * s)); p.drawLine(QPointF(.4 * s, .76 * s), QPointF(.84 * s, .26 * s))


def _ban(p, s):
    p.drawEllipse(QRectF(.16 * s, .16 * s, .68 * s, .68 * s)); p.drawLine(QPointF(.28 * s, .72 * s), QPointF(.72 * s, .28 * s))


def _refresh(p, s):
    arc1 = QPainterPath(); arc1.moveTo(.8 * s, .5 * s); arc1.arcTo(QRectF(.18 * s, .18 * s, .64 * s, .64 * s), 10, 260); p.drawPath(arc1)
    p.drawLine(QPointF(.8 * s, .5 * s), QPointF(.64 * s, .42 * s)); p.drawLine(QPointF(.8 * s, .5 * s), QPointF(.74 * s, .68 * s))


def _save(p, s):
    p.drawRoundedRect(QRectF(.16 * s, .16 * s, .68 * s, .68 * s), s * .08, s * .08)
    p.drawRect(QRectF(.32 * s, .16 * s, .36 * s, .24 * s)); p.drawRoundedRect(QRectF(.28 * s, .54 * s, .44 * s, .3 * s), s * .03, s * .03)


ICONS.update({"check": _check, "ban": _ban, "refresh": _refresh, "save": _save})


def icon(name, color="#ffffff"):
    return QIcon(_pix(ICONS[name], 64, color))


def badge(name, c1, c2, size=44):
    """شارة زجاجية-وهّاجة (Glassmorphism): هالة وهج ملوّنة مموّهة خلف لوح زجاجي شبه شفاف، برمز أبيض فوقه —
    تبديل للشكل القديم (مربع تدرّج لوني صلب) بالهوية الزجاجية المعتمدة بالتصميم الجديد (توهّج + تجميد + لمعان حافة)،
    مطابق لنفس وصفة البادجات بمخطط Aurora (Main.dc.html / Status.dc.html)."""
    pad = max(5, round(size * .26))
    full = size + pad * 2
    pm = QPixmap(full, full); pm.fill(Qt.transparent)
    p = QPainter(pm); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.SmoothPixmapTransform)
    cx = cy = full / 2.0
    ca, cb = QColor(c1), QColor(c2)
    mid = QColor((ca.red() + cb.red()) // 2, (ca.green() + cb.green()) // 2, (ca.blue() + cb.blue()) // 2)
    # هالة الوهج: طبقات متراكبة من تدرّج شعاعي بألفا متناقصة، تحاكي ضبابية (Blur) بلا QGraphicsBlurEffect
    for rad, alpha in ((full * .52, 40), (full * .40, 60), (full * .30, 85)):
        rg = QRadialGradient(QPointF(cx, cy), rad)
        rg.setColorAt(0, QColor(mid.red(), mid.green(), mid.blue(), alpha))
        rg.setColorAt(1, QColor(mid.red(), mid.green(), mid.blue(), 0))
        p.setPen(Qt.NoPen); p.setBrush(QBrush(rg)); p.drawEllipse(QPointF(cx, cy), rad, rad)
    # اللوح الزجاجي: سطح شبه شفاف (لا تدرّج لوني صلب كالسابق) + صبغة بألوان البادج + تلميع علوي + حد لامع رفيع
    r = QRectF(pad + 1.2, pad + 1.2, size - 2.4, size - 2.4)
    path = QPainterPath(); path.addRoundedRect(r, size * .32, size * .32)
    glass = QLinearGradient(r.topLeft(), r.bottomRight())
    glass.setColorAt(0, QColor(255, 255, 255, 60)); glass.setColorAt(1, QColor(255, 255, 255, 22))
    p.fillPath(path, glass)
    tint = QLinearGradient(r.topLeft(), r.bottomRight())
    tint.setColorAt(0, QColor(ca.red(), ca.green(), ca.blue(), 85)); tint.setColorAt(1, QColor(cb.red(), cb.green(), cb.blue(), 85))
    p.fillPath(path, tint)
    sheen = QLinearGradient(r.topLeft(), r.bottomLeft())
    sheen.setColorAt(0, QColor(255, 255, 255, 130)); sheen.setColorAt(.55, QColor(255, 255, 255, 0))
    p.fillPath(path, sheen)
    p.setPen(QPen(QColor(255, 255, 255, 190), 1.2)); p.drawPath(path)
    glyph = _pix(ICONS[name], 64, "#ffffff").scaled(int(size * .52), int(size * .52), Qt.KeepAspectRatio, Qt.SmoothTransformation)
    p.drawPixmap(int(cx - glyph.width() / 2), int(cy - glyph.height() / 2), glyph)
    p.end()
    return QIcon(pm)


def apply(app, dark=False):
    app.setStyleSheet(QSS_DARK if dark else QSS)
