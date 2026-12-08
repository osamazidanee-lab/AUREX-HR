"""مظهر زجاجي (Glassmorphism) + أيقونات مرسومة بالكود (بلا ملفات خارجية)."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap

QSS = """
/* ===== هوية AUREX HR الجديدة — "الفينيق البرونزي" (Rose-Gold Phoenix) =====
   هاد التصميم مبني من الصفر على ألوان شعار البرنامج الفعلي (طائر الفينيق البرونزي/الذهبي الوردي +
   كلمة AUREX) بدل النمط البنفسجي/الوردي الباستيل القديم اللي ما كان متناسق مع الشعار إطلاقاً (كان
   الشعار موجود بالواجهة بس الألوان المحيطة فيه — الشريط العلوي، الأزرار، الخلفية — كلها نمط لوني
   مختلف تماماً عنه، وهذا بالضبط اللي اشتكى منه المستخدم: "الشعار ما نزل بالتصميم").
   الفكرة: خلفية عاجية (Ivory) دافئة ونظيفة بدل تدرّج لافندر/وردي/نعناعي صاخب، وشريط علوي بنّي غامق
   (Espresso) دائم فوق أي خلفية — نفس لغة "رأس داكن + محتوى فاتح" المستخدمة بالهويات الفخمة (ساعات/
   مجوهرات) — مع لمسة ذهبية-برونزية مأخوذة حرفياً من تدرّج ريش الفينيق بالشعار لكل الأزرار والعناصر
   النشطة. هاد الملف بالذات (home header + القوائم العلوية) هو العيّنة الأولى المتفق عليها مع المستخدم
   قبل تعميم نفس الهوية على باقي شاشات البرنامج. */
