# -*- coding: utf-8 -*-
"""
Generates the comprehensive screenshot guide document for Kuzmina's course work.
Creates: ІНСТРУКЦІЯ_СКРІНШОТИ_КУРСОВА.docx
"""
import os
import shutil
import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

doc = docx.Document()

# Page Margins: 2 cm
for sec in doc.sections:
    sec.top_margin = Inches(0.79)
    sec.bottom_margin = Inches(0.79)
    sec.left_margin = Inches(0.98)
    sec.right_margin = Inches(0.59)

# Helper styles
def set_run_font(run, name="Segoe UI", size=11, bold=False, italic=False, color=None, highlight=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color
    if highlight:
        run.font.highlight_color = highlight

def add_header(text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    if level == 1:
        set_run_font(run, size=16, bold=True, color=RGBColor(5, 150, 105)) # Emerald dark
    elif level == 2:
        set_run_font(run, size=13, bold=True, color=RGBColor(15, 23, 42))
    elif level == 3:
        set_run_font(run, size=11.5, bold=True, color=RGBColor(51, 65, 85))
    return p

def add_card_box(title, lines, highlight_badge="🟡 УВАГА"):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.8)
    
    # Border & shading: soft slate border, emerald left accent
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>\n'
        f'  <w:left w:val="single" w:sz="36" w:space="0" w:color="10B981"/>\n' # emerald thick border
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>\n'
        f'  <w:right w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>\n'
        f'</w:tcBorders>'
    )
    tcPr.append(tcBorders)
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F8FAFC"/>')
    tcPr.append(shd)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    
    r_badge = p.add_run(f"[{highlight_badge}] ")
    set_run_font(r_badge, size=10.5, bold=True, highlight=WD_COLOR_INDEX.YELLOW, color=RGBColor(180, 0, 0))
    
    r_title = p.add_run(title + "\n")
    set_run_font(r_title, size=11.5, bold=True, color=RGBColor(15, 23, 42))
    
    for l in lines:
        r_line = p.add_run(l + "\n")
        set_run_font(r_line, size=10.5, color=RGBColor(51, 65, 85))
    
    # Spacer paragraph
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(2)
    sp.paragraph_format.space_after = Pt(4)

# ================= DOCUMENT CONTENT =================

# Title
p_title = doc.add_paragraph()
p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_title.paragraph_format.space_before = Pt(12)
p_title.paragraph_format.space_after = Pt(2)
r = p_title.add_run("ПОКРОКОВА ІНСТРУКЦІЯ ТА ГАЙД ЗІ СТВОРЕННЯ СКРІНШОТІВ\nДЛЯ КУРСОВОЇ РОБОТИ")
set_run_font(r, size=16, bold=True, color=RGBColor(5, 150, 105))

p_sub = doc.add_paragraph()
p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_sub.paragraph_format.space_after = Pt(14)
r_sub = p_sub.add_run("Тема: «Крос-платформний програмний комплекс розпізнавання чеків та фінансової аналітики (ReceiptScanner AI)»\nСтудентка: Кузьміна")
set_run_font(r_sub, size=11, italic=True, color=RGBColor(100, 116, 139))

# Callout banner
tbl_top = doc.add_table(rows=1, cols=1)
tbl_top.alignment = WD_TABLE_ALIGNMENT.CENTER
c_top = tbl_top.cell(0, 0)
c_top.width = Inches(6.8)
tcPr = c_top._tc.get_or_add_tcPr()
shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="FEF9C3"/>') # soft yellow background
tcPr.append(shd)
tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}><w:top w:val="single" w:sz="12" w:color="EAB308"/><w:left w:val="single" w:sz="12" w:color="EAB308"/><w:bottom w:val="single" w:sz="12" w:color="EAB308"/><w:right w:val="single" w:sz="12" w:color="EAB308"/></w:tcBorders>')
tcPr.append(tcBorders)

