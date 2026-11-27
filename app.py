import os
from datetime import datetime
from zoneinfo import ZoneInfo
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-key-change-me")

db_url = os.environ.get("DATABASE_URL", "sqlite:///qimen_journal_v2.db")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

TEXTS = {
    "en": {
        "title": "Qi Men Master's Journal",
        "journal": "Journal",
        "chart": "Chart Workspace",
        "new_entry": "New Journal Entry",
        "save": "Save Entry",
        "ws_heading": "Ba Zi & Qi Men Chart",
        "dt_label": "Date & Time (Press Enter)",
        "loc_label": "Location → Time Zone",
        "tz_label": "IANA Time Zone",
        "calculate": "Calculate",
        "png": "PNG",
        "page_pdf": "Page from Journal (PDF)",
        "structure": "Structure",
        "main_star": "Main Star",
        "main_door": "Main Door",
        "tz_short": "TZ",
        "heaven_plate": "Heaven (天盤)",
        "earth_plate": "Earth (地盤)",
        "star_lbl": "Star",
        "door_lbl": "Door",
        "deity_lbl": "Deity",
        "growth_title": "Twelve Stages of Growth (十二長生)",
        "growth_toggle": "Show & include in printable journal page",
        "person_lbl": "Person Name",
        "cat_drop_lbl": "Category (Dropdown)",
        "cat_custom_lbl": "Add / Custom Category (Free Text)",
        "title_lbl": "Title",
        "question_lbl": "Question",
        "interp_lbl": "Interpretation",
        "pdf_sheet_title": "Page from the Journal — Printable Master Sheet",
        "print_pdf": "Print / Save as PDF",
        "close": "Close",
        "page_1": "Page I · Question & Analysis",
        "page_2": "Page II · Pillars, Chart & Reference",
    },
    "ru": {
        "title": "Журнал Мастера Ци Мэнь",
        "journal": "Журнал",
        "chart": "Построение Расклада",
        "new_entry": "Новая запись",
        "save": "Сохранить",
        "ws_heading": "Столпы Ба Цзы и Карта Ци Мэнь",
        "dt_label": "Дата и время (нажмите Enter)",
        "loc_label": "Локация → Часовой пояс",
        "tz_label": "Часовой пояс IANA",
        "calculate": "Рассчитать",
        "png": "PNG",
        "page_pdf": "Страница журнала (PDF)",
        "structure": "Расклад",
        "main_star": "Главная звезда",
        "main_door": "Главная дверь",
        "tz_short": "Пояс",
        "heaven_plate": "Небесная тарелка (天盤)",
        "earth_plate": "Земная тарелка (地盤)",
        "star_lbl": "Звезда",
        "door_lbl": "Дверь",
        "deity_lbl": "Дух",
        "growth_title": "Двенадцать фаз роста (十二長生)",
        "growth_toggle": "Показывать и включать в печатную страницу",
        "person_lbl": "Имя",
        "cat_drop_lbl": "Категория (список)",
        "cat_custom_lbl": "Добавить свою категорию",
        "title_lbl": "Заголовок",
        "question_lbl": "Вопрос",
        "interp_lbl": "Толкование",
        "pdf_sheet_title": "Страница журнала — печатный лист мастера",
        "print_pdf": "Печать / Сохранить в PDF",
        "close": "Закрыть",
        "page_1": "Страница I · Вопрос и разбор",
        "page_2": "Страница II · Столпы, карта и справка",
    },
    "jp": {
        "title": "奇門遁甲 鑑定日誌",
        "journal": "鑑定日誌",
        "chart": "作盤ワークスペース",
        "new_entry": "新規記録",
        "save": "保存する",
        "ws_heading": "四柱推命・奇門遁甲 作盤",
        "dt_label": "日時（Enterで計算）",
        "loc_label": "場所 → タイムゾーン",
        "tz_label": "IANA タイムゾーン",
        "calculate": "作盤計算",
        "png": "PNG",
        "page_pdf": "鑑定日誌ページ（PDF）",
        "structure": "局数",
        "main_star": "主星",
        "main_door": "主門",
        "tz_short": "TZ",
        "heaven_plate": "天盤",
        "earth_plate": "地盤",
        "star_lbl": "星",
        "door_lbl": "門",
        "deity_lbl": "八神",
        "growth_title": "十二運・十二長生（十二長生）",
        "growth_toggle": "画面表示と印刷用ページに含める",
        "person_lbl": "対象者名",
        "cat_drop_lbl": "カテゴリ（選択）",
        "cat_custom_lbl": "カスタムカテゴリ（自由入力）",
        "title_lbl": "件名・タイトル",
        "question_lbl": "質問内容",
        "interp_lbl": "鑑定・解釈メモ",
        "pdf_sheet_title": "鑑定日誌ページ — 印刷・PDFプレビュー",
        "print_pdf": "印刷 / PDF保存",
        "close": "閉じる",
        "page_1": "第1頁 · 質問と鑑定記録",
        "page_2": "第2頁 · 四柱・盤面・参考表",
    },
}