QMainWindow, QDialog { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #faf6f0, stop:0.55 #f6efe6, stop:1 #f1e9dc); }
QWidget { color: #2b2118; font-size: 13px; }
QStackedWidget, QStackedWidget > QWidget { background: transparent; }
QLabel { background: transparent; }
QGroupBox { background: rgba(255,255,255,0.78); border: 1px solid rgba(164,114,91,0.32); border-radius: 14px; margin-top: 16px; padding: 14px 10px 10px 10px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top right; right: 16px; padding: 0 8px; color: #6b4536; }
QListWidget, QTableWidget, QPlainTextEdit, QTextEdit, QTextBrowser { background: rgba(255,255,255,0.90); border: 1px solid rgba(164,114,91,0.30); border-radius: 12px; gridline-color: rgba(164,114,91,0.16); selection-background-color: rgba(164,114,91,0.30); selection-color: #2b2118; alternate-background-color: rgba(164,114,91,0.06); }
QHeaderView::section { background: rgba(164,114,91,0.18); color: #6b4536; border: none; padding: 6px; font-weight: 700; }
QTableCornerButton::section { background: rgba(164,114,91,0.18); border: none; }
QLineEdit, QSpinBox, QComboBox, QDateEdit, QTimeEdit, QDoubleSpinBox { background: rgba(255,255,255,0.96); border: 1px solid rgba(164,114,91,0.42); border-radius: 10px; padding: 6px 10px; selection-background-color: #8f5f4b; selection-color: white; }
QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QDateEdit:focus, QPlainTextEdit:focus, QTimeEdit:focus, QDoubleSpinBox:focus { border: 1px solid #a4725b; background: #ffffff; }
QComboBox QAbstractItemView { background: #ffffff; color: #2b2118; selection-background-color: #f3ece1; selection-color: #3c2a20; border: 1px solid #c9a08c; border-radius: 8px; }
QPushButton { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 rgba(255,255,255,0.98), stop:1 rgba(243,236,225,0.88)); border: 1px solid rgba(164,114,91,0.48); border-radius: 11px; padding: 7px 16px; font-weight: 600; color: #2b2118; }
QPushButton:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #f3ece1, stop:1 #e6d7c3); border-color: #a4725b; }
QPushButton:pressed { background: #c9a08c; }
QPushButton:disabled { color: rgba(43,33,24,0.38); border-color: rgba(164,114,91,0.2); background: rgba(246,239,230,0.8); }
QPushButton:default { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #c9a08c, stop:1 #8f5f4b); color: #ffffff; border: 1px solid #6b4536; }
/* أزرار أيقونة صغيرة بحجم ثابت (🔌✏️🗑 ببطاقة الجهاز، 🔄 سحب اسم الجهاز، EN/AR): padding الافتراضي أعلاه
   (7px 16px) يعني 32px حشو أفقي وحده — أكبر من عرض هذه الأزرار (30-40px) بالكامل، فما يضل أي مساحة لرسم
   الرمز/النص، ويظهر الزر فارغاً تماماً بلا أي أيقونة ظاهرة. حشو أصغر بكثير يحل المشكلة. */
QPushButton#iconbtn { padding: 2px; }
QCheckBox, QRadioButton { spacing: 8px; background: transparent; }
QListWidget#side { background: rgba(255,255,255,0.82); border: 1px solid rgba(164,114,91,0.32); border-radius: 18px; padding: 8px; outline: none; }
QListWidget#side::item { padding: 11px 10px; margin: 3px 2px; border-radius: 12px; }
QListWidget#side::item:hover { background: rgba(164,114,91,0.12); }
QListWidget#side::item:selected { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #c9a08c, stop:1 #8f5f4b); border: 1px solid #6b4536; color: #ffffff; }
QScrollBar:vertical { background: transparent; width: 10px; } QScrollBar::handle:vertical { background: rgba(164,114,91,0.38); border-radius: 5px; min-height: 24px; }
QScrollBar:horizontal { background: transparent; height: 10px; } QScrollBar::handle:horizontal { background: rgba(164,114,91,0.38); border-radius: 5px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QMessageBox, QMessageBox QLabel { background: #ffffff; color: #2b2118; }
QFrame#card { background: rgba(255,255,255,0.80); border: 1px solid rgba(164,114,91,0.20); border-radius: 18px; }
QFrame#card QLabel#big { font-size: 34px; font-weight: 700; color: #6b4536; }
QFrame#card QLabel#cap { font-size: 13px; color: #7a6a5d; }
/* بطاقات إحصائية بشارة أيقونة فوق الرقم: سطح أبيض نظيف بحدّ برونزي رفيع، مستوحى مباشرة من لون شعار
   الفينيق (بدل الزجاج شبه الشفاف اللي ما كان يبرز فوق الخلفية العاجية الجديدة بوضوح). */
QFrame#statcard { background: rgba(255,255,255,0.88); border: 1px solid rgba(164,114,91,0.22); border-radius: 20px; }
QFrame#statcard QLabel#big { font-size: 30px; font-weight: 700; color: #2b2118; }
QFrame#statcard QLabel#cap { font-size: 12px; color: #8f5f4b; }
/* نسخة مصغّرة من statcard (صف الإحصائيات بالشاشة الرئيسية بعد طلب المستخدم تصغيرها وجعلها قابلة
   للإخفاء) — شارة ورقم وتسمية أصغر بكثير وحشو أقل. */
QFrame#statcardmini { background: rgba(255,255,255,0.88); border: 1px solid rgba(164,114,91,0.22); border-radius: 14px; }
QFrame#statcardmini QLabel#big { font-size: 17px; font-weight: 700; color: #2b2118; }
QFrame#statcardmini QLabel#cap { font-size: 9.5px; color: #8f5f4b; }
/* الشريط العلوي: بنّي غامق (Espresso) ثابت دائماً بنفس تدرّج ريش طائر الفينيق بالشعار — هوية بصرية واحدة
   "رأس داكن + محتوى عاجي فاتح" بدل الزجاج شبه الشفاف اللي كان يذوب بالخلفية ولا يعكس ألوان الشعار إطلاقاً. */
QFrame#navheader { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #3c2a20, stop:1 #241a13); border: 1px solid rgba(0,0,0,0.25); border-radius: 22px; }
QFrame#navheader QLabel#title { color: #f6efe6; }
QFrame#navheader QLabel#hint { color: #d9b08f; }
QFrame#navheader QLabel#clock { color: #e8c9a0; }
QFrame#navheader QLabel#date { color: #c9a08c; }
/* شريط رفيع زخرفي بتدرّج برونزي-ذهبي (نفس تدرّج ريش الفينيق بالشعار بالضبط) تحت الشريط الداكن مباشرة. */
QFrame#brandstrip { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #c9a08c, stop:0.5 #a4725b, stop:1 #6b4536); border: none; border-radius: 3px; }
/* فاصل رفيع + تسمية صغيرة بين كل مجموعة أقسام وأخرى. */
QFrame#navdivider { background: rgba(164,114,91,0.22); border: none; }
QLabel#navgrouptag { color: rgba(107,69,54,0.6); font-size: 10px; font-weight: 700; background: transparent; }
/* تذييل بأسفل الصفحة الرئيسية — نفس تدرّج الشريط العلوي الداكن ليغلق "إطار" الهوية حول الصفحة. */
QFrame#navfooter { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6b4536, stop:1 #3c2a20); border-radius: 16px; }
QFrame#navfooter QLabel { color: rgba(255,255,255,0.92); font-size: 12px; }
/* شريط التنقّل العلوي (navrow): خلفية عاجية فاتحة شبه شفافة، متناسقة مع خلفية الصفحة لا مع الشريط الداكن. */
QFrame#navrow { background: rgba(255,255,255,0.55); border: none; border-bottom: 1px solid rgba(164,114,91,0.26); }
QFrame#navsep { background: rgba(164,114,91,0.3); border: none; }
/* شريط القوائم الكلاسيكي: زر نصّي لكل مجموعة + قائمة منسدلة أيقونة/عنوان تحته — بألوان الهوية البرونزية
   الجديدة بدل الرمادي الافتراضي لـ Qt أو الباستيل القديم. */
QToolButton#navmenubtn { background: transparent; border: none; border-radius: 9px; padding: 6px 12px; font-size: 13px; font-weight: 600; color: #3c2a20; }
QToolButton#navmenubtn:hover { background: rgba(164,114,91,0.16); }
QToolButton#navmenubtn::menu-indicator { image: none; }
QMenu { background: rgba(255,255,255,0.98); border: 1px solid rgba(164,114,91,0.32); border-radius: 12px; padding: 6px; }
QMenu::item { padding: 7px 14px; border-radius: 8px; color: #3c2a20; font-size: 13px; }
QMenu::item:selected { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #f3ece1, stop:1 #e8d9c4); color: #3c2a20; }
QMenu::separator { height: 1px; background: rgba(164,114,91,0.25); margin: 4px 8px; }
/* مربع البحث العام بالشريط العلوي. */
QLineEdit#gsearch { background: rgba(255,255,255,0.88); border: 1px solid rgba(164,114,91,0.32); border-radius: 9px; padding: 5px 10px; font-size: 12px; color: #3c2a20; }
QLineEdit#gsearch:focus { border: 1px solid #a4725b; background: #ffffff; }
QPushButton#menubtn { font-size: 18px; font-weight: 700; padding: 4px; border-radius: 10px; }
QPushButton#primary { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #c9a08c, stop:1 #8f5f4b); color: #ffffff; border: 1px solid #6b4536; padding: 9px 22px; font-size: 14px; }
QPushButton#primary:hover { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #d9b8a4, stop:1 #a4725b); }
/* بانر ترحيبي أعلى الصفحة الرئيسية: زجاجي برونزي شفاف فوق الخلفية العاجية — يحمل شعار الفينيق فعلياً
   كجزء من ألوانه (بدل التدرّج البنفسجي/الوردي القديم اللي ما كان له أي علاقة بالشعار). */
QFrame#hero { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 rgba(164,114,91,0.26), stop:1 rgba(143,95,75,0.16)); border-radius: 16px; border: 1px solid rgba(255,255,255,0.7); }
QFrame#hero QLabel#herotitle { color: #3c2a20; font-size: 16px; font-weight: 800; }
QFrame#hero QLabel#herosub { color: #8f5f4b; font-size: 11px; font-weight: 700; }
QFrame#hero QLabel#herotag { color: rgba(107,69,54,0.75); font-size: 9.5px; }
/* واجهة تسجيل الدخول: نفس هوية "رأس داكن + بطاقة عاجية" بدل النموذج الباستيل القديم. */
QWidget#loginwin { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #faf6f0, stop:0.55 #f6efe6, stop:1 #f1e9dc); }
QFrame#logincard { background: rgba(255,255,255,0.88); border: 1px solid rgba(164,114,91,0.32); border-radius: 20px; }
QLabel#logintitle { color: #3c2a20; font-size: 15px; font-weight: 800; margin-top: 2px; margin-bottom: 4px; }
QLineEdit#logininput { background: rgba(255,255,255,0.92); border: 1px solid rgba(164,114,91,0.28); border-radius: 10px; padding: 6px 10px; font-size: 13px; color: #3c2a20; }
QLineEdit#logininput:focus { border: 1px solid #a4725b; }
QLabel#title { font-size: 22px; font-weight: 700; color: #2b2118; }
QLabel#hint { color: #7a6a5d; }
QLabel#clock { font-size: 20px; font-weight: 700; color: #8f5f4b; }
QLabel#date { font-size: 11px; color: #7a6a5d; }
QTabWidget::pane { border: 1px solid rgba(164,114,91,0.32); border-radius: 12px; background: rgba(255,255,255,0.75); top: -1px; }
QTabBar::tab { background: rgba(255,255,255,0.82); border: 1px solid rgba(164,114,91,0.28); padding: 7px 16px; margin: 2px; border-radius: 10px; }
QTabBar::tab:selected { background: #f3ece1; color: #6b4536; font-weight: 700; }
QScrollArea { background: transparent; border: 1px solid rgba(164,114,91,0.26); border-radius: 12px; }
QScrollArea > QWidget > QWidget { background: transparent; }
/* حبّة زجاجية برونزية بدل الزجاج الأبيض/البنفسجي القديم. */
QPushButton#dock { padding: 0; border-radius: 14px;
  background: rgba(164,114,91,0.08); border: 1px solid rgba(164,114,91,0.20); }
QPushButton#dock:hover { background: rgba(164,114,91,0.16); border-color: rgba(164,114,91,0.38); }
QPushButton#dock:pressed { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #c9a08c, stop:1 #8f5f4b); border-color: #6b4536; }
QLabel#dockcap { color: #3c2a20; font-size: 11px; font-weight: 700; background: transparent; }
/* زر إظهار/إخفاء صف الإحصائيات المصغّرة بالشاشة الرئيسية — حبّة صغيرة خفيفة بدل زر عادي بحجم كامل. */
QPushButton#statstoggle { background: rgba(164,114,91,0.1); border: 1px solid rgba(164,114,91,0.26); border-radius: 12px; padding: 4px 12px; font-size: 11px; font-weight: 700; color: #6b4536; }
QPushButton#statstoggle:hover { background: rgba(164,114,91,0.2); }
QPushButton#back { padding: 8px 18px; font-size: 14px; }
QPushButton#bk { padding: 6px 12px; }
QToolTip { background: #3c2a20; color: #f3ece1; border: 1px solid #8f5f4b; padding: 5px; }
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button { width: 0; border: none; }
QProgressBar { border: 1px solid rgba(164,114,91,0.42); border-radius: 8px; text-align: center; background: white; }
QProgressBar::chunk { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #c9a08c, stop:1 #8f5f4b); border-radius: 7px; }
"""

QSS_DARK = """
/* هوية AUREX HR الجديدة — "الفينيق البرونزي" (نسخة الوضع الداكن): نفس الشريط العلوي البنّي الغامق
   بالضبط (ليضل عنصر التعرّف على الهوية ثابت بكل الحالات)، وخلفية/أسطح اسبريسو داكنة دافئة بدل الأسود/
   البنّي الباهت القديم، مع نفس اللمسة الذهبية-البرونزية لكل عنصر نشط. */
QMainWindow, QDialog { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #17110c, stop:0.5 #120d09, stop:1 #0d0a07); }
QWidget { color: #f1e6da; font-size: 13px; }
QStackedWidget, QStackedWidget > QWidget { background: transparent; }
QLabel { background: transparent; }
QGroupBox { background: rgba(45,33,25,0.80); border: 1px solid rgba(164,114,91,0.35); border-radius: 14px; margin-top: 16px; padding: 14px 10px 10px 10px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top right; right: 16px; padding: 0 8px; color: #d9b08f; }
QListWidget, QTableWidget, QPlainTextEdit, QTextEdit, QTextBrowser { background: rgba(45,33,25,0.90); border: 1px solid rgba(164,114,91,0.32); border-radius: 12px; gridline-color: rgba(164,114,91,0.18); selection-background-color: rgba(164,114,91,0.35); selection-color: #f6efe6; alternate-background-color: rgba(164,114,91,0.07); }
QHeaderView::section { background: rgba(164,114,91,0.20); color: #d9b08f; border: none; padding: 6px; font-weight: 700; }
QTableCornerButton::section { background: rgba(164,114,91,0.20); border: none; }
QLineEdit, QSpinBox, QComboBox, QDateEdit, QTimeEdit, QDoubleSpinBox { background: rgba(45,33,25,0.94); border: 1px solid rgba(164,114,91,0.45); border-radius: 10px; padding: 6px 10px; selection-background-color: #8f5f4b; selection-color: white; }
QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QDateEdit:focus, QPlainTextEdit:focus, QTimeEdit:focus, QDoubleSpinBox:focus { border: 1px solid #a4725b; background: #382a1f; }
QComboBox QAbstractItemView { background: #382a1f; color: #f1e6da; selection-background-color: #5c4330; selection-color: #f6efe6; border: 1px solid #c9a08c; border-radius: 8px; }
QPushButton { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 rgba(64,47,35,0.92), stop:1 rgba(45,33,25,0.82)); border: 1px solid rgba(164,114,91,0.5); border-radius: 11px; padding: 7px 16px; font-weight: 600; color: #f6efe6; }
QPushButton:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #e6d7c3, stop:1 #d9b8a4); border-color: #a4725b; color: #2b2118; }
QPushButton:pressed { background: #c9a08c; }
QPushButton:disabled { color: rgba(241,230,218,0.35); border-color: rgba(164,114,91,0.2); background: rgba(255,255,255,0.04); }
QPushButton:default { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #c9a08c, stop:1 #8f5f4b); color: #ffffff; border: 1px solid #6b4536; }
/* أزرار أيقونة صغيرة بحجم ثابت (🔌✏️🗑 ببطاقة الجهاز، 🔄 سحب اسم الجهاز، EN/AR): padding الافتراضي أعلاه
   (7px 16px) يعني 32px حشو أفقي وحده — أكبر من عرض هذه الأزرار (30-40px) بالكامل، فما يضل أي مساحة لرسم
   الرمز/النص، ويظهر الزر فارغاً تماماً بلا أي أيقونة ظاهرة. حشو أصغر بكثير يحل المشكلة. */
QPushButton#iconbtn { padding: 2px; }
QCheckBox, QRadioButton { spacing: 8px; background: transparent; }
QListWidget#side { background: rgba(38,28,21,0.85); border: 1px solid rgba(164,114,91,0.35); border-radius: 18px; padding: 8px; outline: none; }
QListWidget#side::item { padding: 11px 10px; margin: 3px 2px; border-radius: 12px; }
QListWidget#side::item:hover { background: rgba(164,114,91,0.14); }
QListWidget#side::item:selected { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #a4725b, stop:1 #6b4536); border: 1px solid #c9a08c; color: #f6efe6; }
QScrollBar:vertical { background: transparent; width: 10px; } QScrollBar::handle:vertical { background: rgba(164,114,91,0.42); border-radius: 5px; min-height: 24px; }
QScrollBar:horizontal { background: transparent; height: 10px; } QScrollBar::handle:horizontal { background: rgba(164,114,91,0.42); border-radius: 5px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QMessageBox, QMessageBox QLabel { background: #382a1f; color: #f1e6da; }
QFrame#card { background: rgba(38,28,21,0.76); border: 1px solid rgba(164,114,91,0.26); border-radius: 18px; }
QFrame#card QLabel#big { font-size: 34px; font-weight: 700; color: #d9b08f; }
QFrame#card QLabel#cap { font-size: 13px; color: #b8a494; }
QFrame#statcard { background: rgba(38,28,21,0.82); border: 1px solid rgba(164,114,91,0.26); border-radius: 20px; }
QFrame#statcard QLabel#big { font-size: 30px; font-weight: 700; color: #f6efe6; }
QFrame#statcard QLabel#cap { font-size: 12px; color: #c9a08c; }
QFrame#statcardmini { background: rgba(38,28,21,0.82); border: 1px solid rgba(164,114,91,0.26); border-radius: 14px; }
QFrame#statcardmini QLabel#big { font-size: 17px; font-weight: 700; color: #f6efe6; }
QFrame#statcardmini QLabel#cap { font-size: 9.5px; color: #c9a08c; }
/* نفس الشريط العلوي البنّي الغامق تماماً كالوضع الفاتح — هوية ثابتة بكل الحالات. */
QFrame#navheader { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #241a13, stop:1 #170f0a); border: 1px solid rgba(0,0,0,0.4); border-radius: 22px; }
QFrame#navheader QLabel#title { color: #f6efe6; }
QFrame#navheader QLabel#hint { color: #d9b08f; }
QFrame#navheader QLabel#clock { color: #e8c9a0; }
QFrame#navheader QLabel#date { color: #c9a08c; }
QFrame#brandstrip { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #c9a08c, stop:0.5 #a4725b, stop:1 #6b4536); border: none; border-radius: 3px; }
QFrame#navdivider { background: rgba(164,114,91,0.2); border: none; }
QLabel#navgrouptag { color: rgba(201,160,140,0.6); font-size: 10px; font-weight: 700; background: transparent; }
QFrame#navfooter { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6b4536, stop:1 #3c2a20); border-radius: 16px; }
QFrame#navfooter QLabel { color: rgba(255,255,255,0.92); font-size: 12px; }
QFrame#navrow { background: rgba(23,18,13,0.62); border: none; border-bottom: 1px solid rgba(164,114,91,0.28); }
QFrame#navsep { background: rgba(164,114,91,0.3); border: none; }
QToolButton#navmenubtn { background: transparent; border: none; border-radius: 9px; padding: 6px 12px; font-size: 13px; font-weight: 600; color: #f6efe6; }
QToolButton#navmenubtn:hover { background: rgba(164,114,91,0.2); }
QToolButton#navmenubtn::menu-indicator { image: none; }
QMenu { background: rgba(28,20,15,0.98); border: 1px solid rgba(164,114,91,0.35); border-radius: 12px; padding: 6px; }
QMenu::item { padding: 7px 14px; border-radius: 8px; color: #f6efe6; font-size: 13px; }
QMenu::item:selected { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6b4536, stop:1 #4a362a); color: #f6efe6; }
QMenu::separator { height: 1px; background: rgba(164,114,91,0.25); margin: 4px 8px; }
/* مربع البحث العام بالشريط العلوي. */
QLineEdit#gsearch { background: rgba(38,28,21,0.88); border: 1px solid rgba(164,114,91,0.35); border-radius: 9px; padding: 5px 10px; font-size: 12px; color: #f6efe6; }
QLineEdit#gsearch:focus { border: 1px solid #c9a08c; background: #382a1f; }
QPushButton#menubtn { font-size: 18px; font-weight: 700; padding: 4px; border-radius: 10px; }
QPushButton#primary { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #c9a08c, stop:1 #8f5f4b); color: #ffffff; border: 1px solid #6b4536; padding: 9px 22px; font-size: 14px; }
QPushButton#primary:hover { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #d9b8a4, stop:1 #a4725b); }
/* بانر ترحيبي أعلى الصفحة الرئيسية — نفس لمسة الفينيق البرونزي فوق خلفية الإسبريسو الداكنة. */
QFrame#hero { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 rgba(164,114,91,0.32), stop:1 rgba(107,69,54,0.2)); border-radius: 16px; border: 1px solid rgba(164,114,91,0.3); }
QFrame#hero QLabel#herotitle { color: #f6efe6; font-size: 16px; font-weight: 800; }
QFrame#hero QLabel#herosub { color: #d9b08f; font-size: 11px; font-weight: 700; }
QFrame#hero QLabel#herotag { color: rgba(201,160,140,0.8); font-size: 9.5px; }
QWidget#loginwin { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #17110c, stop:0.5 #120d09, stop:1 #0d0a07); }
QFrame#logincard { background: rgba(38,28,21,0.88); border: 1px solid rgba(164,114,91,0.35); border-radius: 20px; }
QLabel#logintitle { color: #f6efe6; font-size: 15px; font-weight: 800; margin-top: 2px; margin-bottom: 4px; }
QLineEdit#logininput { background: rgba(56,42,31,0.92); border: 1px solid rgba(164,114,91,0.32); border-radius: 10px; padding: 6px 10px; font-size: 13px; color: #f6efe6; }
QLineEdit#logininput:focus { border: 1px solid #c9a08c; }
QLabel#title { font-size: 22px; font-weight: 700; color: #f6efe6; }
QLabel#hint { color: #b8a494; }
QLabel#clock { font-size: 20px; font-weight: 700; color: #d9b08f; }
QLabel#date { font-size: 11px; color: #b8a494; }
QTabWidget::pane { border: 1px solid rgba(164,114,91,0.35); border-radius: 12px; background: rgba(38,28,21,0.75); top: -1px; }
QTabBar::tab { background: rgba(38,28,21,0.85); border: 1px solid rgba(164,114,91,0.32); padding: 7px 16px; margin: 2px; border-radius: 10px; }
QTabBar::tab:selected { background: #5c4330; color: #f6efe6; font-weight: 700; }
QScrollArea { background: transparent; border: 1px solid rgba(164,114,91,0.28); border-radius: 12px; }
QScrollArea > QWidget > QWidget { background: transparent; }
QPushButton#dock { padding: 0; border-radius: 14px;
  background: rgba(164,114,91,0.1); border: 1px solid rgba(164,114,91,0.22); }
QPushButton#dock:hover { background: rgba(164,114,91,0.18); border-color: rgba(164,114,91,0.4); }
QPushButton#dock:pressed { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #c9a08c, stop:1 #8f5f4b); border-color: #6b4536; }
QLabel#dockcap { color: #f6efe6; font-size: 11px; font-weight: 700; background: transparent; }
QPushButton#statstoggle { background: rgba(164,114,91,0.14); border: 1px solid rgba(164,114,91,0.3); border-radius: 12px; padding: 4px 12px; font-size: 11px; font-weight: 700; color: #d9b08f; }
QPushButton#statstoggle:hover { background: rgba(164,114,91,0.24); }
QPushButton#back { padding: 8px 18px; font-size: 14px; }
QPushButton#bk { padding: 6px 12px; }
QToolTip { background: #241a13; color: #f6efe6; border: 1px solid #a4725b; padding: 5px; }
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button { width: 0; border: none; }
QProgressBar { border: 1px solid rgba(164,114,91,0.42); border-radius: 8px; text-align: center; background: #241a13; }
QProgressBar::chunk { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #c9a08c, stop:1 #8f5f4b); border-radius: 7px; }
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