p_info = c_top.paragraphs[0]
p_info.paragraph_format.space_before = Pt(6)
p_info.paragraph_format.space_after = Pt(6)
r_i1 = p_info.add_run("📌 ЯК КОРИСТУВАТИСЯ ЦІЄЮ ІНСТРУКЦІЄЮ ТА ЗВІТОМ:\n")
set_run_font(r_i1, size=11, bold=True, color=RGBColor(161, 98, 7))
r_i2 = p_info.add_run(
    "1. У самому файлі звіту (Курсова_робота_Кузьміна_Сканер_чеків_ОНОВЛЕНА.docx) кожне місце, де розміщується скріншот, "
    "виділено ЯСКРАВИМ ЖОВТИМ МАРКЕРОМ 🟡 зі спеціальною плашкою [📸 МІСЦЕ ДЛЯ СКРІНШОТА: Рис. X.X.X]. Пропустити його неможливо!\n"
    "2. У цьому документі детально розписано, як за 2 кліки відкрити потрібне вікно у програмі (на ПК чи смартфоні), що саме сфотографувати та куди вставити.\n"
    "3. Усі зображення вже вставлені актуальні! Ця інструкція створена для того, щоб ви точно знали, де кожен екран знаходиться в програмі, якщо викладач запитає на захисті, або якщо ви захочете зробити додаткові власні знімки."
)
set_run_font(r_i2, size=10.5, color=RGBColor(113, 63, 18))

p_sp = doc.add_paragraph()

# 1. General Tips
add_header("1. Загальні правила та гарячі клавіші для зйомки екрана", level=1)
p_tips = doc.add_paragraph()
p_tips.paragraph_format.line_spacing = 1.2
p_tips.paragraph_format.space_after = Pt(8)
r_t = p_tips.add_run(
    "• Як зробити знімок окремого вікна на Windows: комбінація Win + Shift + S (обрати «Фрагмент вікна» або виділити прямокутник), або комбінація Alt + PrtScn (копіює активне вікно в буфер обміну, далі Ctrl + V у Word).\n"
    "• Як зробити знімок на смартфоні: одночасно натиснути кнопку живлення + гучність вгору (на iPhone або Android).\n"
    "• Стиль оформлення: використовуйте встановлену за замовчуванням темну тему Obsidian Dark зі смарагдовими акцентами — вона виглядає найбільш сучасно та технологічно.\n"
    "• Чистота кадру: розгортайте вікно десктопного додатку на весь екран або у комфортний розмір (1240×860 px), щоб не було обрізаних кнопок чи накладання інших вікон."
)
set_run_font(r_t, size=10.5, color=RGBColor(30, 41, 59))

# 2. Summary Table
add_header("2. Зведена таблиця всіх рисунків курсової роботи", level=1)

table = doc.add_table(rows=1, cols=4)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
table.autofit = False

headers = ["№ Рис.", "Назва рисунка", "Розділ звіту", "Де знаходиться в системі"]
col_widths = [Inches(1.0), Inches(2.5), Inches(1.1), Inches(2.2)]

hdr_cells = table.rows[0].cells
for idx, text in enumerate(headers):
    hdr_cells[idx].width = col_widths[idx]
    tcPr = hdr_cells[idx]._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="059669"/>') # emerald
    tcPr.append(shd)
    p = hdr_cells[idx].paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    set_run_font(r, size=10, bold=True, color=RGBColor(255, 255, 255))