CATEGORIES = [
    "Business",
    "Job",
    "Study",
    "Relationship",
    "Family",
    "Car",
    "Contract",
    "Choice",
    "Bank",
    "Loan",
    "Investments",
    "Court",
    "Health",
    "Other",
]

LOCATION_TIMEZONES = [
    {"label": "Tokyo, Japan (Toshima)", "location": "Toshima, Tokyo", "tz": "Asia/Tokyo"},
    {"label": "Osaka / Kyoto, Japan", "location": "Osaka, Japan", "tz": "Asia/Tokyo"},
    {"label": "Sapporo, Japan", "location": "Sapporo, Japan", "tz": "Asia/Tokyo"},
    {"label": "Seoul, South Korea", "location": "Seoul, South Korea", "tz": "Asia/Seoul"},
    {"label": "Shanghai, China", "location": "Shanghai, China", "tz": "Asia/Shanghai"},
    {"label": "Beijing, China", "location": "Beijing, China", "tz": "Asia/Shanghai"},
    {"label": "Hong Kong", "location": "Hong Kong", "tz": "Asia/Hong_Kong"},
    {"label": "Taipei, Taiwan", "location": "Taipei, Taiwan", "tz": "Asia/Taipei"},
    {"label": "Singapore", "location": "Singapore", "tz": "Asia/Singapore"},
    {"label": "Kuala Lumpur, Malaysia", "location": "Kuala Lumpur, Malaysia", "tz": "Asia/Kuala_Lumpur"},
    {"label": "Bangkok, Thailand", "location": "Bangkok, Thailand", "tz": "Asia/Bangkok"},
    {"label": "Ho Chi Minh City, Vietnam", "location": "Ho Chi Minh City, Vietnam", "tz": "Asia/Ho_Chi_Minh"},
    {"label": "Jakarta, Indonesia", "location": "Jakarta, Indonesia", "tz": "Asia/Jakarta"},
    {"label": "Manila, Philippines", "location": "Manila, Philippines", "tz": "Asia/Manila"},
    {"label": "Dubai, UAE", "location": "Dubai, UAE", "tz": "Asia/Dubai"},
    {"label": "London, UK", "location": "London, UK", "tz": "Europe/London"},
    {"label": "Paris, France", "location": "Paris, France", "tz": "Europe/Paris"},
    {"label": "Berlin, Germany", "location": "Berlin, Germany", "tz": "Europe/Berlin"},
    {"label": "Zurich, Switzerland", "location": "Zurich, Switzerland", "tz": "Europe/Zurich"},
    {"label": "Rome / Milan, Italy", "location": "Milan, Italy", "tz": "Europe/Rome"},
    {"label": "Moscow, Russia", "location": "Moscow, Russia", "tz": "Europe/Moscow"},
    {"label": "New York, USA", "location": "New York, USA", "tz": "America/New_York"},
    {"label": "Toronto, Canada", "location": "Toronto, Canada", "tz": "America/Toronto"},
    {"label": "Chicago, USA", "location": "Chicago, USA", "tz": "America/Chicago"},
    {"label": "Los Angeles, USA", "location": "Los Angeles, USA", "tz": "America/Los_Angeles"},
    {"label": "Honolulu, USA", "location": "Honolulu, USA", "tz": "Pacific/Honolulu"},
    {"label": "Sydney, Australia", "location": "Sydney, Australia", "tz": "Australia/Sydney"},
]

