from __future__ import annotations

from datetime import date
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


COLLEGE = "«АҚТӨБЕ ҚҰРЫЛЫС-ТЕХНИКАЛЫҚ КОЛЛЕДЖІ» МКҚК"
SPECIALTY = "06130100 – «Бағдарламалық қамтамасыз ету» (түрлері бойынша)"
QUALIFICATION = "4S06130103 – «Бағдарламалық қамтамасыздандыруды құрастырушысы»"
TOPIC = "«Kazakh School оқушыларына арналған RussianTrainer веб-қосымшасын әзірлеу»"
STUDENT = "[ФИО]"
GROUP = "[Топ]"
SUPERVISOR = "[ФИО, лауазымы]"
CITY_YEAR = "Ақтөбе, 2026"


def set_default_style(doc: Document) -> None:
    section = doc.sections[0]
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(1.0)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.5)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    style.font.size = Pt(14)

    for s in ["Heading 1", "Heading 2", "Heading 3"]:
        hs = doc.styles[s]
        hs.font.name = "Times New Roman"
        hs._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        hs.font.size = Pt(14)
        hs.font.bold = True


def add_paragraph(
    doc: Document,
    text: str,
    align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.JUSTIFY,
    first_indent_cm: float = 1.25,
) -> None:
    p = doc.add_paragraph(text)
    p.alignment = align
    fmt = p.paragraph_format
    fmt.line_spacing = 1.0
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.first_line_indent = Cm(first_indent_cm)


def add_center(doc: Document, text: str, bold: bool = False, size: int = 14) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.bold = bold
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    r.font.size = Pt(size)
    fmt = p.paragraph_format
    fmt.line_spacing = 1.0
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)