fig_summary_data = [
    ("Рис. 3.1.1", "Структура реляційної бази даних у SQLite", "Розділ 3.1", "ER-діаграма таблиць receipts, items, users"),
    ("Рис. 3.1.2", "SQL-запит створення таблиці receipts", "Розділ 3.1", "Код DDL у src/database/db_manager.py"),
    ("Рис. 3.1.3", "SQL-запит створення таблиці receipt_items", "Розділ 3.1", "Код DDL у src/database/db_manager.py"),
    ("Рис. 3.1.4", "SQL-запит створення таблиці users", "Розділ 3.1", "Код DDL у src/database/db_manager.py"),
    ("Рис. 3.2.1", "Реалізація сольового хешування паролів", "Розділ 3.2", "Метод create_user() у db_manager.py"),
    ("Рис. 3.2.2", "Функція верифікації облікових даних", "Розділ 3.2", "Метод verify_user() у db_manager.py"),
    ("Рис. 3.3.1", "Алгоритм детекції кутів та Perspective Warp", "Розділ 3.3", "Конвеєр OpenCV у image_preprocessor.py"),
    ("Рис. 3.3.2", "Сегментація зон чека моделлю YOLO", "Розділ 3.3", "Модуль детекції yolo_detector.py"),
    ("Рис. 3.3.3", "Оптичне розпізнавання тексту EasyOCR", "Розділ 3.3", "Модуль OCR у ocr_engine.py"),
    ("Рис. 3.6.1", "Ендпоінт Flask прийому фото зі смартфона", "Розділ 3.6", "Ендпоінт /api/process_receipt у server.py"),
    ("Рис. 3.6.2", "REST API методи синхронізації історії", "Розділ 3.6", "Ендпоінти /api/receipts та /api/stats"),
    ("Рис. 5.1.1", "Вікно реєстрації нового користувача", "Розділ 5.1", "Десктоп: AuthOverlay -> вкладка «Реєстрація»"),
    ("Рис. 5.1.2", "Вікно авторизації зареєстрованого користувача", "Розділ 5.1", "Десктоп: AuthOverlay -> вкладка «Вхід»"),
    ("Рис. 5.2.1", "Головне вікно десктопу (початковий стан)", "Розділ 5.2", "Десктоп: Вкладка 1 «Сканер чеків» без фото"),
    ("Рис. 5.2.2", "Результат розпізнавання чека «Сільпо»", "Розділ 5.2", "Десктоп: Розпізнаний чек із контурами й даними"),
    ("Рис. 5.3.1", "Інтерактивна панель фінансової аналітики", "Розділ 5.3", "Десктоп: Вкладка 2 «Аналітика та звіти»"),
    ("Рис. 5.4.1", "Журнал збережених чеків з фільтрами та експортом", "Розділ 5.4", "Десктоп: Вкладка 3 «Історія чеків»"),
    ("Рис. 5.4.2", "Модальне вікно керування акаунтом AccountDialog", "Розділ 5.4", "Десктоп: Клік на кнопку акаунта вгорі праворуч"),
    ("Рис. 5.5.1", "Головний екран мобільної версії для смартфона", "Розділ 5.5", "Смартфон: Браузер -> Вкладка «Сканер»"),
    ("Рис. 5.5.2", "Мобільна аналітична панель на смартфоні", "Розділ 5.5", "Смартфон: Браузер -> Вкладка «Аналітика»"),
    ("Рис. 5.5.3", "Перегляд журналу чеків / форма на смартфоні", "Розділ 5.5", "Смартфон: Вкладка «Історія» або ручний ввід"),
    ("Рис. 5.5.4", "Модальне вікно авторизації в мобільній версії", "Розділ 5.5", "Смартфон: Клік на профіль / вихід з акаунта")
]

for row_idx, data in enumerate(fig_summary_data):
    row_cells = table.add_row().cells
    bg_color = "F8FAFC" if row_idx % 2 == 0 else "FFFFFF"
    for c_idx, val in enumerate(data):
        row_cells[c_idx].width = col_widths[c_idx]
        tcPr = row_cells[c_idx]._tc.get_or_add_tcPr()
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_color}"/>')
        tcPr.append(shd)
        p = row_cells[c_idx].paragraphs[0]
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        if c_idx == 0:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            set_run_font(r, size=9.5, bold=True, color=RGBColor(5, 150, 105))
        elif c_idx == 2:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            set_run_font(r, size=9.5, color=RGBColor(100, 116, 139))
        else:
            r = p.add_run(val)
            set_run_font(r, size=9.5, color=RGBColor(30, 41, 59))

p_sp2 = doc.add_paragraph()

# 3. Detailed Step-by-Step Cards for SECTION 5 (UI Screenshots)
add_header("3. Детальні картки: як зробити кожен екранний скріншот (Розділ 5)", level=1)
p_s5_intro = doc.add_paragraph()
r_s5_i = p_s5_intro.add_run(
    "У цьому розділі наведено покрокові інструкції саме для тих скріншотів користувацького інтерфейсу, "
    "які ви бачите при роботі з програмою на комп'ютері та телефоні."
)
set_run_font(r_s5_i, size=10.5, italic=True, color=RGBColor(71, 85, 105))