STEMS = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
BRANCHES = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

JIAZI_60 = [f"{STEMS[i % 10]}{BRANCHES[i % 12]}" for i in range(60)]

GROWTH_STAGES = [
    {"cn": "長生", "en": "Birth / Growth", "phase": "Rising", "meaning": "Fresh vitality, new beginnings, steady support."},
    {"cn": "沐浴", "en": "Bath / Nurture", "phase": "Rising", "meaning": "Fluidity, attraction, exposure, adaptability."},
    {"cn": "冠帶", "en": "Capping / Attire", "phase": "Rising", "meaning": "Preparation, structuring, stepping into responsibility."},
    {"cn": "臨官", "en": "Officialdom", "phase": "Peak", "meaning": "Strong authority, competence, practical momentum."},
    {"cn": "帝旺", "en": "Emperor / Peak", "phase": "Peak", "meaning": "Maximum strength and visibility; watch excess or rigidity."},
    {"cn": "衰", "en": "Decline", "phase": "Waning", "meaning": "Gradual tapering of peak force; consolidate rather than overextend."},
    {"cn": "病", "en": "Sickness / Strain", "phase": "Waning", "meaning": "Friction, bottleneck, or vulnerability needing adjustment."},
    {"cn": "死", "en": "Termination", "phase": "Waning", "meaning": "Stalled flow or closure of a cycle; release attachment."},
    {"cn": "墓", "en": "Tomb / Storage", "phase": "Dormant", "meaning": "Contained, hidden, or archived energy; waiting to emerge."},
    {"cn": "絕", "en": "Severance / Void", "phase": "Dormant", "meaning": "Sharp break or quiet reset before a new cycle starts."},
    {"cn": "胎", "en": "Embryo / Conception", "phase": "Seed", "meaning": "Early germinating idea or latent potential forming quietly."},
    {"cn": "養", "en": "Nourishment", "phase": "Seed", "meaning": "Gentle incubation, recovery, and quiet cultivation."},
]

STARS = [
    {"cn": "天蓬", "en": "Hero"},
    {"cn": "天芮", "en": "Imp"},
    {"cn": "天沖", "en": "Grass"},
    {"cn": "天輔", "en": "Ambush"},
    {"cn": "天禽", "en": "Grain"},
    {"cn": "天心", "en": "Heart"},
    {"cn": "天柱", "en": "Pillar"},
    {"cn": "天任", "en": "Ren"},
    {"cn": "天英", "en": "Ying"},
]

GATES = [
    {"cn": "休門", "en": "Rest Door"},
    {"cn": "生門", "en": "Life Door"},
    {"cn": "傷門", "en": "Harm Door"},
    {"cn": "杜門", "en": "Delusion Door"},
    {"cn": "景門", "en": "Scenery Door"},
    {"cn": "死門", "en": "Death Door"},
    {"cn": "驚門", "en": "Fear Door"},
    {"cn": "開門", "en": "Open Door"},
]

GODS = [
    {"cn": "直符", "en": "Chief"},
    {"cn": "騰蛇", "en": "Serpent"},
    {"cn": "太陰", "en": "Moon"},
    {"cn": "六合", "en": "Harmony"},
    {"cn": "勾陳", "en": "Hook"},
    {"cn": "朱雀", "en": "Sparrow"},
    {"cn": "九地", "en": "Earth"},
    {"cn": "九天", "en": "Heaven"},
]