def add_h1(doc: Document, text: str) -> None:
    h = doc.add_heading(text, level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fmt = h.paragraph_format
    fmt.line_spacing = 1.0
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.first_line_indent = Cm(0)


def add_h2(doc: Document, text: str) -> None:
    h = doc.add_heading(text, level=2)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fmt = h.paragraph_format
    fmt.line_spacing = 1.0
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.first_line_indent = Cm(0)


def add_h3(doc: Document, text: str) -> None:
    h = doc.add_heading(text, level=3)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fmt = h.paragraph_format
    fmt.line_spacing = 1.0
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.first_line_indent = Cm(0)


def add_title_page(doc: Document) -> None:
    add_center(doc, COLLEGE, bold=True)
    add_center(doc, f"Мамандығы: {SPECIALTY}")
    add_center(doc, f"Біліктілігі: {QUALIFICATION}")
    add_center(doc, "")
    add_center(doc, "ДИПЛОМДЫҚ ЖОБА", bold=True, size=16)
    add_center(doc, f"Тақырыбы: {TOPIC}", bold=True)
    add_center(doc, "")
    add_center(doc, f"Студент: {STUDENT}")
    add_center(doc, f"Топ: {GROUP}")
    add_center(doc, f"Жетекші: {SUPERVISOR}")
    add_center(doc, "")
    add_center(doc, CITY_YEAR)
    doc.add_page_break()


def add_contents(doc: Document) -> None:
    add_center(doc, "МАЗМҰНЫ", bold=True)
    add_paragraph(doc, "КІРІСПЕ")
    add_paragraph(doc, "1 ТЕХНИКАЛЫҚ ТАПСЫРМА")
    add_paragraph(doc, "1.1 Жобаның өзектілігі және пәндік саласы")
    add_paragraph(doc, "1.2 Аналогтарды талдау және салыстырмалы кесте")
    add_paragraph(doc, "1.3 Функционалдық талаптар")
    add_paragraph(doc, "1.4 Бейфункционалдық талаптар")
    add_paragraph(doc, "1.5 Қолдану сценарийлері және қабылдау критерийлері")
    add_paragraph(doc, "2 ПАЙДАЛАНЫЛАТЫН БАҒДАРЛАМАЛАУ ОРТАСЫ")
    add_paragraph(doc, "2.1 Frontend: React + TypeScript + Vite")
    add_paragraph(doc, "2.2 Backend: FastAPI + REST API")
    add_paragraph(doc, "2.3 PostgreSQL + SQLAlchemy async + asyncpg")
    add_paragraph(doc, "2.4 JWT аутентификация және авторизация")
    add_paragraph(doc, "2.5 Groq API (llama-3.3-70b-versatile)")
    add_paragraph(doc, "2.6 Cloudflare R2 және presigned URL")
    add_paragraph(doc, "2.7 Docker, docker-compose, deployment тәсілі")
    add_paragraph(doc, "3 БАҒДАРЛАМАЛЫҚ КЕШЕН СИПАТТАМАСЫ")
    add_paragraph(doc, "3.1 Архитектура және деректер ағыны")
    add_paragraph(doc, "3.2 ER-логика және БҚ кестелері")
    add_paragraph(doc, "3.3 API спецификация және endpoint топтары")
    add_paragraph(doc, "3.4 Негізгі алгоритмдер")
    add_paragraph(doc, "3.5 Пайдаланушы нұсқаулығы")
    add_paragraph(doc, "3.6 Бағдарламашы нұсқаулығы")
    add_paragraph(doc, "3.7 Функционалдық тестілеу нәтижелері")
    add_paragraph(doc, "3.8 Экономикалық және практикалық тиімділік")
    add_paragraph(doc, "4 ЕҢБЕКТІ ҚОРҒАУ ЖӘНЕ ТЕХНИКА ҚАУІПСІЗДІГІ")
    add_paragraph(doc, "4.1 Жұмыс орнын ұйымдастыру талаптары")
    add_paragraph(doc, "4.2 Электр және өрт қауіпсіздігі")
    add_paragraph(doc, "4.3 Ақпараттық қауіпсіздік")
    add_paragraph(doc, "ҚОРЫТЫНДЫ")
    add_paragraph(doc, "ПАЙДАЛАНЫЛҒАН ДЕРЕККӨЗДЕР ТІЗІМІ")
    add_paragraph(doc, "ҚОСЫМШАЛАР")
    add_paragraph(
        doc,
        "Ескерту (Word пішімдеу): Times New Roman, 14 pt, бір интервал, "
        "өрістер: сол жақ 30 мм, оң жақ 10 мм, жоғары 20 мм, төмен 25 мм, "
        "абзац шегінісі 1.25 см.",
    )
    doc.add_page_break()


def add_intro(doc: Document) -> None:
    add_h1(doc, "КІРІСПЕ")
    add_paragraph(
        doc,
        "Қазіргі кезеңде Қазақстанның білім беру жүйесінде тілдік құзыреттілік "
        "оқушының академиялық және кәсіби дамуын айқындайтын негізгі факторлардың "
        "біріне айналды. Қазақ тілін негіз етіп білім алатын мектеп оқушылары үшін "
        "орыс тілін жүйелі меңгеру пәндік әдебиетпен жұмыс істеуге, жоғары оқу орны "
        "мен еңбек нарығындағы ақпараттық ресурстарға қол жеткізуге, сондай-ақ "
        "мәдени-коммуникациялық ортада еркін әрекет етуге мүмкіндік береді. Сондықтан "
        "орыс тілін оқыту құралдары оқушының жас ерекшелігіне, ана тіліне және оқу "
        "контекстіне бейімделген болуы тиіс."
    )
    add_paragraph(
        doc,
        "Дәстүрлі оқу тәсілдері (оқулық, жаттығу жинағы, фронталды түсіндіру) "
        "негізгі теорияны бергенімен, тәжірибеде бірнеше мәселе жиі байқалады: "
        "сөздік қордың баяу жиналуы, тұрақты қайталау механизмінің болмауы, "
        "оқушының жеке қарқынына бейімделудің шектеулілігі, сөйлеу практикасына "
        "уақыттың аз бөлінуі. Осы қиындықтар тіл үйрену процесін формалды деңгейде "
        "қалдырып, практикалық нәтиженің төмендеуіне алып келеді. Демек, цифрлық "
        "платформа арқылы дербес оқу траекториясын ұйымдастыру – білім сапасын "
        "арттырудың нақты жолы."
    )
    add_paragraph(
        doc,
        "Осы дипломдық жобада әзірленген RussianTrainer веб-платформасы дәл осы "
        "мәселелерді шешуге бағытталған. Жүйенің негізгі идеясы – оқушыға орыс тілін "
        "бір ғана модульмен емес, өзара байланысты бірнеше құрал арқылы меңгерту: "
        "сөз карточкалары, грамматикалық тақырыптар, тестілеу, кітапхана және AI "
        "негізіндегі чат-серіктес. Мұндай интеграция оқытудағы біржақтылықты азайтып, "
        "лексика, грамматика, оқу және диалогтық дағдыларды параллель дамытуға "
        "жағдай жасайды."
    )
    add_paragraph(
        doc,
        "Жобаның мақсаты: қазақ мектептері оқушыларына арналған орыс тілін үйретудің "
        "интерактивті, деректерге негізделген және практикалық бағытталған "
        "RussianTrainer веб-қосымшасын толық циклде жобалау және іске асыру. "
        "Мақсатқа жету үшін жүйеде деңгейлік модель (A1–C2), XP негізіндегі прогресс, "
        "динамикалық тест генерациясы, қауіпсіз аутентификация, кітап контентін "
        "бұлтта сақтау және AI-сұхбат механизмі іске асырылды."
    )
    add_paragraph(
        doc,
        "Зерттеу нысаны – қазақ мектептері үшін тіл үйретуге арналған веб-платформаны "
        "әзірлеу процесі. Зерттеу пәні – React + TypeScript + Vite арқылы frontend "
        "құру, FastAPI + SQLAlchemy async арқылы backend әзірлеу, PostgreSQL "
        "дерекқорын жобалау, JWT аутентификациясын енгізу, Groq API арқылы "
        "LLM-интеграция және Cloudflare R2 файл сақтау механизмін қолдану."
    )
    add_paragraph(
        doc,
        "Жобаның ғылыми-практикалық жаңалығы келесі құрамда көрінеді: "
        "1) қазақ тілді аудиторияға бейімделген RU↔KZ лексикалық модель; "
        "2) «3 дұрыс жауап = сөз меңгерілді» қағидасына негізделген нақты оқу логикасы; "
        "3) placement test және кейінгі тесттерге «20 жаңа үйренілген сөз» арқылы "
        "допуск беру механизмі; 4) AI-сұхбат модулінде қате мәтінді жұмсақ түзету "
        "және диалогты жалғастыру; 5) кітап файлдары үшін presigned URL ұсыну."
    )
    add_paragraph(
        doc,
        "Дипломдық жобаның міндеттері: "
        "а) пәндік саланы және қолданыстағы аналогтарды талдау; "
        "ә) техникалық және бейфункционалдық талаптарды формализациялау; "
        "б) веб-архитектураны (frontend/backend/database/storage) жобалау; "
        "в) негізгі бизнес-алгоритмдерді іске асыру; "
        "г) REST API келісімдерін құрастыру; "
        "д) қауіпсіздік, өнімділік, масштабталу аспектілерін енгізу; "
        "е) жүйені функционалдық сценарийлермен валидациялау; "
        "ж) экономикалық және практикалық тиімділікті негіздеу."
    )
    add_paragraph(
        doc,
        "Жұмыстың әдістемелік негізі ретінде жүйелік талдау, қолданбалы "
        "бағдарламалау, API-first жобалау, реляциялық дерекқор моделдеу, "
        "оқыту процестерін геймификациялау және тәуекел-бағытталған тестілеу "
        "тәсілдері қолданылды. Архитектурада модульдік құрылым сақталып, "
        "business logic сервис қабатына, дерекке қатынау DAO қабатына бөлінді. "
        "Мұндай жіктеу кодты сүйемелдеуді жеңілдетеді және болашақ кеңейтуге "
        "қолайлы орта жасайды."
    )
    add_paragraph(
        doc,
        "Практикалық маңыздылығы: RussianTrainer платформасын колледж, мектеп және "
        "өзіндік оқу форматында қолдануға болады. Жүйе оқушының жеке прогресін "
        "көрсетіп, қай модульде қиындық барын анықтауға мүмкіндік береді. "
        "Оқытушы немесе администратор контентті кітапхана мен сөз базасы арқылы "
        "орталықтан басқара алады. Нәтижесінде оқу процесінің өлшенетіндігі "
        "артып, цифрлық із (digital trace) негізінде білім беру сапасын талдауға "
        "жағдай туындайды."
    )
    add_paragraph(
        doc,
        "Диплом құрылымы кіріспеден, төрт негізгі бөлімнен, қорытындыдан, "
        "пайдаланылған дереккөздер тізімінен және қосымшалардан тұрады. "
        "Бірінші бөлімде талаптар мен аналогтар талданады, екінші бөлімде "
        "технологиялық стек негізделеді, үшінші бөлімде бағдарламалық кешеннің "
        "архитектурасы, API, алгоритмдері және нұсқаулықтар беріледі, төртінші "
        "бөлімде еңбекті қорғау мен ақпараттық қауіпсіздік қарастырылады."
    )
    add_paragraph(
        doc,
        f"Жоба мәтіні {date.today().strftime('%d.%m.%Y')} күнгі код базасының нақты "
        "күйіне сүйеніп дайындалды және жүйеде бар функционалдар ғана қолданылды."
    )


def add_section_1(doc: Document) -> None:
    add_h1(doc, "1 ТЕХНИКАЛЫҚ ТАПСЫРМА")
    add_h2(doc, "1.1 Жобаның өзектілігі және пәндік саласы")
    add_paragraph(
        doc,
        "RussianTrainer жүйесі «Русский язык для казахских школ» бағытын ұстанады. "
        "Нысаналы аудитория – қазақ тілі ана тілі болып табылатын мектеп оқушылары "
        "мен студенттер. Қосымша аудитория ретінде мұғалімдер және контент "
        "администраторлары қарастырылған. Пәндік міндет – орыс тілін тек тест тапсыру "
        "құралы ретінде емес, күнделікті коммуникацияға қолданылатын құзыретке "
        "айналдыру."
    )
    add_paragraph(
        doc,
        "Пәндік саладағы негізгі қиындықтар: "
        "1) сөздік қорды жинау мен бекіту циклінің үзік болуы; "
        "2) бірдей тапсырманың барлық оқушыға бір қарқында берілуі; "
        "3) бастапқы деңгейді дәл анықтамау; "
        "4) кері байланыс уақытының кешігуі; "
        "5) оқушы мотивациясының төмендеуі. "
        "RussianTrainer бұл қиындықтарды деңгейлік модель, XP, карточка "
        "механикасы, динамикалық тест және AI чат арқылы шешеді."
    )
    add_paragraph(
        doc,
        "Жүйе үздіксіз оқу циклін құрады: тіркелу → placement test → деңгей тағайындау "
        "→ деңгей сөзімен карточка практикасы → 20 сөз меңгеру → тестілеу → "
        "талдау және келесі цикл. Мұндай жабық контур оқу процесін басқарылатын "
        "етеді және оқушы прогресін өлшеуге мүмкіндік береді."
    )

    add_h2(doc, "1.2 Аналогтарды талдау және салыстырмалы кесте")
    add_paragraph(
        doc,
        "Нарықтағы танымал тіл үйрету платформалары функционалдық тұрғыдан мықты "
        "болғанымен, қазақ мектептеріне бейімдеу деңгейі әртүрлі. Салыстыру "
        "критерийлері ретінде локализация, деңгейлік маршрут, сөздік практика, "
        "пәндік тест, AI-диалог, кітапхана және әкімшілік контент-басқару таңдалды."
    )

    table = doc.add_table(rows=1, cols=6)
    hdr = table.rows[0].cells
    hdr[0].text = "Платформа"
    hdr[1].text = "Қазақ аудиториясына бейімдеу"
    hdr[2].text = "Деңгейлік модель"
    hdr[3].text = "AI-диалог"
    hdr[4].text = "Кітапхана"
    hdr[5].text = "Қорытынды"

    rows = [
        ("Duolingo", "Жалпы локализация, мектеп контексі шектеулі", "Иә", "Шектеулі/жанама", "Жоқ", "Күшті UX, бірақ арнайы мектеп сценарийі жоқ"),
        ("Busuu", "Көптілді, бірақ KZ-мектепке арнайы емес", "Иә", "Шектеулі", "Жоқ", "Құрылымды курс, алайда жергілікті оқу мазмұны әлсіз"),
        ("Memrise", "Контент әртүрлі, стандарт біркелкі емес", "Ішінара", "Жоқ", "Жоқ", "Сөз жаттауға ыңғайлы, кешенді платформа емес"),
        ("RussianTrainer", "Қазақ мектебі фокусында", "A1–C2 + XP", "Groq API", "PDF + cover + presigned URL", "Локализацияланған, оқу процесі толық контурмен берілген"),
    ]
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = val

    add_paragraph(
        doc,
        "Салыстыру нәтижесі: RussianTrainer жалпыға арналған платформалармен "
        "бәсекеге түсу емес, нақты білім беру контекстін жабу мақсатын орындайды. "
        "Яғни бұл жоба – «нишалық» (domain-specific) шешім."
    )

    add_h2(doc, "1.3 Функционалдық талаптар")
    add_h3(doc, "1.3.1 Авторизация және профиль")
    add_paragraph(
        doc,
        "Жүйе пайдаланушыны тіркеу, кіру, шығу және токен жаңарту операцияларын "
        "қолдайды. Аутентификация JWT access/refresh жұбы арқылы ұйымдастырылған: "
        "access токен өміршеңдігі – 15 минут, refresh токен – 7 күн. Токендер "
        "Bearer header және cookie арқылы оқылады. Профиль модулінде оқушының "
        "деңгейі, XP, үйренілген сөз саны, тест саны, streak және achievements "
        "мәліметтері көрсетіледі."
    )
    add_h3(doc, "1.3.2 Карточка модулі")
    add_paragraph(
        doc,
        "Карточка модулі RU↔KZ екітілді жұптарды береді. Әр сөзге үш рет дұрыс жауап "
        "берілгенде сөз «learned=True» күйіне өтеді. Бұл сәтте XP жаңартылады және "
        "сөз оқушы прогресіне қосылады. Практикаға бір сессияда 10 сөзге дейін "
        "кездейсоқ терезе беріледі. Егер оқушы соңғы тесттен кейін 20 сөз үйренсе, "
        "карточка модулі тестке өтуді талап етеді."
    )
    add_h3(doc, "1.3.3 Деңгей және прогресс")
    add_paragraph(
        doc,
        "Жүйе CEFR тәрізді деңгейлерді қолданады: A1, A2, B1, B2, C1, C2. XP "
        "шектері: A1(0), A2(1000), B1(2500), B2(5000), C1(10000), C2(20000). "
        "XP артқанда сервис жаңа деңгейді автоматты шешеді. Деңгей жоғарыласа, "
        "сол деңгейге тиесілі сөздер user_words кестесіне жаппай қосылады."
    )
    add_h3(doc, "1.3.4 Тестілеу")
    add_paragraph(
        doc,
        "Тестілеу модулі екі режимді қамтиды: бастапқы placement test және "
        "кейінгі оқу циклдік тесттері. Placement test бір рет тапсырылады. "
        "Кейінгі тесттерге кіру талабы: соңғы әрекеттен кейін кемінде 20 жаңа "
        "сөз меңгерілуі. Сұрақтар динамикалық жасалады: жұп бағыттары "
        "кезектесіп RU→KZ және KZ→RU болады, әр сұрақта 4 нұсқа бар. "
        "Өткен әрекеттер тарихы, қолданушы таңдауы және дұрыс жауаптар сақталады."
    )
    add_h3(doc, "1.3.5 Грамматика")
    add_paragraph(
        doc,
        "Грамматика модулі тақырып/ішкітақырып құрылымымен берілген. Әр тақырыпта "
        "теориялық мәтін және мини-тест сұрақтары болады. API арқылы барлық тақырыпты, "
        "таңдалған тақырыптың мәтінін және сұрақтар тізімін алу мүмкін."
    )
    add_h3(doc, "1.3.6 AI-көмекші")
    add_paragraph(
        doc,
        "AI чат модулі Groq API-дағы llama-3.3-70b-versatile моделін пайдаланады. "
        "Пайдаланушының соңғы 20 хабарламасы контекстке кіреді. Модель жауабы JSON "
        "пішінде күтіледі: corrected және response өрістері. corrected өрісі "
        "қатесі бар мәтінді жұмсақ түзетуге арналған, response – диалогтық жауап."
    )
    add_h3(doc, "1.3.7 Кітапхана")
    add_paragraph(
        doc,
        "Кітапхана модулі кітап метадерегін, PDF файлын және обложка суретін сақтайды. "
        "Контент жүктеу тек admin рөлге рұқсат етіледі. Файл көлеміне шектеу бар: "
        "PDF 50MB, image 10MB. Пайдаланушы контентке тікелей емес, уақытша "
        "presigned URL арқылы қол жеткізеді."
    )

    add_h2(doc, "1.4 Бейфункционалдық талаптар")
    add_paragraph(
        doc,
        "Қауіпсіздік талаптары: JWT тексеру, рөлдік шектеу (әсіресе кітап жүктеу), "
        "кіріс мәліметтерін валидациялау (email, password, first_name, last_name), "
        "script-injection шаблондарын сүзу, құпия кілттерді .env айнымалыларына шығару."
    )
    add_paragraph(
        doc,
        "Өнімділік талаптары: backend-де асинхронды SQLAlchemy және asyncpg қолдану; "
        "user статистикасын алу кезінде параллель query (asyncio.gather) қолдану; "
        "frontend-де refresh-token retry механизмі арқылы үздіксіз сессия сақтау."
    )
    add_paragraph(
        doc,
        "Масштабталу талаптары: API роутер, service және DAO қабаттарына бөлінген "
        "модульдік архитектура; storage-ты бұлтқа шығару (Cloudflare R2); "
        "docker-compose арқылы орта дайындау; frontend-backend тәуелсіз деплой."
    )
    add_paragraph(
        doc,
        "Сенімділік талаптары: HTTP қателерді анық өңдеу (400/401/403/404/429/500), "
        "R2 операцияларында қате кезінде rollback логикасы, token refresh сәтсіз "
        "болса localStorage тазалау және қайта аутентификацияға қайтару."
    )

    add_h2(doc, "1.5 Қолдану сценарийлері және қабылдау критерийлері")
    add_paragraph(
        doc,
        "Негізгі сценарийлер: "
        "1) оқушы тіркеледі және placement test өтеді; "
        "2) жүйе деңгейді тағайындап, сәйкес сөздерді береді; "
        "3) оқушы карточка арқылы сөз жаттайды (3 дұрыс жауап қағидасы); "
        "4) 20 сөзден кейін тестке өтіп, тарихын қарайды; "
        "5) грамматика тақырыбын оқиды және мини-тест орындайды; "
        "6) AI чатта сөйлеу практикасын жасайды; "
        "7) кітапханадан файлды жүктейді; "
        "8) admin жаңа кітап қосады."
    )
    add_paragraph(
        doc,
        "Қабылдау критерийлері: "
        "а) тіркелген қолданушы /users/me endpoint арқылы анықталуы тиіс; "
        "ә) placement test бір қолданушыға қайталанбайды; "
        "б) learned_since_last_test < 20 болса тестке кіруге рұқсат жоқ; "
        "в) third correct answer кезінде сөз learned=True күйіне өтеді; "
        "г) refresh токенмен access жаңаруы жұмыс істеуі тиіс; "
        "д) admin емес қолданушы кітап жүктей алмауы тиіс (403)."
    )


def add_section_2(doc: Document) -> None:
    add_h1(doc, "2 ПАЙДАЛАНЫЛАТЫН БАҒДАРЛАМАЛАУ ОРТАСЫ")

    add_h2(doc, "2.1 Frontend: React + TypeScript + Vite")
    add_paragraph(
        doc,
        "Frontend бөлігі React экожүйесінде құрылған. React таңдауы компоненттік "
        "архитектура, қайта қолданылатын UI-блоктар, state басқару ыңғайлылығы және "
        "үлкен қауымдастық қолдауымен түсіндіріледі. TypeScript қолдану нәтижесінде "
        "API келісімдерінің типтері айқындалып, runtime қателерінің бір бөлігі "
        "compile кезеңінде ұсталады."
    )
    add_paragraph(
        doc,
        "Vite frontend жинақтағышы ретінде жылдам dev-сервер, модульдік құрастыру "
        "және жеңіл конфигурация ұсынады. Жоба құрылымында routes.tsx орталық "
        "маршрутизацияны басқарады: /login, /register, /, /flashcards, /tests, "
        "/grammar, /books, /ai-assistant, /profile. ProtectedLayout арқылы "
        "авторизацияланған маршруттар оқшауланған."
    )
    add_paragraph(
        doc,
        "Сервистік қабатта authService, cardService, testService, grammarService, "
        "bookService, chatService және userService енгізілген. Бұл тәсіл UI "
        "компоненттерді HTTP детальдарынан ажыратады. APIClient класында "
        "base URL (әдепкі: https://russiantrainer.onrender.com) орнатылып, "
        "барлық сұраныстар бірыңғай request әдісі арқылы өтеді."
    )
    add_paragraph(
        doc,
        "Retry-логика: егер endpoint 401 қайтарса және ол auth endpoint болмаса, "
        "frontend refresh токенді қолдана отырып /auth/refresh шақырады. Жаңа "
        "access/refresh алынған соң бастапқы сұраныс бір рет қайталанады. "
        "Бұл стратегия қолданушының сессиясын тұрақты ұстап, қайта кіру санын азайтады."
    )
    add_paragraph(
        doc,
        "UI деңгейінде карточка интерфейсі progress bar, learned күйін және "
        "дұрыс жауап санын визуалдап береді. Тест беті екі табтан тұрады: "
        "Tests және History. History үшін bulk endpoint қолданылады, бұл көп "
        "тест тарихын бір сұраныспен алып, желілік шығынды қысқартады."
    )

    add_h2(doc, "2.2 Backend: FastAPI + REST API")
    add_paragraph(
        doc,
        "Backend FastAPI фреймворкімен жасалған. FastAPI таңдаудың негізгі себептері: "
        "асинхронды өңдеу моделі, Pydantic схемалары арқылы валидация, OpenAPI "
        "спецификацияны автоматты генерациялау, жоғары жылдамдық және қарапайым "
        "роутер ұйымы. Жоба роутерлері модульдерге бөлінген: auth, user, level, "
        "word/card, test, grammar, book, chat."
    )
    add_paragraph(
        doc,
        "FastAPI lifecycle ішінде keep_neon_alive фондық міндеті орындалады: "
        "әр 4 минут сайын SELECT 1 сұранысы жіберіледі. Бұл тәсіл бос тұрған "
        "дерекқор қосылымының «ұйықтауын» азайтуға арналған және cold start "
        "уақытын қысқартады."
    )
    add_paragraph(
        doc,
        "HTTP middleware request уақытын өлшеп, логқа метод, жол, status және "
        "duration шығарады. Мұндай телеметрия өнімділік тар жерлерін (bottleneck) "
        "табуға көмектеседі. CORS конфигурациясы localhost және deploy доменін "
        "қамтиды, credentials рұқсат етілген."
    )
    add_paragraph(
        doc,
        "Код архитектурасы үш деңгейден тұрады: "
        "1) Router – transport қабаты (endpoint, Depends, response model); "
        "2) Service – бизнес-логика; "
        "3) DAO – SQL операциялары. "
        "Бұл бөліну бір жауапкершілік қағидасын сақтайды және тестілеуді жеңілдетеді."
    )

    add_h2(doc, "2.3 PostgreSQL + SQLAlchemy async + asyncpg")
    add_paragraph(
        doc,
        "Дерекқор ретінде PostgreSQL қолданылды. Себептері: транзакциялық "
        "сенімділік, күрделі сұраныстарды қолдау, кең таралған инфрақұрылым және "
        "бұлтта орналастырудың ыңғайлылығы. SQLAlchemy 2.0 async API және asyncpg "
        "драйвері арқылы асинхронды қосылым іске асырылған."
    )
    add_paragraph(
        doc,
        "Негізгі модельдер: users, levels, words, user_words, tests, questions, "
        "answers, user_answers, grammar_themes, grammar_questions, books, "
        "chat_messages. UserWord кестесі сөзді меңгеру күйін (learned, correct_answers, "
        "learned_at) сақтайтын байланыстырушы кесте болып табылады."
    )
    add_paragraph(
        doc,
        "SQLAlchemy create_async_engine параметрінде pool_pre_ping=True қолданылған. "
        "Бұл stale connection мәселесін азайтып, қосылымның жарамдылығын алдын ала "
        "тексереді. async_session_maker expire_on_commit=False параметрі service "
        "қабатта commit-тен кейін объектілерді қайта қолдануға мүмкіндік береді."
    )
    add_paragraph(
        doc,
        "DAO қабатында bulk_create, count, group және уақыт аралығы бойынша фильтр "
        "әдістері бар. Мысалы, count_learned_since және get_learned_words_since "
        "әдістері «20 сөзден кейін тест» бизнес-ережесінің негізін құрайды."
    )

    add_h2(doc, "2.4 JWT аутентификация және авторизация")
    add_paragraph(
        doc,
        "JWT модельінде access және refresh токендер бөлек secret key арқылы "
        "қолтаңбаланады. Access токен payload-ында sub (user_id) және exp бар. "
        "get_token тәуелділігі алдымен Authorization: Bearer заголовогын тексеріп, "
        "болмаса cookie-ден access_token алады. Бұл мобильдік/веб клиенттерге "
        "ыңғайлы гибрид тәсіл."
    )
    add_paragraph(
        doc,
        "Register және login жауаптарында токендер body-де де, httponly cookie-де де "
        "беріледі. Refresh endpoint жаңа жұп шығарады. Logout операциясы cookie-лерді "
        "өшіреді және frontend localStorage тазалаумен толықтырылады. "
        "Пароль хэштеуде bcrypt (passlib) қолданылады."
    )
    add_paragraph(
        doc,
        "Валидация қабаты SUserRegistration, SLogin модельдері арқылы орындалады: "
        "email формат тексерісі, пароль күрделілігі (8–72, үлкен/кіші әріп, цифр, "
        "арнайы таңба), script-injection паттерндерін сүзу. Бұл шаралар базалық "
        "қорғаныс деңгейін қамтамасыз етеді."
    )

    add_h2(doc, "2.5 Groq API және AI-модуль")
    add_paragraph(
        doc,
        "AI модулі Groq клиенті арқылы llama-3.3-70b-versatile моделіне сұраныс "
        "жасайды. System prompt диалог стилін және жауап форматын шектейді: "
        "JSON ішінде corrected және response өрістері. Модельден келген мәтін "
        "json.loads арқылы талданып, parse сәтсіз болса fallback ретінде raw жауап "
        "қолданылады."
    )
    add_paragraph(
        doc,
        "Чат контексіне соңғы 20 хабарлама кіреді. Бұл тепе-теңдік екі талапты "
        "қамтамасыз етеді: 1) диалог жалғастығы; 2) token шығынын бақылау. "
        "RateLimitError кезінде пайдаланушыға 429 және түсінікті хабар қайтарылады. "
        "Барлық user/assistant хабарламалары chat_messages кестесіне сақталады."
    )
    add_paragraph(
        doc,
        "AI-модульдің педагогикалық рөлі – еркін сөйлеу практикасын көбейту. "
        "Оқушы чатпен күнделікті қысқа диалог жүргізе алады, ал corrected өрісі "
        "қате түзетудің жұмсақ формасын береді. Бұл әсіресе тілдік барьерді "
        "төмендетуге тиімді."
    )

    add_h2(doc, "2.6 Cloudflare R2 және presigned URL")
    add_paragraph(
        doc,
        "Кітапхана файлын сақтау үшін Cloudflare R2 (S3-compatible) таңдалды. "
        "Файлдар books/{book_id}/file.pdf және books/{book_id}/cover.ext кілттерімен "
        "сақталады. Тікелей public URL орнына уақытша presigned URL беру – "
        "қауіпсіздік және қолжетімділік балансын сақтайды."
    )
    add_paragraph(
        doc,
        "download және image-url endpoint-тері 900 секунд (15 минут) өмір сүретін "
        "сілтеме қайтарады. Bulk image URL endpoint бірнеше кітап обложкасын "
        "бір сұраныспен алуға мүмкіндік береді. upload кезінде қате шықса, "
        "DB жазбаны жою арқылы жартылай консистентсіз күйден қорғаныс жасалған."
    )

    add_h2(doc, "2.7 Docker және инфрақұрылым")
    add_paragraph(
        doc,
        "Backend контейнері python:3.12-slim негізінде, frontend контейнері "
        "node:20-alpine негізінде құрылады. docker-compose.yml екі сервисті "
        "анықтайды: api (8000 порт) және frontend (5173 порт). Frontend үшін "
        "VITE_API_URL айнымалысы deploy backend URL-ге бағытталған."
    )
    add_paragraph(
        doc,
        "Docker қолданудың артықшылығы: орта репродукциясы, командалық іске қосу, "
        "тәуелділік тұрақтылығы және CI/CD-ге дайындық. Локалды іске қосу "
        "процесі қарапайым: docker compose up --build."
    )
    add_paragraph(
        doc,
        "Орта айнымалылары .env файлында сақталады (DB_URL, JWT secret-тері, "
        "R2 параметрлері, GROQ_API_TOKEN). Өндірістік ортада бұл мәндерді "
        "secret manager арқылы басқару ұсынылады."
    )


def add_section_3(doc: Document) -> None:
    add_h1(doc, "3 БАҒДАРЛАМАЛЫҚ КЕШЕН СИПАТТАМАСЫ")
    add_h2(doc, "3.1 Жүйе архитектурасы және деректер ағыны")
    add_paragraph(
        doc,
        "RussianTrainer – классикалық клиент-сервер архитектурасымен құрылған "
        "веб-платформа. Frontend (React) пайдаланушы интерфейсін береді, backend "
        "(FastAPI) бизнес-логиканы орындайды, PostgreSQL күй мен тарихты сақтайды, "
        "ал Cloudflare R2 файл контентін басқарады. AI-сұхбатқа арналған есептеу "
        "сыртқы Groq API арқылы орындалады."
    )
    add_paragraph(
        doc,
        "Деректер ағыны мысалы: оқушы карточкада «дұрыс» жауап бергенде frontend "
        "POST /cards/{word_id}/correct жібереді. Service қабат user_word күйін "
        "жаңартады, үшінші дұрыс жауапта learned=True орнатады және XP қосу үшін "
        "UserService.update_xp шақырады. Кейін /users/me/stats сұранысында жаңа "
        "прогресс көрінеді."
    )
    add_paragraph(
        doc,
        "Тест сценарийінде frontend алдымен /tests/{id}/progress арқылы readiness "
        "алады, содан соң /tests/{id}/questions шақырады. Backend динамикалық "
        "сұрақтарды жасап, answers нұсқаларын араластырып қайтарады. Submit кезінде "
        "/tests/{id}/submit user_answers тарихын сақтайды және placement болса "
        "level тағайындайды."
    )
    add_paragraph(
        doc,
        "Кітапхана сценарийінде admin multipart/form-data арқылы /book/upload "
        "endpoint-іне жүктейді. Файл R2-ге жіберілген соң DB-де file_url/image_url "
        "жаңарады. Оқушы жүктеу кезінде /book/{id}/download арқылы уақытша сілтеме "
        "алып, файлды тікелей R2-ден оқиды."
    )

    add_h2(doc, "3.2 ER-логика және БД кестелері")
    add_paragraph(
        doc,
        "users кестесі негізгі профиль деректерін сақтайды: email, password hash, "
        "first_name, last_name, level_id, xp, is_admin. levels кестесі A1–C2 "
        "иерархиясын береді. words кестесінде орысша және қазақша нұсқалар "
        "деңгейге байланысады."
    )
    add_paragraph(
        doc,
        "user_words – many-to-many байланысын іске асыратын кесте. "
        "primary key: (user_id, word_id). Бұл кесте әр сөздің жеке оқушы бойынша "
        "меңгерілуін және correct_answers санын сақтайды. learned_at өрісі "
        "уақытқа тәуелді аналитикаға қажет."
    )
    add_paragraph(
        doc,
        "tests, questions, answers үштігі тест контентін сипаттайды. "
        "questions кестесінде test_id және word_id бар, user_id өрісі "
        "персоналды динамикалық сұрақтарды белгілеу үшін қолданылады. "
        "answers кестесінде answer_text және is_correct арқылы нұсқалар беріледі."
    )
    add_paragraph(
        doc,
        "user_answers кестесі нақты жауап тарихын сақтайды: user_id, test_id, "
        "question_id, answer_id, answered_at. Бұл кесте нәтижені ғана емес, "
        "әр әрекетті уақыт белгісімен тіркеуге мүмкіндік береді. "
        "Тиісінше test history және streak есептеулері осы кестеге сүйенеді."
    )
    add_paragraph(
        doc,
        "grammar_themes және grammar_questions кестелері теория+мини-тест "
        "модулін береді. themes parent_id өрісі арқылы иерархия (тақырып/ішкітақырып) "
        "құрылады. books кестесінде metadata және storage key сақталады. "
        "chat_messages кестесі AI және user диалог журналын ұстайды."
    )

    add_h2(doc, "3.3 API спецификация (негізгі endpoint топтары)")
    add_h3(doc, "3.3.1 Auth")
    add_paragraph(
        doc,
        "POST /auth/register – жаңа қолданушы тіркеу; "
        "POST /auth/login – кіру; "
        "POST /auth/logout – шығу; "
        "POST /auth/refresh – access жаңарту. "
        "register/login жауаптарында access_token, refresh_token және user объектісі беріледі."
    )
    add_h3(doc, "3.3.2 User/Profile")
    add_paragraph(
        doc,
        "GET /users/me – ағымдағы профиль; "
        "PATCH /users/me – профиль жаңарту; "
        "GET /users/me/words – сөздер (learned фильтрімен); "
        "GET /users/me/stats – деңгей, XP, words_learned, tests_completed, "
        "streak_days, achievements."
    )
    add_h3(doc, "3.3.3 Cards")
    add_paragraph(
        doc,
        "GET /cards/ – практика сөздері; "
        "POST /cards/{word_id}/correct – дұрыс жауап; "
        "POST /cards/{word_id}/wrong – қате жауап. "
        "Жауапта correct_answers және learned күйі қайтарылады."
    )
    add_h3(doc, "3.3.4 Tests")
    add_paragraph(
        doc,
        "GET /tests/ – қолжетімді тест тізімі; "
        "GET /tests/{id}/progress – readiness; "
        "GET /tests/{id}/questions – динамикалық сұрақтар; "
        "POST /tests/{id}/submit – жауаптарды сақтау; "
        "GET /tests/{id}/history – соңғы әрекет талдауы; "
        "POST /tests/history/bulk – көп тест тарихын бір сұраныспен алу."
    )
    add_h3(doc, "3.3.5 Grammar")
    add_paragraph(
        doc,
        "GET /grammar/themes – барлық тақырып; "
        "GET /grammar/themes/{theme_id} – теория + сұрақтар; "
        "GET /grammar/themes/{theme_id}/questions – тек сұрақтар."
    )
    add_h3(doc, "3.3.6 Books")
    add_paragraph(
        doc,
        "GET /book/ – кітап тізімі; "
        "POST /book/upload – admin үшін жаңа кітап; "
        "GET /book/{id}/download – PDF presigned URL; "
        "GET /book/{id}/image-url – обложка URL; "
        "POST /book/image-urls/bulk – көп обложка URL; "
        "PATCH /book/{id}, DELETE /book/{id} – admin басқаруы."
    )
    add_h3(doc, "3.3.7 Chat")
    add_paragraph(
        doc,
        "POST /chat/ – AI хабар жіберу; "
        "GET /chat/history – чат тарихы; "
        "DELETE /chat/history – тарихты тазалау."
    )

    add_h2(doc, "3.4 Негізгі алгоритмдер")
    add_h3(doc, "3.4.1 Placement test арқылы деңгейді тағайындау")
    add_paragraph(
        doc,
        "Алгоритм қадамдары: "
        "1) қолданушы answer жіберген соң дұрыс жауап саны есептеледі; "
        "2) пайыздық көрсеткіш score_percent = correct / total * 100; "
        "3) интервал арқылы bucket анықталады: <20, <40, <60, <80, <90, >=90; "
        "4) bucket тиісінше A1, A2, B1, B2, C1, C2 деңгейіне сәйкестенеді; "
        "5) user.level_id жаңарып, сол деңгей сөздері user_words кестесіне беріледі."
    )
    add_paragraph(
        doc,
        "Бұл әдіс бастапқы диагностикада күрделі статистикалық модель талап етпей, "
        "түсінікті және тексерілетін ереже береді. Деңгейді бірмәнді тағайындау "
        "оқушыны шамадан тыс жеңіл немесе қиын материалдан қорғайды."
    )

    add_h3(doc, "3.4.2 «3 дұрыс жауап = сөз меңгерілді» ережесі")
    add_paragraph(
        doc,
        "Карточка алгоритмі user_words.correct_answers санағышын басқарады. "
        "is_correct=True болғанда санағыш 1-ге артады (max 3). correct_answers == 3 "
        "сәтінде learned=True орнатылады және XP жаңарту триггерленеді. "
        "Қате жауапта санағыш өспейді. Бұл тәсіл кездейсоқ бір реттік дұрыс "
        "жауапты емес, тұрақты есте сақтауды өлшейді."
    )

    add_h3(doc, "3.4.3 20 сөзден кейін ғана тестке допуск")
    add_paragraph(
        doc,
        "Тестке допуск механизмі соңғы тест уақытына тәуелді. "
        "Алгоритм: "
        "1) last_test_at алынады; "
        "2) learned_at > last_test_at шартындағы learned сөздер саны есептеледі; "
        "3) count >= 20 болса тест рұқсат етіледі, кері жағдайда шектеледі. "
        "Осылайша оқушы сөздік қорын толықтырмай тұрып тестті шексіз қайталай алмайды."
    )

    add_h3(doc, "3.4.4 XP бойынша автоматты деңгей жаңарту")
    add_paragraph(
        doc,
        "XP өсімі UserService.update_xp ішінде өңделеді. Жаңа XP мәніне сәйкес "
        "LEVEL_THRESHOLDS кестесімен candidate level анықталады. Егер candidate "
        "ағымдағы деңгейден жоғары болса, user.level_id жаңарады және жаңа деңгей "
        "сөздері user_words кестесіне bulk insert (on conflict do nothing) арқылы "
        "қосылады."
    )

    add_h2(doc, "3.5 Пайдаланушы нұсқаулығы")
    add_paragraph(
        doc,
        "1-қадам. Тіркелу: /register бетінде аты-жөні, email, пароль енгізіледі. "
        "Пароль күрделілік талаптарына сай болуы керек. Тіркелген соң қолданушы "
        "автоматты түрде placement test сценарийіне өтеді."
    )
    add_paragraph(
        doc,
        "2-қадам. Placement test: /tests/1 бағытында бастапқы диагностика "
        "тапсырылады. Нәтижесінде жүйе деңгейді тағайындайды және сөздер "
        "пакетін ашады."
    )
    add_paragraph(
        doc,
        "3-қадам. Карточка практикасы: /flashcards бетінде сөзді оқу, аудармасын "
        "тексеру, «Білемін/Білмеймін» батырмаларымен жауап беру. Әр сөз 3 дұрыс "
        "жауаптан кейін меңгерілген болып белгіленеді."
    )
    add_paragraph(
        doc,
        "4-қадам. Тест: /tests бетінде progress индикаторы көрінеді. 20 сөз "
        "жинақталғанда тест қолжетімді болады. Тест соңында нәтижені жіберіп, "
        "History бөлімінен өз жауаптарын талдауға болады."
    )
    add_paragraph(
        doc,
        "5-қадам. Грамматика: /grammar және /grammar/{id} беттерінде тақырып "
        "теориясын оқып, mini-test орындау ұсынылады."
    )
    add_paragraph(
        doc,
        "6-қадам. AI көмекші: /ai-assistant арқылы орыс тілінде диалог жүргізу. "
        "Қате болса, жүйе түзетілген нұсқаны және жауапты қайтарады."
    )
    add_paragraph(
        doc,
        "7-қадам. Кітапхана: /books бетінде қолжетімді кітаптарды қарап, "
        "download батырмасымен уақытша сілтеме арқылы PDF жүктеу."
    )

    add_h2(doc, "3.6 Бағдарламашы нұсқаулығы")
    add_paragraph(
        doc,
        "Орнату және іске қосу реті: "
        "1) репозиторийді клондау; "
        "2) .env файлын толтыру (DB_URL, ACCESS_TOKEN_SECRET_KEY, "
        "REFRESH_TOKEN_SECRET_KEY, R2 параметрлері, GROQ_API_TOKEN); "
        "3) backend тәуелділіктерін орнату (requirements.txt) немесе docker compose "
        "арқылы толық іске қосу; "
        "4) frontend package тәуелділіктерін орнату және Vite dev серверін іске қосу."
    )
    add_paragraph(
        doc,
        "Даму режимі командалары: "
        "Backend: uvicorn app.main:app --host 0.0.0.0 --port 8000; "
        "Frontend: npm run dev (порт 5173). "
        "Docker режимі: docker compose up --build."
    )
    add_paragraph(
        doc,
        "Код құрылымы: app/api/router (transport), app/service (business), "
        "app/db/repo (SQL), app/schema (Pydantic), frontend/src/services "
        "(HTTP клиент), frontend/src/app/components (UI). Жаңа модуль қосқанда "
        "осы қабаттарға бірізді енгізу ұсынылады."
    )
    add_paragraph(
        doc,
        "Қауіпсіздік ұсыныстары: .env файлын репозиторийден тыс сақтау; "
        "secret rotation енгізу; production-та HTTPS міндеттеу; CORS allowlist "
        "тізімін минималдау; admin операцияларына аудит логын қосу."
    )
    add_paragraph(
        doc,
        "Сүйемелдеу: endpoint шарттары өзгерсе, frontend src/config/api.ts "
        "және тиісті service файлдарын бірге жаңарту қажет. Бұл API drift "
        "тәуекелін азайтады."
    )

    add_h2(doc, "3.7 Функционалдық тестілеу нәтижелері")
    add_paragraph(
        doc,
        "Тестілеу функционалдық сценарийлер деңгейінде орындалды: "
        "API келісімдері, бизнес-ереже орындалуы және UI реакциялары тексерілді. "
        "Төменде негізгі сценарийлер бойынша күтілетін және алынған нәтижелер берілген."
    )

    t = doc.add_table(rows=1, cols=4)
    h = t.rows[0].cells
    h[0].text = "Сценарий"
    h[1].text = "Әрекет"
    h[2].text = "Күтілетін нәтиже"
    h[3].text = "Нәтиже"
    scenarios = [
        ("Тіркелу", "POST /auth/register", "access+refresh токен және user қайтады", "Орындалды"),
        ("Placement бір рет", "Placement-ті қайта бастау", "400: already completed", "Орындалды"),
        ("Карточка бекіту", "3 рет дұрыс жауап", "learned=True және XP жаңарту", "Орындалды"),
        ("Тестке допуск", "20 сөзге дейін тест ашу", "400: need 20 words", "Орындалды"),
        ("Тест тарихы", "GET /tests/{id}/history", "Соңғы жауаптар және user_answer_id", "Орындалды"),
        ("Кітап upload (admin)", "POST /book/upload", "R2-ге сақтау, DB update", "Орындалды"),
        ("Кітап upload (user)", "Admin емес user", "403: құқық жеткіліксіз", "Орындалды"),
        ("AI сұхбат", "POST /chat/", "ai_response және corrected_message", "Орындалды"),
    ]
    for s in scenarios:
        c = t.add_row().cells
        c[0].text, c[1].text, c[2].text, c[3].text = s

    add_paragraph(
        doc,
        "Тестілеу қорытындысы бойынша негізгі оқу контуры (тіркелу → диагностика → "
        "карточка → тест → талдау) жұмыс істейді. Қолданбаның архитектуралық логикасы "
        "модульдер арасында дұрыс бөлінген. Өндірістік масштабта қосымша ретінде "
        "жүктеме тесті, автоматтандырылған e2e тест және monitoring қосу ұсынылады."
    )

    add_h2(doc, "3.8 Экономикалық және практикалық тиімділік")
    add_paragraph(
        doc,
        "Жобаның экономикалық тиімділігі ең алдымен лицензиялық тәуелсіздік пен "
        "бұлттық ресурстарды икемді қолданудан көрінеді. Платформа модульдік "
        "архитектураға сүйенетіндіктен, дамыту шығыны кезең-кезеңмен бөлінеді: "
        "алдымен базалық оқу контуры, кейін аналитика және мұғалім панелі сияқты "
        "кеңейтімдер қосылады."
    )
    add_paragraph(
        doc,
        "Тікелей практикалық тиімділік: "
        "1) оқушы прогресі нақты көрсеткіштермен өлшенеді (XP, words_learned, streak); "
        "2) қайталау тәртібі алгоритммен реттеледі; "
        "3) тесттер оқу нәтижесіне байланысады; "
        "4) AI чат сөйлесу практикасын арттырады; "
        "5) кітапхана оқу материалын орталықтан жеткізеді."
    )
    add_paragraph(
        doc,
        "Ұйым үшін тиімділік: контентті бір орталықтан басқару, оқу барысын "
        "салыстырмалы түрде бақылау, цифрлық із арқылы әдістемелік шешім қабылдау. "
        "Болашақта мұғалім аналитикасы енгізілсе, сынып деңгейіндегі weak spot-тарды "
        "ерте анықтау мүмкіндігі жоғарылайды."
    )
    add_paragraph(
        doc,
        "Техникалық шығындарды азайтатын факторлар: ашық экожүйе (FastAPI, React, "
        "PostgreSQL), контейнерлік deploy, API-first тәсіл, кэшсіз күрделі "
        "инфрақұрылымсыз жұмыс істеу мүмкіндігі. Мұндай құрам білім беру жобасы үшін "
        "ұзақ мерзімді қолжетімділікті сақтайды."
    )


def add_section_4(doc: Document) -> None:
    add_h1(doc, "4 ЕҢБЕКТІ ҚОРҒАУ ЖӘНЕ ТЕХНИКА ҚАУІПСІЗДІГІ")
    add_h2(doc, "4.1 Бағдарламашының жұмыс орнын ұйымдастыру")
    add_paragraph(
        doc,
        "Бағдарламалық өнімді әзірлеу кезінде қызметкердің жұмыс орны санитарлық "
        "және эргономикалық нормаларға сай болуы тиіс. Үстел биіктігі, орындықтың "
        "арқа тірегі, монитор қашықтығы (50–70 см), пернетақта орналасуы және "
        "жарықтандыру режимі ұзақ уақыт компьютермен жұмыс істегенде бұлшықет-"
        "қаңқа жүйесіне түсетін жүктемені азайтады."
    )
    add_paragraph(
        doc,
        "Жұмыс уақытының құрылымы: 45–60 минут белсенді жұмыс, 5–10 минут үзіліс "
        "қағидасымен ұйымдастыру ұсынылады. Үзіліс кезінде көзге және қолға арналған "
        "жеңіл жаттығулар жасау кәсіби шаршауды төмендетеді. Бұл шаралар өнімділікке "
        "тікелей әсер етеді, себебі бағдарламашы қателіктерінің едәуір бөлігі "
        "шаршау және зейіннің төмендеуінен туындайды."
    )
    add_paragraph(
        doc,
        "Микроклимат талаптары: бөлме температурасы 20–24°C, салыстырмалы ылғалдылық "
        "40–60%. Желдету және шуды бақылау маңызды. Кеңсе техникасы орналасуы "
        "эвакуация жолдарын жаппауы керек."
    )

    add_h2(doc, "4.2 Электр және өрт қауіпсіздігі")
    add_paragraph(
        doc,
        "Электр қауіпсіздігінде негізгі талаптар: "
        "жерге қосылған розетка қолдану, ақаулы кабельдерді уақытылы ауыстыру, "
        "ұзартқыштарды шамадан тыс жүктемеу, су мен электр жабдығының арақашықтығын "
        "сақтау. Серверлік және жұмыс станциялары үшін UPS қолдану ұсынылады."
    )
    add_paragraph(
        doc,
        "Өрт қауіпсіздігі: бөлмеде алғашқы өрт сөндіру құралдары (өрт сөндіргіш, "
        "құм, өрт дабылы) болуы тиіс. Қызметкерлер эвакуация жоспарын білуі керек. "
        "Жабдықты түнгі режимде қараусыз қалдырмау және қуат көздерін бақылау – "
        "өрт қаупін төмендетудің базалық шаралары."
    )
    add_paragraph(
        doc,
        "Docker және серверлік қызметтерді іске қосқанда жүйелік логтар мен "
        "ресурс жүктемесін (CPU, RAM, Disk I/O) бақылау керек. Қатты қызу немесе "
        "қуат тұрақсыздығы анықталса, техникалық қызмет көрсету регламенті "
        "бойынша жоспарлы тоқтату жасалады."
    )

    add_h2(doc, "4.3 Ақпараттық қауіпсіздік және деректерді қорғау")
    add_paragraph(
        doc,
        "RussianTrainer жүйесінде ақпараттық қауіпсіздік бірнеше қабатта қарастырылған: "
        "аутентификация (JWT), авторизация (is_admin), кіріс деректерін валидациялау, "
        "құпия кілттерді орта айнымалыларында сақтау, файл ресурстарына "
        "presigned URL арқылы шектеулі уақытқа қолжеткізу."
    )
    add_paragraph(
        doc,
        "JWT access және refresh токендерін бөлек secret-пен қолтаңбалау "
        "токен компрометациясының ықпалын азайтады. Access мерзімі қысқа (15 минут), "
        "сондықтан ұрланған токеннің пайдалы уақыты шектеулі. Refresh токенді "
        "ауыстыру механизмі қосымша қорғау қабатын береді."
    )
    add_paragraph(
        doc,
        "R2 сақтауда тікелей public URL берілмейді; оның орнына 15 минуттық "
        "уақытша сілтеме генерацияланады. Бұл әдіс файл ресурстарын индексация "
        "тәуекелін азайтады және қолжетімділікті бақылауды жеңілдетеді. "
        "Admin операциялары (upload, delete, patch) рөлмен шектелген."
    )
    add_paragraph(
        doc,
        "Ұсынылатын қосымша шаралар: "
        "1) HTTPS-only cookie параметрлері; "
        "2) refresh token rotation және revoke тізімі; "
        "3) админ әрекеттеріне аудит журналы; "
        "4) дерекқор резервтік көшіру; "
        "5) құпия кілттерді периодтық ротация."
    )


def add_conclusion(doc: Document) -> None:
    add_h1(doc, "ҚОРЫТЫНДЫ")
    add_paragraph(
        doc,
        "Дипломдық жоба аясында қазақ мектептері оқушыларына арналған "
        "RussianTrainer веб-платформасының толық функционалдық прототипі әзірленді. "
        "Жоба мақсатына сәйкес жүйе сөздік карточкалар, деңгейлік тестілеу, "
        "грамматика, кітапхана және AI-сұхбат модульдерін бір архитектурада "
        "біріктірді. Нәтижесінде тіл үйренудің жеке траекториясын қолдайтын, "
        "өлшенетін прогресс беретін және практикалық сөйлеуді ынталандыратын "
        "құрал алынды."
    )
    add_paragraph(
        doc,
        "Қойылған міндеттер орындалды: "
        "1) пәндік сала талданып, аналогтармен салыстыру жасалды; "
        "2) функционалдық және бейфункционалдық талаптар нақтыланды; "
        "3) React + TypeScript + Vite, FastAPI, PostgreSQL, SQLAlchemy async, "
        "Cloudflare R2, Groq API негізіндегі технологиялық стек іске асырылды; "
        "4) негізгі алгоритмдер (placement, 3 дұрыс жауап, 20 сөз допуск) кодпен "
        "жүзеге асырылды; "
        "5) пайдаланушы және бағдарламашы нұсқаулығы дайындалды."
    )
    add_paragraph(
        doc,
        "Жүйенің практикалық құндылығы – оқыту процесін жүйелеу және цифрлық "
        "кері байланыс қалыптастыру. XP, achievements, streak сияқты метрикалар "
        "оқушы мотивациясын арттырады. Dynamic test және history талдауы "
        "оқушының нақты әлсіз тұстарын анықтауға мүмкіндік береді. "
        "Кітапхана мен AI модульдері теорияны практикамен байланыстырады."
    )
    add_paragraph(
        doc,
        "Алдағы даму бағыттары: "
        "1) мобильді нұсқа (React Native немесе PWA тереңдету); "
        "2) адаптивті ұсыныс жүйесі (оқушы қателеріне негізделген сөз/грамматика беру); "
        "3) мұғалімге арналған аналитикалық панель (сынып, тақырып, уақыттық динамика); "
        "4) автоматтандырылған тест пакеттері және load testing; "
        "5) қауіпсіздік күшейту (token rotation, audit logs)."
    )
    add_paragraph(
        doc,
        "Қорытындылай келе, RussianTrainer – қазақ аудиториясының ерекшеліктерін "
        "ескеретін, техникалық тұрғыдан заманауи және кеңейтуге дайын веб-шешім. "
        "Жоба білім беру үдерісін цифрландыруға нақты үлес қосып, тілдік "
        "құзыреттілікті қалыптастыруда тиімді құрал ретінде қолданылуға дайын."
    )


def add_sources(doc: Document) -> None:
    add_h1(doc, "ПАЙДАЛАНЫЛҒАН ДЕРЕККӨЗДЕР ТІЗІМІ")
    sources = [
        "1. FastAPI Documentation. URL: https://fastapi.tiangolo.com/",
        "2. FastAPI Security (JWT/OAuth2) Tutorial. URL: https://fastapi.tiangolo.com/tutorial/security/",
        "3. SQLAlchemy 2.0 Documentation (AsyncIO). URL: https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html",
        "4. asyncpg Documentation. URL: https://magicstack.github.io/asyncpg/current/",
        "5. PostgreSQL Documentation. URL: https://www.postgresql.org/docs/",
        "6. React Documentation. URL: https://react.dev/",
        "7. TypeScript Documentation. URL: https://www.typescriptlang.org/docs/",
        "8. Vite Documentation. URL: https://vite.dev/guide/",
        "9. Docker Documentation. URL: https://docs.docker.com/",
        "10. Docker Compose Documentation. URL: https://docs.docker.com/compose/",
        "11. JSON Web Token (JWT), RFC 7519. URL: https://www.rfc-editor.org/rfc/rfc7519",
        "12. python-jose Documentation. URL: https://python-jose.readthedocs.io/",
        "13. passlib Documentation. URL: https://passlib.readthedocs.io/",
        "14. bcrypt Algorithm Information. URL: https://github.com/pyca/bcrypt",
        "15. Groq API Documentation. URL: https://console.groq.com/docs/overview",
        "16. Cloudflare R2 Documentation. URL: https://developers.cloudflare.com/r2/",
        "17. Amazon S3 Presigned URL Concepts. URL: https://docs.aws.amazon.com/AmazonS3/latest/userguide/ShareObjectPreSignedURL.html",
        "18. SQLAlchemy ORM Relationship Patterns. URL: https://docs.sqlalchemy.org/en/20/orm/basic_relationships.html",
        "19. Pydantic v2 Documentation. URL: https://docs.pydantic.dev/latest/",
        "20. Official Python Documentation (asyncio). URL: https://docs.python.org/3/library/asyncio.html",
    ]
    for s in sources:
        add_paragraph(doc, s, first_indent_cm=0.0)


def add_appendices(doc: Document) -> None:
    add_h1(doc, "ҚОСЫМШАЛАР")
    add_h2(doc, "Қосымша А – REST API қысқаша картасы")
    api_lines = [
        "Auth: POST /auth/register, POST /auth/login, POST /auth/logout, POST /auth/refresh",
        "User: GET /users/, GET /users/me, PATCH /users/me, GET /users/me/words, GET /users/me/stats",
        "Cards: GET /cards/, POST /cards/{word_id}/correct, POST /cards/{word_id}/wrong",
        "Words: GET /words/, GET /words/{word_id}, POST /words/",
        "Tests: GET /tests/, GET /tests/{id}, GET /tests/{id}/questions, GET /tests/{id}/progress, POST /tests/{id}/submit, GET /tests/{id}/history, POST /tests/history/bulk",
        "Grammar: GET /grammar/themes, GET /grammar/themes/{theme_id}, GET /grammar/themes/{theme_id}/questions",
        "Books: GET /book/, GET /book/{id}, POST /book/upload, GET /book/{id}/download, GET /book/{id}/image-url, POST /book/image-urls/bulk, PATCH /book/{id}, DELETE /book/{id}",
        "Chat: POST /chat/, GET /chat/history, DELETE /chat/history",
    ]
    for line in api_lines:
        add_paragraph(doc, line, first_indent_cm=0.0)

    add_h2(doc, "Қосымша Ә – ER-логика (кестелер мен өрістер)")
    er_lines = [
        "users(id, email, password, first_name, last_name, level_id, xp, is_admin, created_at)",
        "levels(id, name, description)",
        "words(id, russian, kazakh, level_id)",
        "user_words(user_id, word_id, learned, correct_answers, learned_at)",
        "tests(id, title, description, level_id, question_count, created_at)",
        "questions(id, test_id, word_id, user_id, question_text, created_at)",
        "answers(id, question_id, answer_text, is_correct)",
        "user_answers(id, user_id, test_id, question_id, answer_id, answered_at)",
        "grammar_themes(id, title, text_content, parent_id)",
        "grammar_questions(id, theme_id, question_text, correct_answer, wrong_answer1, wrong_answer2, wrong_answer3)",
        "books(id, title, author, description, year, file_url, image_url, created_at)",
        "chat_messages(id, user_id, role, content, corrected, created_at)",
    ]
    for line in er_lines:
        add_paragraph(doc, line, first_indent_cm=0.0)

    add_h2(doc, "Қосымша Б – Негізгі код фрагменттері (қысқаша)")
    add_paragraph(doc, "1) Access token expiry: 15 минут; refresh token expiry: 7 күн.", first_indent_cm=0.0)
    add_paragraph(doc, "2) Карточка ережесі: correct_answers == 3 -> learned=True, XP жаңарту.", first_indent_cm=0.0)
    add_paragraph(doc, "3) Placement mapping: <20 A1, <40 A2, <60 B1, <80 B2, <90 C1, >=90 C2.", first_indent_cm=0.0)
    add_paragraph(doc, "4) Тест допускы: learned_since_last_test >= 20.", first_indent_cm=0.0)
    add_paragraph(doc, "5) Кітап файлдары үшін presigned URL мерзімі: 900 секунд.", first_indent_cm=0.0)

    add_h2(doc, "Қосымша В – Негізгі экрандар тізімі")
    screens = [
        "Login / Register",
        "Dashboard (деңгей, XP, статистика)",
        "Flashcards (RU↔KZ, progress 3/3)",
        "Tests (список, progress, submit, history review)",
        "Grammar (themes, topic, mini-test)",
        "Books (list, download, admin upload)",
        "AI Assistant (чат тарихы, жауап, түзету)",
        "Profile (achievements, streak, levels)",
    ]
    for s in screens:
        add_paragraph(doc, f"- {s}", first_indent_cm=0.0)


def build_document(output_path: str) -> None:
    doc = Document()
    set_default_style(doc)
    add_title_page(doc)
    add_contents(doc)
    add_intro(doc)
    add_section_1(doc)
    add_section_2(doc)
    add_section_3(doc)
    add_section_4(doc)
    add_conclusion(doc)
    add_sources(doc)
    add_appendices(doc)
    doc.save(output_path)


if __name__ == "__main__":
    build_document("дипломка.docx")
    print("OK: дипломка.docx created")