# Card 5.1.1
add_card_box(
    "Рис. 5.1.1. Вікно реєстрації нового користувача в системі",
    [
        "• Де робити: Десктопний додаток на ПК.",
        "• Як відкрити: Запустіть програму python -m src.main. Якщо ви вже авторизовані — натисніть у правому верхньому кутку на кнопку акаунта -> «Вийти з акаунта». Вікно розмиється і з'явиться картка авторизації. Натисніть верхній перемикач «Реєстрація».",
        "• Що має бути видно: Поля «Логін», «Email (необов'язково)», «Пароль», «Повтор пароля» та смарагдова кнопка «Створити акаунт».",
        "• Куди вставляти у звіті: Розділ 5.1 (сторінка з підписом Рис. 5.1.1, виділена жовтим маркером 🟡)."
    ],
    highlight_badge="ДЕ ЗРОБИТИ: ПК | ВХІД"
)

# Card 5.1.2
add_card_box(
    "Рис. 5.1.2. Вікно авторизації зареєстрованого користувача",
    [
        "• Де робити: Десктопний додаток на ПК.",
        "• Як відкрити: На тому ж оверлеї авторизації перемкніть вкладку на «Вхід».",
        "• Що має бути видно: Поля «Логін», «Пароль» та смарагдова кнопка «Увійти в акаунт» на стильному розмитому тлі головного вікна.",
        "• Куди вставляти у звіті: Розділ 5.1 (прямо над підписом Рис. 5.1.2)."
    ],
    highlight_badge="ДЕ ЗРОБИТИ: ПК | ВХІД"
)

# Card 5.2.1
add_card_box(
    "Рис. 5.2.1. Головне вікно десктопного застосунку (початковий стан)",
    [
        "• Де робити: Десктопний додаток на ПК.",
        "• Як відкрити: Увійдіть у свій акаунт. Відкриється перша вкладка «Сканер чеків». Не завантажуйте фото.",
        "• Що має бути видно: Вгорі три вкладки («Сканер чеків», «Аналітика та звіти», «Історія чеків»), праворуч кнопка-іконка місяця 🌙 та кнопка вашого імені. Ліворуч область завантаження чека, праворуч захисна картка «Чек ще не завантажено...» (поля форми заблоковані).",
        "• Куди вставляти у звіті: Розділ 5.2 (прямо над підписом Рис. 5.2.1)."
    ],
    highlight_badge="ДЕ ЗРОБИТИ: ПК | СКАНЕР"
)

# Card 5.2.2
add_card_box(
    "Рис. 5.2.2. Результат сегментації та оптичного розпізнавання чека «Сільпо»",
    [
        "• Де робити: Десктопний додаток на ПК.",
        "• Як відкрити: На вкладці «Сканер чеків» натисніть «Завантажити чек» та оберіть зразок чека (наприклад, data/sample_receipts/silpo.jpg) або будь-яке фото чека з телефону. Дочекайтеся завершення нейромережевої обробки.",
        "• Що має бути видно: Ліворуч відображається вирівняний чек із кольоровими рамками розпізнаних зон (YOLO), а праворуч — автоматично заповнена форма (Магазин: «Сільпо», Категорія: «Продукти харчування», Дата, Час) та заповнена таблиця куплених товарів із цінами та сумою.",
        "• Куди вставляти у звіті: Розділ 5.2 (прямо над підписом Рис. 5.2.2)."
    ],
    highlight_badge="ДЕ ЗРОБИТИ: ПК | СКАНЕР З ЧЕКОМ"
)

# Card 5.3.1
add_card_box(
    "Рис. 5.3.1. Інтерактивна панель фінансової аналітики десктопної версії",
    [
        "• Де робити: Десктопний додаток на ПК.",
        "• Як відкрити: Перейдіть на другу вкладку зверху — «Аналітика та звіти».",
        "• Що має бути видно: Три KPI-картки вгорі («Всього витрат», «Кількість чеків», «Середній чек»), ліворуч красива кільцева діаграма Donut Chart зі структурою витрат за категоріями у смарагдово-графітових тонах, праворуч графік витрат за днями та блок топ-товарів.",
        "• Куди вставляти у звіті: Розділ 5.3 (прямо над підписом Рис. 5.3.1)."
    ],
    highlight_badge="ДЕ ЗРОБИТИ: ПК | АНАЛІТИКА"
)