PALACE_NAMES = {
    4: "Xun (SE)",
    9: "Li (S)",
    2: "Kun (SW)",
    3: "Zhen (E)",
    5: "Center",
    7: "Dui (W)",
    8: "Gen (NE)",
    1: "Kan (N)",
    6: "Qian (NW)",
}
ALLOWED_STATUSES = {"draft", "in_progress", "awaiting_outcome", "reviewed"}

SOLAR_MONTH_BRANCH_BY_MONTH = {
    1: "丑",
    2: "寅",
    3: "卯",
    4: "辰",
    5: "巳",
    6: "午",
    7: "未",
    8: "申",
    9: "酉",
    10: "戌",
    11: "亥",
    12: "子",
}


class JournalEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    person_name = db.Column(db.String(100), default="Me")
    category = db.Column(db.String(100), default="Other")
    title = db.Column(db.String(200), nullable=False)
    question = db.Column(db.Text, nullable=False)
    interpretation = db.Column(db.Text, default="")
    status = db.Column(db.String(40), default="in_progress")
    chart_dt = db.Column(db.String(40), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


def resolve_category(raw_category, custom_category):
    custom = (custom_category or "").strip()
    if custom:
        return custom
    cat = (raw_category or "Other").strip()
    return cat or "Other"


def get_jiazi_cycle_number(stem_idx, branch_idx):
    for n in range(1, 61):
        if (n - 1) % 10 == stem_idx and (n - 1) % 12 == branch_idx:
            return n
    return 1


def build_chart(dt_str, tz_name="Asia/Tokyo", location_name=""):
    try:
        tz = ZoneInfo(tz_name)
    except Exception:
        tz_name = "Asia/Tokyo"
        tz = ZoneInfo(tz_name)

    try:
        naive_dt = datetime.fromisoformat(dt_str)
    except ValueError:
        naive_dt = datetime.now()

    aware_dt = naive_dt.replace(tzinfo=tz)
    utc_offset = aware_dt.strftime("%z")
    formatted_offset = f"{utc_offset[:3]}:{utc_offset[3:]}" if len(utc_offset) == 5 else "+09:00"

    effective_year = (
        aware_dt.year - 1
        if (aware_dt.month == 1 or (aware_dt.month == 2 and aware_dt.day < 4))
        else aware_dt.year
    )
    year_stem_idx = (effective_year - 4) % 10
    year_branch_idx = (effective_year - 4) % 12
    year_gz = f"{STEMS[year_stem_idx]}{BRANCHES[year_branch_idx]}"

    month_branch_char = SOLAR_MONTH_BRANCH_BY_MONTH[aware_dt.month]
    month_branch_idx = BRANCHES.index(month_branch_char)
    month_stem_idx = ((year_stem_idx % 5) * 2 + ((month_branch_idx - 2) % 12) + 2) % 10
    month_gz = f"{STEMS[month_stem_idx]}{month_branch_char}"

    days_diff = (aware_dt.date() - datetime(1900, 1, 1).date()).days
    day_stem_idx = days_diff % 10
    day_branch_idx = (days_diff + 10) % 12
    day_gz = f"{STEMS[day_stem_idx]}{BRANCHES[day_branch_idx]}"

    hour_branch_idx = ((aware_dt.hour + 1) // 2) % 12
    hour_stem_idx = ((day_stem_idx % 5) * 2 + hour_branch_idx) % 10
    hour_gz = f"{STEMS[hour_stem_idx]}{BRANCHES[hour_branch_idx]}"

    jiazi_num = get_jiazi_cycle_number(hour_stem_idx, hour_branch_idx)
    is_yang = 5 <= aware_dt.month <= 10 or (aware_dt.month == 11 and aware_dt.day < 22)
    ju_num = ((aware_dt.day + aware_dt.month) % 9) + 1
    earth_stems = ["戊", "己", "庚", "辛", "壬", "癸", "丁", "丙", "乙"]

    period_star = STARS[(ju_num - 1) % 9]
    period_door = GATES[(ju_num - 1) % 8]

    palaces = {}
    for p_num in range(1, 10):
        idx = (p_num - 1) % 9
        earth_stem = earth_stems[idx]
        heaven_stem = earth_stems[(idx + ju_num) % 9]
        star_obj = STARS[(idx + ju_num) % 9]
        door_obj = GATES[idx % 8] if p_num != 5 else {"cn": "—", "en": "Center"}
        god_obj = GODS[(idx + ju_num) % 8] if p_num != 5 else {"cn": "—", "en": "Center"}

        palaces[p_num] = {
            "palace_num": p_num,
            "name": PALACE_NAMES[p_num],
            "heaven_stem": heaven_stem,
            "earth_stem": earth_stem,
            "star": star_obj["cn"],
            "star_en": star_obj["en"],
            "gate": door_obj["cn"],
            "gate_en": door_obj["en"],
            "god": god_obj["cn"],
            "god_en": god_obj["en"],
        }

    return {
        "dt_str": aware_dt.strftime("%Y-%m-%dT%H:%M"),
        "timezone": tz_name,
        "utc_offset": formatted_offset,
        "location": location_name,
        "ju_structure": f"{'Yang' if is_yang else 'Yin'} Ju #{ju_num}",
        "jiazi_cycle": f"#{jiazi_num}/60 ({hour_gz})",
        "period_main_star": f"{period_star['cn']} ({period_star['en']})",
        "period_main_door": f"{period_door['cn']} ({period_door['en']})",
        "bazi": {
            "year": {"label": "年柱", "sub": "Year", "stem": STEMS[year_stem_idx], "branch": BRANCHES[year_branch_idx], "gz": year_gz},
            "month": {"label": "月柱", "sub": "Month", "stem": STEMS[month_stem_idx], "branch": BRANCHES[month_branch_idx], "gz": month_gz},
            "day": {"label": "日柱", "sub": "Day", "stem": STEMS[day_stem_idx], "branch": BRANCHES[day_branch_idx], "gz": day_gz},
            "hour": {"label": "時柱", "sub": "Hour", "stem": STEMS[hour_stem_idx], "branch": BRANCHES[hour_branch_idx], "gz": hour_gz},
        },
        "pillars": {
            "year_cn": "年柱",
            "year": year_gz,
            "month_cn": "月柱",
            "month": month_gz,
            "day_cn": "日柱",
            "day": day_gz,
            "hour_cn": "時柱",
            "hour": hour_gz,
        },
        "palaces": palaces,
    }


@app.context_processor
def inject_lang():
    lang = request.args.get("lang", "en")
    if lang not in TEXTS:
        lang = "en"
    t = TEXTS[lang]
    return {
        "lang": lang,
        "t": lambda key: t.get(key, key),
        "categories": CATEGORIES,
        "location_timezones": LOCATION_TIMEZONES,
        "growth_stages": GROWTH_STAGES,
        "jiazi_60": JIAZI_60,
    }


@app.route("/", methods=["GET", "POST"])
def index():
    lang = request.args.get("lang", "en")
    if lang not in TEXTS:
        lang = "en"

    if request.method == "POST":
        category = resolve_category(
            request.form.get("category"),
            request.form.get("custom_category"),
        )
        entry = JournalEntry(
            person_name=(request.form.get("person_name") or "Me").strip() or "Me",
            category=category,
            title=request.form.get("title", "").strip(),
            question=request.form.get("question", "").strip(),
            interpretation=request.form.get("interpretation", "").strip(),
            status=request.form.get("status", "in_progress").strip(),
            chart_dt=request.form.get("chart_dt", "").strip(),
        )
        if entry.status not in ALLOWED_STATUSES:
            entry.status = "in_progress"
        if entry.title and entry.question:
            db.session.add(entry)
            db.session.commit()
        return redirect(url_for("index", lang=lang))

    q = (request.args.get("q") or "").strip()
    status_filter = (request.args.get("status") or "").strip()
    person_filter = (request.args.get("person") or "").strip()
    category_filter = (request.args.get("category") or "").strip()

    query = JournalEntry.query
    if status_filter in ALLOWED_STATUSES:
        query = query.filter(JournalEntry.status == status_filter)
    if person_filter:
        query = query.filter(JournalEntry.person_name.ilike(f"%{person_filter}%"))
    if category_filter:
        query = query.filter(JournalEntry.category == category_filter)
    if q:
        like_q = f"%{q}%"
        query = query.filter(
            db.or_(
                JournalEntry.title.ilike(like_q),
                JournalEntry.question.ilike(like_q),
                JournalEntry.interpretation.ilike(like_q),
                JournalEntry.person_name.ilike(like_q),
                JournalEntry.category.ilike(like_q),
            )
        )

    entries = query.order_by(JournalEntry.created_at.desc()).all()
    people = [
        row[0]
        for row in db.session.query(JournalEntry.person_name)
        .distinct()
        .order_by(JournalEntry.person_name.asc())
        .all()
        if row[0]
    ]
    used_categories = sorted(
        list(
            set(
                CATEGORIES
                + [
                    row[0]
                    for row in db.session.query(JournalEntry.category).distinct().all()
                    if row[0]
                ]
            )
        )
    )

    return render_template(
        "index.html",
        entries=entries,
        people=people,
        used_categories=used_categories,
        q=q,
        status_filter=status_filter,
        person_filter=person_filter,
        category_filter=category_filter,
    )


@app.route("/names/delete", methods=["POST"])
def delete_person_name():
    lang = request.args.get("lang", "en")
    if lang not in TEXTS:
        lang = "en"

    target_name = (request.form.get("person_name") or "").strip()
    mode = (request.form.get("mode") or "rename").strip()

    if target_name:
        matching = JournalEntry.query.filter(JournalEntry.person_name == target_name).all()
        if mode == "delete_entries":
            for item in matching:
                db.session.delete(item)
        else:
            for item in matching:
                item.person_name = "Me"
        db.session.commit()

    return redirect(url_for("index", lang=lang))


@app.route("/entry/<int:entry_id>/edit", methods=["GET", "POST"])
def edit_entry(entry_id):
    lang = request.args.get("lang", "en")
    if lang not in TEXTS:
        lang = "en"

    entry = JournalEntry.query.get_or_404(entry_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        question = request.form.get("question", "").strip()
        person_name = (request.form.get("person_name") or "Me").strip() or "Me"
        category = resolve_category(
            request.form.get("category"),
            request.form.get("custom_category"),
        )
        interpretation = request.form.get("interpretation", "").strip()
        status = request.form.get("status", entry.status).strip()
        chart_dt = request.form.get("chart_dt", "").strip()

        if status not in ALLOWED_STATUSES:
            status = entry.status

        if title and question:
            entry.person_name = person_name
            entry.category = category
            entry.title = title
            entry.question = question
            entry.interpretation = interpretation
            entry.status = status
            entry.chart_dt = chart_dt
            db.session.commit()

        return redirect(url_for("index", lang=lang))

    return render_template("edit_entry.html", entry=entry)


@app.route("/entry/<int:entry_id>/status", methods=["POST"])
def update_entry_status(entry_id):
    lang = request.args.get("lang", "en")
    if lang not in TEXTS:
        lang = "en"

    entry = JournalEntry.query.get_or_404(entry_id)
    new_status = (request.form.get("status") or "").strip()

    if new_status in ALLOWED_STATUSES:
        entry.status = new_status
        db.session.commit()

    return redirect(url_for("index", lang=lang))


@app.route("/entry/<int:entry_id>/delete", methods=["POST"])
def delete_entry(entry_id):
    lang = request.args.get("lang", "en")
    if lang not in TEXTS:
        lang = "en"

    entry = JournalEntry.query.get_or_404(entry_id)
    db.session.delete(entry)
    db.session.commit()

    return redirect(url_for("index", lang=lang))


@app.route("/chart")
def chart_workspace():
    dt_str = request.args.get("dt") or datetime.now().strftime("%Y-%m-%dT%H:%M")
    tz = request.args.get("tz", "Asia/Tokyo")
    location = request.args.get("location", "Toshima, Tokyo").strip()
    entry_id = request.args.get("entry_id", type=int)
    focus_entry = JournalEntry.query.get(entry_id) if entry_id else None
    chart = build_chart(dt_str, tz_name=tz, location_name=location)
    return render_template("chart_workspace.html", chart=chart, focus_entry=focus_entry)


@app.route("/api/calculate-chart")
def api_calculate_chart():
    dt_str = request.args.get("dt") or datetime.now().strftime("%Y-%m-%dT%H:%M")
    tz = request.args.get("tz", "Asia/Tokyo")
    location = request.args.get("location", "").strip()

    chart = build_chart(dt_str, tz_name=tz, location_name=location)
    return jsonify(chart)


@app.route("/api/save-chart-to-journal", methods=["POST"])
def api_save_chart_to_journal():
    payload = request.get_json(silent=True) or {}

    title = (payload.get("title") or "").strip()
    question = (payload.get("question") or "").strip()
    person_name = (payload.get("person_name") or "Me").strip() or "Me"
    category = resolve_category(
        payload.get("category"),
        payload.get("custom_category"),
    )
    interpretation = (payload.get("interpretation") or "").strip()
    status = (payload.get("status") or "in_progress").strip()
    dt_str = (payload.get("dt") or datetime.now().strftime("%Y-%m-%dT%H:%M")).strip()
    tz = (payload.get("tz") or "Asia/Tokyo").strip()
    location = (payload.get("location") or "").strip()

    if status not in ALLOWED_STATUSES:
        status = "in_progress"

    if not title or not question:
        return jsonify({"ok": False, "error": "Title and question are required."}), 400

    chart = build_chart(dt_str, tz_name=tz, location_name=location)
    meta_parts = [
        f"Category: {category}",
        f"Chart: {chart['ju_structure']}",
        f"Ba Zi: 年柱 {chart['pillars']['year']} | 月柱 {chart['pillars']['month']} | 日柱 {chart['pillars']['day']} | 時柱 {chart['pillars']['hour']}",
        f"Main Star: {chart['period_main_star']}",
        f"Main Door: {chart['period_main_door']}",
        f"TZ: {chart['timezone']} ({chart['utc_offset']})",
    ]
    if location:
        meta_parts.append(f"Location: {location}")
    chart_summary = " | ".join(meta_parts)

    combined_interpretation = f"[{chart_summary}]\n{interpretation}".strip()

    entry = JournalEntry(
        person_name=person_name,
        category=category,
        title=title,
        question=question,
        interpretation=combined_interpretation,
        status=status,
        chart_dt=chart["dt_str"],
    )
    db.session.add(entry)
    db.session.commit()

    lang = request.args.get("lang", "en")
    return (
        jsonify(
            {
                "ok": True,
                "id": entry.id,
                "journal_url": url_for("index", lang=lang),
            }
        ),
        201,
    )


def seed_demo_data():
    if JournalEntry.query.count() == 0:
        starter = JournalEntry(
            person_name="Me",
            category="Business",
            title="Studio Opening Timing",
            question="Is this time window favorable for announcing the new workshop schedule?",
            interpretation="[Category: Business | Chart: Yang Ju #5 | TZ: Asia/Tokyo (+09:00) | Location: Toshima, Tokyo]\nReviewing Main Star, Main Door, and stem plate alignment before finalizing.",
            status="in_progress",
            chart_dt="2026-11-27T13:56",
        )
        db.session.add(starter)
        db.session.commit()


with app.app_context():
    db.create_all()
    seed_demo_data()

if __name__ == "__main__":
    app.run(debug=True)