# Card 5.4.1
add_card_box(
    "Рис. 5.4.1. Журнал збережених чеків з фільтрацією та експортом",
    [
        "• Де робити: Десктопний додаток на ПК.",
        "• Як відкрити: Перейдіть на третю вкладку зверху — «Історія чеків».",
        "• Що має бути видно: Повноцінна таблиця зі списком збережених чеків (Дата, Магазин, Категорія, Сума), верхній фільтр за категорією/датами, кнопка видалення та зелені кнопки «Експорт в Excel (.xlsx)» і «Експорт в CSV».",
        "• Куди вставляти у звіті: Розділ 5.4 (прямо над підписом Рис. 5.4.1)."
    ],
    highlight_badge="ДЕ ЗРОБИТИ: ПК | ІСТОРІЯ"
)

# Card 5.4.2
add_card_box(
    "Рис. 5.4.2. Консолідоване модальне вікно керування обліковим записом (AccountDialog)",
    [
        "• Де робити: Десктопний додаток на ПК.",
        "• Як відкрити: Перебуваючи на будь-якій вкладці, натисніть у правому верхньому кутку на кнопку з вашим іменем (наприклад, [ 👤 test ]). Відкриється стильне безрамкове модальне вікно із трьома вкладками.",
        "• Що має бути видно: Заголовок «Керування обліковим записом», аватар та логін користувача, вкладки «Редагування» (з полями імені, email та зміни пароля), «Зміна акаунта», «Новий акаунт» та червона кнопка «Вийти з акаунта» знизу ліворуч.",
        "• Куди вставляти у звіті: Розділ 5.4 (прямо над підписом Рис. 5.4.2)."
    ],
    highlight_badge="ДЕ ЗРОБИТИ: ПК | АКАУНТ"
)

# Card 5.5.1
add_card_box(
    "Рис. 5.5.1. Головний екран мобільної версії для смартфона: швидке фото чека",
    [
        "• Де робити: На смартфоні (iPhone або Android у браузері Safari/Chrome).",
        "• Як відкрити: Переконайтеся, що на ПК запущено сервер. Відкрийте на телефоні IP-адресу комп'ютера (наприклад, http://192.168.0.151:5000). За замовчуванням відкрита нижня вкладка «Сканер».",
        "• Що має бути видно: Стильний мобільний інтерфейс: шапка «ReceiptScanner AI МОБІЛЬНИЙ СКАНЕР» з іконкою місяця та акаунта, кнопки «Зробити фото» та «З галереї», картка «Чек ще не завантажено...» та нижній плаваючий док навігації («Сканер», «Аналітика», «Історія»).",
        "• Куди вставляти у звіті: Розділ 5.5 (прямо над підписом Рис. 5.5.1)."
    ],
    highlight_badge="ДЕ ЗРОБИТИ: ТЕЛЕФОН | СКАНЕР"
)

# Card 5.5.2
add_card_box(
    "Рис. 5.5.2. Мобільна аналітична панель та діаграми витрат на смартфоні",
    [
        "• Де робити: На смартфоні.",
        "• Як відкрити: У мобільному браузері на нижній навігаційній панелі натисніть центральну іконку «Аналітика».",
        "• Що має бути видно: Мобільні картки витрат («Всього витрат», «Кількість чеків», «Середній чек»), адаптивна кругова діаграма категорій Chart.js та стовпчаста динаміка витрат.",
        "• Куди вставляти у звіті: Розділ 5.5 (прямо над підписом Рис. 5.5.2)."
    ],
    highlight_badge="ДЕ ЗРОБИТИ: ТЕЛЕФОН | АНАЛІТИКА"
)

# Card 5.5.3
add_card_box(
    "Рис. 5.5.3. Перегляд журналу чеків на екрані смартфона",
    [
        "• Де робити: На смартфоні.",
        "• Як відкрити: На нижній панелі натисніть «Історія» (список збережених чеків) АБО на вкладці «Сканер» перемкніть верхній тумблер на «Ручне введення» (де відкривається форма введення магазину, категорії та таблиця товарних позицій).",
        "• Що має бути видно: Адаптивний журнал чеків з бейджами категорій та сумами, або охайна форма товарних позицій чека.",
        "• Куди вставляти у звіті: Розділ 5.5 (прямо над підписом Рис. 5.5.3)."
    ],
    highlight_badge="ДЕ ЗРОБИТИ: ТЕЛЕФОН | ІСТОРІЯ"
)

# Card 5.5.4
add_card_box(
    "Рис. 5.5.4. Модальне вікно авторизації в мобільній версії",
    [
        "• Де робити: На смартфоні.",
        "• Як відкрити: На смартфоні натисніть у правому верхньому кутку на кнопку профілю або натисніть «Вийти» — відкриється красиве модальне вікно авторизації на затемненому склі.",
        "• Що має бути видно: Модальне вікно з вкладками «Вхід» та «Реєстрація», полями вводу логіна, пароля та смарагдовою кнопкою «Увійти в акаунт».",
        "• Куди вставляти у звіті: Розділ 5.5 (прямо над підписом Рис. 5.5.4)."
    ],
    highlight_badge="ДЕ ЗРОБИТИ: ТЕЛЕФОН | ВХІД"
)

# 4. Section 3 Technical Figures Guide
add_header("4. Технічні схеми та вихідні коди (Розділ 3)", level=1)
p_s3_intro = doc.add_paragraph()
r_s3_i = p_s3_intro.add_run(
    "Рисунки 3.1.1 — 3.6.2 не є скріншотами графічного інтерфейсу — це діаграми бази даних, "
    "фрагменти SQL-запитів та ключові алгоритми комп'ютерного зору. Вони вже згенеровані, "
    "ідеально оформлені у документі та відповідають коду проєкту."
)
set_run_font(r_s3_i, size=10.5, italic=True, color=RGBColor(71, 85, 105))

s3_cards = [
    ("Рис. 3.1.1", "Структура реляційної бази даних у SQLite", "Схема таблиць users, receipts, receipt_items зі зв'язками FOREIGN KEY user_id. Знаходиться в data/receipts.db."),
    ("Рис. 3.1.2 — 3.1.4", "SQL DDL запити створення таблиць", "Фрагменти коду створення таблиць CREATE TABLE у файлі src/database/db_manager.py."),
    ("Рис. 3.2.1 — 3.2.2", "Алгоритми сольового хешування SHA-256", "Реалізація методів реєстрації та верифікації хешів у src/database/db_manager.py."),
    ("Рис. 3.3.1 — 3.3.3", "Конвеєр комп'ютерного зору (OpenCV, YOLO, EasyOCR)", "Фрагменти алгоритмів Perspective Warp (src/ocr/image_preprocessor.py), детекції зон (src/ocr/yolo_detector.py) та зчитування тексту (src/ocr/ocr_engine.py)."),
    ("Рис. 3.6.1 — 3.6.2", "Бекенд Flask та REST API мобільного асистента", "Фрагменти ендпоінтів /api/process_receipt, /api/receipts та /api/stats у файлі src/web/server.py.")
]

for num, title, desc in s3_cards:
    add_card_box(
        f"{num}. {title}",
        [
            f"• Що зображено: {desc}",
            f"• Де знаходиться у коді: Модулі бази даних, OCR або веб-сервера.",
            f"• Статус у звіті: Уже повністю готово та оформлено!"
        ],
        highlight_badge="ТЕХНІЧНА СХЕМА"
    )

# Save the instruction document
out_path_kuzmina = r'd:\навчання\5 семестр\Курсова робота\Кузьміна\ІНСТРУКЦІЯ_СКРІНШОТИ_КУРСОВА.docx'
out_path_project = r'd:\навчання\5 семестр\Курсова робота\Project\ІНСТРУКЦІЯ_СКРІНШОТИ_КУРСОВА.docx'

doc.save(out_path_kuzmina)
print("Saved instructions doc to:", out_path_kuzmina)

shutil.copy2(out_path_kuzmina, out_path_project)
print("Saved instructions doc to mirror:", out_path_project)

