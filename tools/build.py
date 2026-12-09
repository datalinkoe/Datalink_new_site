#!/usr/bin/env python3
"""Χτίζει το στατικό site της Datalink.

Τρέξιμο:  python3 tools/build.py
Γράφει τα HTML, sitemap.xml, robots.txt και llms.txt στη ρίζα του repo.

Για το launch: PREVIEW = False (δείτε LAUNCH_CHECKLIST.md).
"""
import json, os, html, datetime, pathlib, re
import blog  # tools/blog.py: άρθρα του blog

# ΜΙΑ ρύθμιση για το launch. True = προεπισκόπηση (noindex, URLs του GitHub Pages).
# False = κανονικό site: χωρίς noindex, canonical/sitemap στο datalink.com.gr, αρχείο CNAME.
PREVIEW = False
# Κίτρινη μπάρα «Προεπισκόπηση» στην κορυφή. Ο Thanos ζήτησε να φύγει (8/12/2026). Το noindex μένει μέχρι το launch.
SHOW_PREVIEW_BANNER = False
PREVIEW_URL = "https://datalinkoe.github.io/Datalink_new_site"
FINAL_URL = "https://datalink.com.gr"
SITE_URL = PREVIEW_URL if PREVIEW else FINAL_URL
MARS_WIKI = "https://mars-wiki.datalink.com.gr/"
# Επισκεψιμότητα: Cloudflare Web Analytics (δωρεάν, χωρίς cookies, άρα χωρίς μήνυμα συγκατάθεσης).
# Βάλτε εδώ το token από dash.cloudflare.com > Web Analytics > Add a site. Ενεργό μόνο όταν PREVIEW = False.
CF_ANALYTICS_TOKEN = "237dd013d2bc477b84de5473a18c1f9d"
ANALYTICS_ON = bool(CF_ANALYTICS_TOKEN) and not PREVIEW
# Google Analytics 4: Measurement ID (G-XXXXXXXXXX). Φορτώνει ΜΟΝΟ αν ο επισκέπτης πατήσει «Αποδοχή»
# στη μπάρα cookies. Με κενό ID ή PREVIEW = True δεν υπάρχει ούτε μπάρα ούτε cookies.
GA4_ID = ""
GA_ON = bool(GA4_ID) and not PREVIEW
# Επαλήθευση ιδιοκτησίας στο Google Search Console και στο Bing Webmaster Tools (μόνο ο κωδικός του content="...").
GOOGLE_SITE_VERIFICATION = ""
BING_SITE_VERIFICATION = ""
TODAY = datetime.date.today().isoformat()

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICONS = json.loads((ROOT / "tools" / "icons.json").read_text(encoding="utf-8"))

PHONE_DISPLAY = "210 213 6377"
PHONE_TEL = "+302102136377"
EMAIL = "info@datalink.com.gr"
ADDRESS = "Κουρτίου 11-15, Γαλάτσι"
MAPS = "https://www.google.com/maps/search/?api=1&query=" + "%CE%9A%CE%BF%CF%85%CF%81%CF%84%CE%AF%CE%BF%CF%85+11-15+%CE%93%CE%B1%CE%BB%CE%AC%CF%84%CF%83%CE%B9"
GEMI = "0009322001000"
# Ωράριο: αλλάζει μόνο εδώ (κείμενο για τις σελίδες, και η ίδια πληροφορία για το Google)
HOURS = "Δευτέρα έως Παρασκευή, 09:00–18:00"
HOURS_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
HOURS_OPEN, HOURS_CLOSE = "09:00", "18:00"
SOCIAL = {
    "LinkedIn": "https://www.linkedin.com/company/datalink-oe",
    "Facebook": "https://www.facebook.com/DataLink-1638858983042199",
    "YouTube": "https://www.youtube.com/channel/UC_vsM9tHXE74BGXLa-86OfQ",
    "Instagram": "https://www.instagram.com/datalink.com.gr/",
}


def ico(name, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


def esc(s):
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- content
SOLUTIONS = [
    # slug, icon, title, short, card text
    ("erp", "layers", "ERP SoftOne", "Εμπορική διαχείριση, λογιστική και μισθοδοσία σε ένα σύστημα.",
     "Εμπορική και οικονομική διαχείριση, αποθήκη, παραγωγή, λογιστική και μισθοδοσία στο SoftOne ERP."),
    ("crm", "users", "CRM", "Πελάτες, ευκαιρίες, προσφορές και ενέργειες σε ένα σημείο.",
     "Επαφές, ενέργειες πωλήσεων, προσφορές, υπενθυμίσεις και σύνδεση με το τηλεφωνικό κέντρο."),
    ("cloud", "cloud", "Cloud ERP", "Το SoftOne Cloud ERP σε Microsoft Azure, χωρίς δικό σας server.",
     "Το SoftOne Cloud ERP τρέχει στα data centers της Microsoft. Δουλεύετε από παντού, χωρίς server στο γραφείο."),
    ("mydata-ilektroniki-timologisi", "file-check", "myDATA & ηλεκτρονική τιμολόγηση", "Σύνδεση με την ΑΑΔΕ και ηλεκτρονικά τιμολόγια.",
     "Διαβίβαση στο myDATA με το ECOS myDATA της SoftOne και υπηρεσία ηλεκτρονικής τιμολόγησης."),
    ("mars", "chart-column", "MARS: αναφορές για SoftOne", "Το δικό μας σύστημα αναφορών, πάνω στα δεδομένα του SoftOne.",
     "Το σύστημα αναφορών που φτιάξαμε εμείς. Φέτος δίπλα στο πέρυσι, drill-down, Excel, PDF και AI Assistant."),
    ("eshop-b2b", "shopping-cart", "E-shop & B2B", "Σύνδεση e-shop με το SoftOne και B2B για χονδρική.",
     "Γέφυρα WooCommerce με SoftOne για απόθεμα, παραγγελίες και πελάτες, και B2B καταστήματα για χονδρική."),
    ("lianiki", "store", "Λιανική & ταμεία", "Ταμεία, καταστήματα και κεντρικό, συγχρονισμένα με το ERP.",
     "Ταμεία που μιλούν με το SoftOne ERP, ανταλλαγή δεδομένων μεταξύ καταστημάτων και κάρτα πελάτη."),
    ("web-mobile", "monitor-smartphone", "Web & mobile εφαρμογές", "Πρόσβαση στο SoftOne από browser, κινητό και tablet.",
     "Web και mobile εφαρμογές για όσους δουλεύουν εκτός γραφείου, και κατασκευή ιστοσελίδων."),
]
SOL = {s[0]: s for s in SOLUTIONS}

INDUSTRIES = [
    ("viomihania", "factory", "Βιομηχανία & φαρμακοβιομηχανία"),
    ("trofima", "croissant", "Τρόφιμα, κρέατα, αρτοποιεία & ζαχαροπλαστεία"),
    ("lianiki", "shopping-basket", "Λιανική, supermarket & βιβλιοπωλεία"),
    ("service", "wrench", "Service, ανταλλακτικά & συντήρηση εγκαταστάσεων"),
]

FAQ_HOME = [
    ("Τι κάνει η Datalink;",
     "Η Datalink είναι εταιρεία μηχανογράφησης επιχειρήσεων στην Αθήνα (Γαλάτσι), ενεργή από το 2002. Εγκαθιστά, παραμετροποιεί και υποστηρίζει το ERP της SoftOne και τις εφαρμογές γύρω του: CRM, cloud, myDATA και ηλεκτρονική τιμολόγηση, e-shop και B2B, λιανική. Έχει φτιάξει και το δικό της σύστημα αναφορών για SoftOne, το MARS."),
    ("Με ποιο ERP δουλεύετε;",
     "Με το ERP της SoftOne. Η Datalink είναι συνεργάτης της SoftOne από το 2005 και ήταν από τους πρώτους της συνεργάτες."),
    ("Μπορώ να έχω το ERP στο cloud;",
     "Ναι. Το SoftOne Cloud ERP τρέχει στα data centers της Microsoft (Azure), οπότε δεν χρειάζεστε δικό σας server και δουλεύετε από οπουδήποτε με σύνδεση στο internet."),
    ("Βοηθάτε με το myDATA και την ηλεκτρονική τιμολόγηση;",
     "Ναι. Συνδέουμε την επιχείρησή σας με την ΑΑΔΕ μέσω των υπηρεσιών της SoftOne (ECOS myDATA και ηλεκτρονική τιμολόγηση) και ρυθμίζουμε το ERP ώστε τα παραστατικά να διαβιβάζονται σωστά."),
    ("Τι είναι το MARS;",
     "Το MARS (My Advanced Reporting System) είναι σύστημα αναφορών για το SoftOne που ανέπτυξε η Datalink. Φτιάχνετε και αλλάζετε μόνοι σας αναφορές, βλέπετε φέτος δίπλα στο πέρυσι, κάνετε drill-down και βγάζετε Excel ή PDF, από τον browser."),
    ("Πώς γίνεται η υποστήριξη;",
     "Με τηλέφωνο και με απομακρυσμένη σύνδεση (AnyDesk). Ο τεχνικός λύνει το πρόβλημα χωρίς να χρειάζεται επίσκεψη στο γραφείο σας."),
    ("Είστε πιστοποιημένοι;",
     "Ναι. Η Datalink έχει σύστημα διαχείρισης ποιότητας ISO 9001:2015, πιστοποιημένο από την TÜV Hellas, για εγκατάσταση, παραμετροποίηση και υποστήριξη συστημάτων μηχανογράφησης."),
]


# ---------------------------------------------------------------- layout
NAV = [
    ("", "Αρχική"),
    ("luseis/", "Λύσεις"),
    ("kladoi/", "Κλάδοι"),
    ("mars/", "MARS"),
    ("ypostiriksi/", "Υποστήριξη"),
    ("etaireia/", "Η εταιρεία"),
    ("blog/", "Blog"),
    ("epikoinonia/", "Επικοινωνία"),
]


# Αγγλική έκδοση: αντιστοιχία ελληνικών και αγγλικών σελίδων (για hreflang και τον διακόπτη γλώσσας)
EN_MAP = {"": "en/", "luseis/": "en/solutions/", "mars/": "en/mars/", "etaireia/": "en/about/", "epikoinonia/": "en/contact/"}
EL_MAP = {v: k for k, v in EN_MAP.items()}
NAV_EN = [("en/", "Home"), ("en/solutions/", "Solutions"), ("en/mars/", "MARS"), ("en/about/", "About"), ("en/contact/", "Contact")]
HOURS_EN = "Monday to Friday, 09:00–18:00"
UI = {
    "el": dict(html="el", locale="el_GR", skip="Μετάβαση στο περιεχόμενο", home="Αρχική", crumbs="Διαδρομή", brand="Datalink, αρχική σελίδα",
               menu="Κύριο μενού", call="Καλέστε μας στο", open_menu="Άνοιγμα μενού", close_menu="Κλείσιμο μενού",
               about_foot="Μηχανογράφηση επιχειρήσεων από το 2002. Συνεργάτης της SoftOne από το 2005, με πιστοποίηση ISO 9001:2015.",
               solutions="Λύσεις", contact="Επικοινωνία", quick="Γρήγορη επικοινωνία", call_btn="Κλήση", msg_btn="Μήνυμα",
               gemi="Αρ. ΓΕΜΗ", hours=HOURS, switch_label="English", switch_short="EN", switch_lang="en",
               cc_text="Με την άδειά σας χρησιμοποιούμε το Google Analytics, που βάζει cookies, για να βλέπουμε πώς χρησιμοποιείται το site. Αν το αρνηθείτε, το site δουλεύει κανονικά.",
               cc_more="Περισσότερα", cc_no="Απόρριψη", cc_yes="Αποδοχή", cc_settings="Ρυθμίσεις cookies",
               note_ga="Google Analytics μόνο με τη συγκατάθεσή σας.", note_clean="Χωρίς cookies και χωρίς διαφημιστικά scripts."),
    "en": dict(html="en", locale="en_GB", skip="Skip to content", home="Home", crumbs="Breadcrumb", brand="Datalink, home page",
               menu="Main menu", call="Call us on", open_menu="Open menu", close_menu="Close menu",
               about_foot="Business software since 2002. SoftOne partner since 2005, ISO 9001:2015 certified.",
               solutions="Solutions", contact="Contact", quick="Quick contact", call_btn="Call", msg_btn="Message",
               gemi="GEMI no.", hours=HOURS_EN, switch_label="Ελληνικά", switch_short="ΕΛ", switch_lang="el",
               cc_text="With your permission we use Google Analytics, which sets cookies, to see how the site is used. If you decline, the site works normally.",
               cc_more="More", cc_no="Decline", cc_yes="Accept", cc_settings="Cookie settings",
               note_ga="Google Analytics only with your consent.", note_clean="No cookies and no advertising scripts."),
}


def org_schema():
    return {
        "@type": ["Organization", "LocalBusiness", "ProfessionalService"],
        "@id": FINAL_URL + "/#org",
        "name": "Datalink",
        "alternateName": "DataLink",
        "url": FINAL_URL + "/",
        "logo": SITE_URL + "/assets/datalink-logo.png",
        "image": SITE_URL + "/assets/og-image.png",
        "description": "Μηχανογράφηση επιχειρήσεων από το 2002. Εγκατάσταση, παραμετροποίηση και υποστήριξη SoftOne ERP, CRM, Cloud, myDATA, e-shop/B2B, και το σύστημα αναφορών MARS.",
        "foundingDate": "2002-05",
        "telephone": PHONE_TEL,
        "openingHours": "Mo-Fr " + HOURS_OPEN + "-" + HOURS_CLOSE,
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": HOURS_DAYS, "opens": HOURS_OPEN, "closes": HOURS_CLOSE}],
        "address": {"@type": "PostalAddress", "streetAddress": "Κουρτίου 11-15", "postalCode": "111 46", "addressLocality": "Γαλάτσι", "addressRegion": "Αττική", "addressCountry": "GR"},
        "areaServed": {"@type": "Country", "name": "Ελλάδα"},
        "knowsAbout": ["SoftOne", "Soft1 ERP", "ERP", "CRM", "Cloud ERP", "Microsoft Azure", "myDATA", "Ηλεκτρονική τιμολόγηση", "Business Intelligence", "WooCommerce", "B2B", "Μηχανογράφηση επιχειρήσεων"],
        "award": "Excellence in Customer Service, SoftOne, 2017",
        "hasCredential": {"@type": "EducationalOccupationalCredential", "credentialCategory": "certification", "name": "ISO 9001:2015", "recognizedBy": {"@type": "Organization", "name": "TÜV Hellas"}},
        "identifier": {"@type": "PropertyValue", "propertyID": "ΓΕΜΗ", "value": GEMI},
        "sameAs": list(SOCIAL.values()),
        "owns": {"@id": "https://mars-wiki.datalink.com.gr/#mars"},
    }


# ---------------------------------------------------------------- εμφάνιση (θέματα)
# Οδηγός: THEMES.md. Ένα θέμα = μια γραμμή εδώ + ένα αρχείο assets/themes/<id>.css.
# Ο επισκέπτης διαλέγει θέμα και μέγεθος από το «Aa». Η επιλογή μένει στον browser
# (localStorage «dl-look»), δεν είναι cookie και δεν στέλνεται πουθενά.
# Το μικρό script στο <head> τρέχει πριν το CSS, ώστε η σελίδα να ανοίγει κατευθείαν σωστά.
#   id:     όνομα αρχείου CSS και τιμή του data-theme
#   layout: "page" (μία σελίδα) ή "tabs" (η αρχική σε καρτέλες)
#   color:  χρώμα της γραμμής του browser στο κινητό
THEMES = [
    dict(id="modern", el="Μοντέρνο", en="Modern", layout="page", color="#1b4fb8"),   # προεπιλογή (πρώτο)
    dict(id="corp", el="Εταιρικό", en="Corporate", layout="page", color="#0f2340"),
    dict(id="tech", el="Τεχνολογικό", en="Tech", layout="tabs", color="#0a1118"),
    dict(id="simple", el="Κλασικό", en="Classic", layout="page", color="#ffffff"),
]
# Εποχικά: μπαίνουν ΠΑΝΩ από όποιο θέμα έχει ο επισκέπτης και αλλάζουν μόνα τους κάθε χρονιά.
# Οι ημερομηνίες ελέγχονται στον browser, άρα δεν χρειάζεται build για να αλλάξει η εποχή.
# Οι γιορτές (holiday=True) έχουν προτεραιότητα από τις 4 εποχές.
# Κανόνες: ("fixed", "ΜΜ-ΗΗ", "ΜΜ-ΗΗ") ίδιες μέρες κάθε χρόνο (μπορεί να περνά την αλλαγή χρόνου)
#          ("easter", από, έως)       μέρες πριν/μετά το Ορθόδοξο Πάσχα, που υπολογίζεται για κάθε χρονιά
# Ο επισκέπτης διαλέγει στο «Aa»: Αυτόματα (προεπιλογή), Χωρίς, ή μία συγκεκριμένη.
# Προεπισκόπηση οποτεδήποτε: ?season=<id>. Οδηγός: THEMES.md
SEASONS = [
    dict(id="christmas", el="Χριστούγεννα", en="Christmas", holiday=True, rule=("fixed", "12-15", "12-31"),
         greet_el="Καλά Χριστούγεννα από την ομάδα της Datalink.", greet_en="Merry Christmas from the Datalink team."),
    dict(id="newyear", el="Πρωτοχρονιά", en="New Year", holiday=True, rule=("fixed", "01-01", "01-06"),
         greet_el="Καλή και δημιουργική χρονιά από την ομάδα της Datalink.", greet_en="Happy New Year from the Datalink team."),
    dict(id="easter", el="Πάσχα", en="Easter", holiday=True, rule=("easter", -7, 7),  # Κυριακή των Βαΐων έως Κυριακή του Θωμά
         greet_el="Καλό Πάσχα και χρόνια πολλά από την ομάδα της Datalink.", greet_en="Happy Easter from the Datalink team."),
    dict(id="spring", el="Άνοιξη", en="Spring", rule=("fixed", "03-01", "05-31")),
    dict(id="summer", el="Καλοκαίρι", en="Summer", rule=("fixed", "06-01", "08-31")),
    dict(id="autumn", el="Φθινόπωρο", en="Autumn", rule=("fixed", "09-01", "11-30")),
    dict(id="winter", el="Χειμώνας", en="Winter", rule=("fixed", "12-01", "02-29")),
]
DENSITY = [("compact", "Συμπαγές", "Compact"), ("normal", "Κανονικό", "Standard"), ("comfy", "Άνετο", "Large")]

_look_cfg = json.dumps({
    "t": [t["id"] for t in THEMES], "L": {t["id"]: t["layout"] for t in THEMES}, "C": {t["id"]: t["color"] for t in THEMES},
    "S": [[x["id"], *x["rule"]] for x in sorted(SEASONS, key=lambda x: not x.get("holiday"))],
}, separators=(",", ":"))
# Τρέχει στο <head>, πριν το CSS (χωρίς «αναβόσβημα»). Βάζει data-theme, data-density, data-layout, data-season.
# c.auto = η εποχή που ισχύει σήμερα (τη δείχνει το «Aa»). Ορθόδοξο Πάσχα: αλγόριθμος Meeus (Ιουλιανό) + 13 μέρες.
LOOK_HEAD_JS = ("(function(){var d=document.documentElement,c=window.DL_LOOK=" + _look_cfg + ",s={},q=location.search,m,"
    "n=new Date(),p=function(x){return(x<10?'0':'')+x},md=p(n.getMonth()+1)+'-'+p(n.getDate()),"
    "ea=function(y){var a=y%4,b=y%7,k=y%19,e=(19*k+15)%30,f=(2*a+4*b-e+34)%7,t=new Date(y,Math.floor((e+f+114)/31)-1,(e+f+114)%31+14);return t},"
    "day=function(t){return Math.round(new Date(t.getFullYear(),t.getMonth(),t.getDate())/864e5)};"
    "try{s=JSON.parse(localStorage.getItem('dl-look')||'{}')||{}}catch(e){}"
    "m=q.match(/[?&]theme=([a-z0-9-]+)/);var t=m?m[1]:s.t;if(c.t.indexOf(t)>-1)d.setAttribute('data-theme',t);"
    "if(/^(compact|normal|comfy)$/.test(s.d))d.setAttribute('data-density',s.d);"
    "d.setAttribute('data-layout',c.L[d.getAttribute('data-theme')]||'page');"
    "c.ids=c.S.map(function(x){return x[0]});"
    "c.auto=(c.S.filter(function(x){if(x[1]==='easter'){var g=day(n)-day(ea(n.getFullYear()));return g>=x[2]&&g<=x[3]}"
    "return x[2]<=x[3]?(md>=x[2]&&md<=x[3]):(md>=x[2]||md<=x[3])})[0]||[''])[0];"
    "m=q.match(/[?&]season=([a-z0-9-]+)/);var w=m?m[1]:(s.s||'auto');if(w==='auto')w=c.auto;"
    "if(c.ids.indexOf(w)>-1)d.setAttribute('data-season',w);})();")
THEMES_CSS_FILES = sorted((ROOT / "assets" / "themes").glob("*.css"))


def build_themes_css():
    """Ενώνει τα assets/themes/*.css σε ένα αρχείο (ένα αίτημα στον browser)."""
    out = "/* Παραγόμενο από το tools/build.py. Μην το αλλάζετε: αλλάξτε τα assets/themes/*.css */\n"
    out += "\n".join(f.read_text(encoding="utf-8") for f in THEMES_CSS_FILES)
    (ROOT / "assets" / "themes.css").write_text(out, encoding="utf-8")


def look_html(lang):
    en = lang == "en"
    lbl = ("Appearance", "Theme", "Size", "Saved on this device only.", "Season", "Automatic", "None") if en else \
          ("Εμφάνιση", "Θέμα", "Μέγεθος", "Μένει μόνο σε αυτή τη συσκευή.", "Εποχή", "Αυτόματα", "Χωρίς")
    th = "".join(f'<label><input type="radio" name="dl-t" value="{t["id"]}"{" checked" if i == 0 else ""}> {t["en" if en else "el"]}</label>'
                 for i, t in enumerate(THEMES))
    de = "".join(f'<label><input type="radio" name="dl-d" value="{k}"{" checked" if k == "normal" else ""}> {e if en else g}</label>'
                 for k, g, e in DENSITY)
    se = (f'<fieldset><legend>{lbl[4]}</legend><select name="dl-s" class="look-select" aria-label="{lbl[4]}">'
          f'<option value="auto">{lbl[5]}</option><option value="off">{lbl[6]}</option>'
          + "".join(f'<option value="{x["id"]}">{x["en" if en else "el"]}</option>' for x in SEASONS) + '</select></fieldset>')
    greet = "".join(f'<p class="season-bar" data-season-bar="{x["id"]}" hidden>{esc(x["greet_en" if en else "greet_el"])}</p>' for x in SEASONS if x.get("holiday"))
    return (f'<details class="look"><summary title="{lbl[0]}"><span aria-hidden="true">Aa</span><span class="sr-only">{lbl[0]}</span></summary>'
            f'<div class="look-pop"><fieldset><legend>{lbl[1]}</legend>{th}</fieldset>'
            f'<fieldset><legend>{lbl[2]}</legend>{de}</fieldset>{se}<p class="look-note">{lbl[3]}</p></div></details>'), greet


# Σημαίες για την αλλαγή γλώσσας (inline SVG: τα emoji σημαίας δεν φαίνονται στα Windows)
FLAGS = {
    "el": '<svg class="flag" viewBox="0 0 27 18" width="21" height="14" preserveAspectRatio="xMidYMid slice" focusable="false">'
          '<rect width="27" height="18" fill="#0d5eaf"/>'
          '<path d="M0 3h27M0 7h27M0 11h27M0 15h27" stroke="#fff" stroke-width="2"/>'
          '<rect width="10" height="10" fill="#0d5eaf"/>'
          '<path d="M5 0v10M0 5h10" stroke="#fff" stroke-width="2"/></svg>',
    "en": '<svg class="flag" viewBox="0 0 60 30" width="21" height="14" preserveAspectRatio="xMidYMid slice" focusable="false">'
          '<clipPath id="fl-uk-t"><path d="M30 15h30v15zv15H0zH0V0zV0h30z"/></clipPath>'
          '<rect width="60" height="30" fill="#012169"/>'
          '<path d="M0 0l60 30m0-30L0 30" stroke="#fff" stroke-width="6"/>'
          '<path d="M0 0l60 30m0-30L0 30" clip-path="url(#fl-uk-t)" stroke="#c8102e" stroke-width="4"/>'
          '<path d="M30 0v30M0 15h60" stroke="#fff" stroke-width="10"/>'
          '<path d="M30 0v30M0 15h60" stroke="#c8102e" stroke-width="6"/></svg>',
}

def page(path, title, desc, body, *, h1_hero=None, crumbs=None, schema=None, og_type="website", article_meta=None):
    lang = "en" if path.startswith("en/") else "el"
    T = UI[lang]
    home_path = "en/" if lang == "en" else ""
    """path: '' for home, 'luseis/erp/' etc."""
    depth = path.count("/")
    pre = "../" * depth if depth else ""
    canon = SITE_URL + "/" + path

    def u(p):
        return (pre + p) or "./"

    nav_html = "".join(
        f'<a href="{u(p)}"{" aria-current=\"page\"" if (p == path or (p and path.startswith(p))) else ""}>{esc(t)}</a>'
        for p, t in (NAV_EN[1:] if lang == "en" else NAV[1:])
    )
    # διακόπτης γλώσσας και hreflang
    other = (EL_MAP.get(path, "") if lang == "en" else EN_MAP.get(path, "en/"))
    switch_html = f'<a class="lang-switch" href="{u(other)}" hreflang="{T["switch_lang"]}" lang="{T["switch_lang"]}" title="{T["switch_label"]}"><span aria-hidden="true">{FLAGS[T["switch_lang"]]}{T["switch_short"]}</span><span class="sr-only">{T["switch_label"]}</span></a>'
    pair = (EL_MAP.get(path), path) if lang == "en" else (path, EN_MAP.get(path))
    hreflang = ""
    if pair[0] is not None and pair[1] is not None:
        hreflang = (f'<link rel="alternate" hreflang="el" href="{SITE_URL}/{pair[0]}">\n'
                    f'<link rel="alternate" hreflang="en" href="{SITE_URL}/{pair[1]}">\n'
                    f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/{pair[0]}">\n')
    graph = [org_schema(), {
        "@type": "WebSite", "@id": FINAL_URL + "/#site", "url": FINAL_URL + "/", "name": "Datalink", "inLanguage": "el", "publisher": {"@id": FINAL_URL + "/#org"}
    }, {
        "@type": "WebPage", "@id": canon + "#page", "url": canon, "name": title, "description": desc, "inLanguage": lang,
        "isPartOf": {"@id": FINAL_URL + "/#site"}, "about": {"@id": FINAL_URL + "/#org"}, "dateModified": TODAY,
    }]
    if crumbs:
        home_path = "en/" if lang == "en" else ""
        items = [{"@type": "ListItem", "position": 1, "name": T["home"], "item": SITE_URL + "/" + home_path}]
        for i, (p, t) in enumerate(crumbs, start=2):
            items.append({"@type": "ListItem", "position": i, "name": t, "item": SITE_URL + "/" + p})
        graph.append({"@type": "BreadcrumbList", "itemListElement": items})
    if schema:
        graph.extend(schema)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))

    crumbs_html = ""
    if crumbs:
        lis = f'<li><a href="{u(home_path)}">{T["home"]}</a></li>' + "".join(
            (f'<li><a href="{u(p)}">{esc(t)}</a></li>' if i < len(crumbs) - 1 else f'<li aria-current="page">{esc(t)}</li>')
            for i, (p, t) in enumerate(crumbs))
        crumbs_html = f'<nav class="crumbs" aria-label="{T["crumbs"]}"><ol>{lis}</ol></nav>'

    body = body.replace("{{ROOT}}", pre).replace("{{CRUMBS}}", crumbs_html)
    robots = "noindex, follow" if PREVIEW else "index, follow, max-image-preview:large"
    verify = (f'<meta name="google-site-verification" content="{esc(GOOGLE_SITE_VERIFICATION)}">\n' if GOOGLE_SITE_VERIFICATION else "") + \
             (f'<meta name="msvalidate.01" content="{esc(BING_SITE_VERIFICATION)}">\n' if BING_SITE_VERIFICATION else "")
    analytics = (f"<script defer src=\"https://static.cloudflareinsights.com/beacon.min.js\" data-cf-beacon='{{\"token\": \"{esc(CF_ANALYTICS_TOKEN)}\"}}'></script>\n") if ANALYTICS_ON else ""
    if GA_ON:
        gid = esc(GA4_ID)
        analytics += f'''<div id="cc" class="cc" role="dialog" aria-label="Cookies" hidden>
<p>{T["cc_text"]} <a href="{u("aporrito/")}#cookies">{T["cc_more"]}</a></p>
<div class="cc-btns"><button type="button" class="btn btn-dark btn-sm" data-cc="no">{T["cc_no"]}</button><button type="button" class="btn btn-dark btn-sm" data-cc="yes">{T["cc_yes"]}</button></div>
</div>
<script>
(function(){{var K='dl-consent',ID='{gid}',c=document.getElementById('cc'),v=null;
window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}window.gtag=gtag;
gtag('consent','default',{{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied'}});
function load(){{gtag('consent','update',{{analytics_storage:'granted'}});if(window.__ga)return;window.__ga=1;
var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+ID;document.head.appendChild(s);
gtag('js',new Date());gtag('config',ID);}}
function wipe(){{gtag('consent','update',{{analytics_storage:'denied'}});var h=location.hostname,ds=['',h,'.'+h,'.'+h.replace(/^www\\./,'')];
document.cookie.split(';').forEach(function(x){{var n=x.split('=')[0].trim();if(/^_ga/.test(n))ds.forEach(function(d){{document.cookie=n+'=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/'+(d?';domain='+d:'');}});}});}}
try{{v=localStorage.getItem(K);}}catch(e){{}}
if(v==='yes')load();else if(v!=='no')c.hidden=false;
c.addEventListener('click',function(e){{var a=e.target.getAttribute&&e.target.getAttribute('data-cc');if(!a)return;
try{{localStorage.setItem(K,a);}}catch(x){{}}c.hidden=true;if(a==='yes')load();else wipe();}});
document.querySelectorAll('[data-cc-open]').forEach(function(b){{b.addEventListener('click',function(){{c.hidden=false;c.querySelector('[data-cc=no]').focus();}});}});}})();
</script>
'''
    cookie_link = '<li><button type="button" class="linkbtn" data-cc-open>{T["cc_settings"]}</button></li>' if GA_ON else ""
    foot_note = T["note_ga"] if GA_ON else T["note_clean"]
    banner = ('<aside class="preview-banner" aria-label="Προεπισκόπηση">Προεπισκόπηση του νέου site της Datalink. Το επίσημο site παραμένει το '
              '<a href="https://datalink.com.gr" style="color:inherit">datalink.com.gr</a>.</aside>') if (PREVIEW and SHOW_PREVIEW_BANNER) else ""
    if lang == "en":
        sol_links = "".join(f'<li><a href="{u("en/solutions/")}#{s[0]}">{esc(t)}</a></li>' for s, t in zip([x for x in SOLUTIONS if x[0] != "mars"], SOL_EN_NAMES))
        company_links = "".join(f'<li><a href="{u(p)}">{t}</a></li>' for p, t in NAV_EN[1:]) + \
            f'<li><a href="{u("aporrito/")}" hreflang="el">Privacy &amp; cookies (in Greek)</a></li>{cookie_link}'
    else:
        sol_links = "".join(f'<li><a href="{u("luseis/" + s[0] + "/")}">{esc(s[2])}</a></li>' for s in SOLUTIONS if s[0] != "mars")
        company_links = f'''
          <li><a href="{u("etaireia/")}">Η εταιρεία</a></li>
          <li><a href="{u("kladoi/")}">Κλάδοι</a></li>
          <li><a href="{u("ypostiriksi/")}">Υποστήριξη</a></li>
          <li><a href="{u("blog/")}">Blog</a></li>
          <li><a href="{u("epikoinonia/")}">Επικοινωνία</a></li>
          <li><a href="{u("demo/")}">Ζητήστε επίδειξη</a></li>
          <li><a href="{u("karriera/")}">Καριέρα</a></li>
          <li><a href="{u("aporrito/")}">Πολιτική απορρήτου &amp; cookies</a></li>{cookie_link}
        '''
    look_sw, look_greet = look_html(lang)
    year = datetime.date.today().year
    article_tags = ""
    if article_meta:
        pub, mod, section = article_meta
        article_tags = (f'\n<meta property="article:published_time" content="{pub}">'
                        f'\n<meta property="article:modified_time" content="{mod}">'
                        f'\n<meta property="article:section" content="{esc(section)}">')

    return f'''<!DOCTYPE html>
<html lang="{T["html"]}" data-theme="{THEMES[0]["id"]}" data-density="normal">
<head>
<meta charset="utf-8">
<script>{LOOK_HEAD_JS}</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
{verify}
<link rel="canonical" href="{canon}">
{hreflang}
<meta name="theme-color" content="{THEMES[0]["color"]}">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="{T["locale"]}">
<meta property="og:site_name" content="Datalink">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">{article_tags}
<meta property="og:image" content="{SITE_URL}/assets/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{u("assets/favicon.svg")}" type="image/svg+xml">
<link rel="icon" href="{u("assets/favicon-32.png")}" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{u("assets/apple-touch-icon.png")}">
<link rel="preload" href="{u("assets/fonts/inter-greek-wght-normal.woff2")}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{u("assets/site.css")}">
<link rel="stylesheet" href="{u("assets/themes.css")}">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="skip" href="#main">{T["skip"]}</a>
{banner}
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{u(home_path)}" aria-label="{T["brand"]}"><img src="{u("assets/datalink-logo.png")}" alt="Datalink" width="458" height="123"></a>
    <nav class="nav" id="nav" aria-label="{T["menu"]}">{nav_html}</nav>
    {switch_html}
    {look_sw}
    <div class="header-cta">
      <a class="btn btn-primary btn-sm" href="tel:{PHONE_TEL}" aria-label="{T["call"]} {PHONE_DISPLAY}">{ico("phone")}<span class="btn-call-text">{PHONE_DISPLAY}</span></a>
    </div>
    <button class="burger" type="button" aria-controls="nav" aria-expanded="false" aria-label="{T["open_menu"]}">{ico("menu")}</button>
  </div>
</header>
{look_greet}
<main id="main"{' data-page="home"' if path in ("", "en/") else ""}>
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="foot-logo" href="{u("en/" if lang == "en" else "")}"><img src="{u("assets/datalink-logo.png")}" alt="Datalink" width="458" height="123" loading="lazy"></a>
        <p>{T["about_foot"]}</p>
        <div class="social">{"".join(f'<a href="{v}" rel="noopener">{k}</a>' for k, v in SOCIAL.items())}</div>
      </div>
      <div>
        <h2>{T["solutions"]}</h2>
        <ul>{sol_links}<li><a href="{u("en/mars/" if lang == "en" else "mars/")}">MARS</a></li></ul>
      </div>
      <div>
        <h2>Datalink</h2>
        <ul>{company_links}</ul>
      </div>
      <div>
        <h2>{T["contact"]}</h2>
        <ul>
          <li><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></li>
          <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
          <li><a href="{MAPS}" rel="noopener">{ADDRESS}</a></li>
          <li>{T["hours"]}</li>
        </ul>
      </div>
    </div>
    <div class="foot-bottom">
      <span>© {year} Datalink · {T["gemi"]} {GEMI}</span>
      <span>{foot_note}</span>
    </div>
  </div>
</footer>
<div class="callbar" role="navigation" aria-label="{T["quick"]}">
  <a class="btn btn-primary" href="tel:{PHONE_TEL}">{ico("phone")} {T["call_btn"]}</a>
  <a class="btn btn-dark" href="{u("en/contact/" if lang == "en" else "epikoinonia/")}">{ico("mail")} {T["msg_btn"]}</a>
</div>
<script>
(function(){{var b=document.querySelector('.burger'),n=document.getElementById('nav');if(!b)return;
b.addEventListener('click',function(){{var o=document.body.classList.toggle('nav-open');b.setAttribute('aria-expanded',o);b.setAttribute('aria-label',o?'{T["close_menu"]}':'{T["open_menu"]}');}});
n.addEventListener('click',function(e){{if(e.target.tagName==='A'){{document.body.classList.remove('nav-open');b.setAttribute('aria-expanded','false');}}}});
document.addEventListener('keydown',function(e){{if(e.key==='Escape'){{document.body.classList.remove('nav-open');b.setAttribute('aria-expanded','false');}}}});}})();
</script>
<script src="{u("assets/look.js")}" defer></script>
{analytics}</body>
</html>
'''


def cta_band(title="Ας δούμε τι χρειάζεται η επιχείρησή σας",
             text="Πείτε μας πώς δουλεύετε σήμερα. Θα σας δείξουμε στην πράξη τι αλλάζει με το SoftOne και το MARS."):
    return f'''<section><div class="wrap"><div class="cta">
<div><h2>{title}</h2><p>{text}</p></div>
<div class="btn-row"><a class="btn btn-primary" href="tel:{PHONE_TEL}">{ico("phone")} {PHONE_DISPLAY}</a><a class="btn btn-light" href="{{{{ROOT}}}}epikoinonia/">Γράψτε μας {ico("arrow-right")}</a></div>
</div></div></section>'''


def faq_html(items):
    return '<div class="faq">' + "".join(
        f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in items) + "</div>"


def faq_schema(items):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def sol_cards(exclude=None, root="{{ROOT}}"):
    out = []
    for slug, icon, title, short, text in SOLUTIONS:
        if slug == exclude:
            continue
        href = f"{root}mars/" if slug == "mars" else f"{root}luseis/{slug}/"
        feat = " feature" if slug == "mars" else ""
        tag = '<span class="tag">Δικό μας προϊόν</span>' if slug == "mars" else ""
        out.append(f'<a class="card{feat}" href="{href}"><div class="card-ico{" o" if slug == "mars" else ""}">{ico(icon)}</div>{tag}<h3>{esc(title)}</h3><p>{esc(text)}</p><span class="more">Περισσότερα {ico("arrow-right")}</span></a>')
    return "".join(out)


HERO_ART = '''<svg viewBox="0 0 460 400" role="img" aria-label="Δεδομένα που συνδέονται: το σύμβολο της Datalink πάνω σε οθόνη αναφορών">
<defs>
 <linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#eef7f8"/></linearGradient>
 <filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#0d2329" flood-opacity=".14"/></filter>
</defs>
<g filter="url(#sh)">
 <rect x="40" y="40" width="380" height="270" rx="18" fill="url(#g1)" stroke="#dfe7e8"/>
 <rect x="40" y="40" width="380" height="40" rx="18" fill="#0d2329"/><rect x="40" y="62" width="380" height="18" fill="#0d2329"/>
 <circle cx="64" cy="60" r="5" fill="#f39200"/><circle cx="82" cy="60" r="5" fill="#ffc21a"/><circle cx="100" cy="60" r="5" fill="#0a8f9c"/>
 <rect x="66" y="104" width="120" height="10" rx="5" fill="#c9d4d6"/><rect x="66" y="122" width="80" height="8" rx="4" fill="#e3eaeb"/>
 <g transform="translate(66 150)">
  <rect x="0" y="80" width="22" height="50" rx="5" fill="#c9ebee"/><rect x="32" y="56" width="22" height="74" rx="5" fill="#0a8f9c"/>
  <rect x="64" y="66" width="22" height="64" rx="5" fill="#c9ebee"/><rect x="96" y="30" width="22" height="100" rx="5" fill="#0a8f9c"/>
  <rect x="128" y="46" width="22" height="84" rx="5" fill="#c9ebee"/><rect x="160" y="10" width="22" height="120" rx="5" fill="#f39200"/>
  <path d="M11 70 L43 48 L75 58 L107 22 L139 36 L171 2" fill="none" stroke="#0d2329" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="3 6"/>
 </g>
 <rect x="276" y="104" width="118" height="54" rx="12" fill="#fff" stroke="#dfe7e8"/><rect x="290" y="118" width="54" height="8" rx="4" fill="#c9d4d6"/><rect x="290" y="134" width="84" height="12" rx="6" fill="#0a8f9c"/>
 <rect x="276" y="170" width="118" height="54" rx="12" fill="#fff" stroke="#dfe7e8"/><rect x="290" y="184" width="54" height="8" rx="4" fill="#c9d4d6"/><rect x="290" y="200" width="64" height="12" rx="6" fill="#f39200"/>
 <rect x="276" y="236" width="118" height="54" rx="12" fill="#fff" stroke="#dfe7e8"/><rect x="290" y="250" width="54" height="8" rx="4" fill="#c9d4d6"/><rect x="290" y="266" width="92" height="12" rx="6" fill="#0d2329"/>
</g>
<g transform="translate(0 286)">
 <path d="M10 0 L58 0 L86 32 L58 64 L10 64 L38 32 Z" fill="#6b7577"/>
 <path d="M62 0 L110 0 L138 32 L110 64 L62 64 L90 32 Z" fill="#0a8f9c"/>
 <path d="M114 0 L162 0 L190 32 L162 64 L114 64 L142 32 Z" fill="#f39200"/>
 <path d="M166 14 L196 14 L214 32 L196 50 L166 50 L184 32 Z" fill="#ffc21a"/>
</g>
</svg>'''


def client_logos():
    """Λωρίδα λογότυπων από assets/clients/. Κενή αν δεν υπάρχουν εικόνες."""
    d = ROOT / "assets" / "clients"
    files = sorted(f for f in d.glob("*") if f.suffix.lower() in (".svg", ".png", ".webp", ".jpg", ".jpeg")) if d.exists() else []
    if not files:
        return ""
    def alt(f):
        return re.sub(r"^\d+[-_ ]*", "", f.stem).replace("-", " ").replace("_", " ").strip()
    imgs = "".join(f'<li><img src="assets/clients/{esc(f.name)}" alt="{esc(alt(f))}" loading="lazy" height="48"></li>' for f in files)
    return f'''<section class="clients" aria-labelledby="clients-h"><div class="wrap">
<h2 id="clients-h" class="clients-h">Μας εμπιστεύονται</h2>
<ul class="logos">{imgs}</ul>
</div></section>'''


def testimonials():
    """Έως 3 μαρτυρίες από data/testimonials.json. Κενό αν η λίστα είναι άδεια."""
    f = ROOT / "data" / "testimonials.json"
    try:
        items = [t for t in json.loads(f.read_text(encoding="utf-8")).get("testimonials", []) if t.get("text") and t.get("name")][:3]
    except (OSError, ValueError):
        items = []
    if not items:
        return ""
    cards = "".join(
        f'<figure class="quote"><blockquote><p>{esc(t["text"])}</p></blockquote><figcaption><b>{esc(t["name"])}</b>'
        f'<span>{esc(", ".join(x for x in (t.get("role", ""), t.get("company", "")) if x))}</span></figcaption></figure>'
        for t in items)
    return f'''<section aria-labelledby="quotes-h"><div class="wrap">
<div class="section-head"><span class="eyebrow">Μαρτυρίες</span><h2 id="quotes-h">Τι λένε οι πελάτες μας</h2></div>
<div class="grid g3">{cards}</div>
</div></section>'''


def team_photo():
    """Φωτογραφία ομάδας/γραφείου στη σελίδα Η εταιρεία, μόνο αν υπάρχει assets/img/team.webp."""
    if not (ROOT / "assets" / "img" / "team.webp").exists():
        return ""
    return ('<figure class="team-photo"><img src="../assets/img/team.webp" width="1600" height="900" loading="lazy" '
            'alt="Η ομάδα της Datalink στα γραφεία στο Γαλάτσι"></figure>')


def hero_art():
    """Αν υπάρχει assets/img/mars-hero.webp, δείχνει το screenshot του MARS. Αλλιώς την εικόνα SVG."""
    img = ROOT / "assets" / "img" / "mars-hero.webp"
    if img.exists():
        return ('<a class="hero-shot" href="mars/"><img src="assets/img/mars-hero.webp" width="1200" height="800" '
                'alt="Οθόνη αναφοράς στο MARS: πωλήσεις φέτος δίπλα στο πέρυσι" fetchpriority="high"></a>')
    return HERO_ART


# ---------------------------------------------------------------- pages
pages = {}

# HOME --------------------------------------------------------------
home_body = f'''
<section class="hero">
 <div class="wrap hero-grid">
  <div>
   <span class="eyebrow">Datalink · Συνεργάτης SoftOne από το 2005</span>
   <h1>Μηχανογράφηση επιχειρήσεων <span class="hl">από το 2002</span>.</h1>
   <p class="lead">Η Datalink εγκαθιστά, παραμετροποιεί και υποστηρίζει το ERP της SoftOne και ό,τι το συνδέει με την καθημερινή δουλειά σας: CRM, cloud, myDATA, e-shop και B2B. Και με το δικό μας MARS βλέπετε τα νούμερά σας όπως τα θέλετε.</p>
   <div class="btn-row">
    <a class="btn btn-primary" href="demo/">Ζητήστε επίδειξη {ico("arrow-right")}</a>
    <a class="btn btn-ghost" href="tel:{PHONE_TEL}">{ico("phone")} {PHONE_DISPLAY}</a>
    <a class="btn btn-ghost" href="mars/">{ico("chart-column")} Δείτε το MARS</a>
   </div>
   <ul class="hero-points">
    <li>{ico("shield-check")} ISO 9001:2015</li>
    <li>{ico("award")} Βραβείο Excellence in Customer Service (SoftOne)</li>
    <li>{ico("headset")} Απομακρυσμένη υποστήριξη</li>
   </ul>
  </div>
  <div class="hero-art">{hero_art()}</div>
 </div>
</section>

<div class="facts-band"><div class="wrap">
 <div class="facts" role="list">
  <div class="fact" role="listitem"><b>2002</b><span>Από τότε στη μηχανογράφηση ελληνικών επιχειρήσεων.</span></div>
  <div class="fact" role="listitem"><b>2005</b><span>Από τους πρώτους συνεργάτες της SoftOne.</span></div>
  <div class="fact" role="listitem"><b>95%</b><span>Ικανοποίηση πελατών στην έρευνα της SoftOne.</span></div>
  <div class="fact" role="listitem"><b>ISO 9001</b><span>Πιστοποίηση ποιότητας από την TÜV Hellas.</span></div>
 </div>
</div></div>
{client_logos()}
<section class="bg-sand" id="luseis">
 <div class="wrap">
  <div class="section-head">
   <span class="eyebrow">Λύσεις</span>
   <h2>Ό,τι χρειάζεται η επιχείρηση, γύρω από ένα ERP</h2>
   <p class="lead">Ξεκινάμε από το SoftOne ERP και το στήνουμε πάνω στη δική σας δουλειά. Μετά το συνδέουμε με όσα χρειάζεστε.</p>
  </div>
  <div class="grid g4">{sol_cards()}</div>
 </div>
</section>

<section class="bg-ink mars" id="mars">
 <div class="wrap mars-grid">
  <div>
   <span class="eyebrow">MARS · My Advanced Reporting System</span>
   <h2>Κάθε μέρα προκύπτει μια νέα ερώτηση. Το MARS την απαντά από τα δεδομένα του SoftOne.</h2>
   <p class="lead">Το MARS είναι το σύστημα αναφορών που φτιάξαμε εμείς για το SoftOne. Διαλέγετε τι θα δείτε, για ποια περίοδο και με ποια φίλτρα, χωρίς να περιμένετε νέα εκτύπωση από κάποιον άλλο.</p>
   <ul class="mars-questions">
    <li>Πώς πάμε σε σχέση με πέρυσι τέτοια μέρα;</li>
    <li>Ποιοι πελάτες φέρνουν το 80% του τζίρου;</li>
    <li>Ποιος πωλητής έπεσε, και σε ποιους πελάτες;</li>
   </ul>
   <div class="btn-row">
    <a class="btn btn-primary" href="mars/">Γνωρίστε το MARS {ico("arrow-right")}</a>
    <a class="btn btn-light" href="{MARS_WIKI}" rel="noopener">MARS Wiki {ico("external-link")}</a>
   </div>
  </div>
  <div class="stats">
   <div class="stat"><b>650+</b><span>έτοιμοι δείκτες και αναλύσεις</span></div>
   <div class="stat"><b>~1.000</b><span>έτοιμοι υπολογισμοί για πωλήσεις, αγορές, αποθήκη και οικονομικά</span></div>
   <div class="stat"><b>10 λεπτά</b><span>για να είναι live, εκεί που ένα έργο BI θέλει μήνες</span></div>
   <div class="stat"><b>5 χρόνια</b><span>ανάπτυξης και δοκιμής σε πραγματικές επιχειρήσεις</span></div>
  </div>
 </div>
</section>

<section id="kladoi">
 <div class="wrap">
  <div class="section-head">
   <span class="eyebrow">Κλάδοι</span>
   <h2>Λύσεις για τον τρόπο που δουλεύει ο κλάδος σας</h2>
   <p class="lead">Κοστολόγηση παραγωγής, παρτίδες και ιχνηλασιμότητα, ταμεία καταστημάτων, κάρτες επισκευών. Κάθε κλάδος έχει τις δικές του ανάγκες.</p>
  </div>
  <div class="chips">{"".join(f'<a class="chip" href="kladoi/#{k}">{ico(i)} {esc(t)}</a>' for k, i, t in INDUSTRIES)}</div>
 </div>
</section>

{testimonials()}
<section class="bg-sand">
 <div class="wrap">
  <div class="section-head">
   <span class="eyebrow">Πώς δουλεύουμε</span>
   <h2>Από την πρώτη συζήτηση μέχρι την καθημερινή υποστήριξη</h2>
  </div>
  <ol class="steps">
   <li><h3>Καταγραφή</h3><p>Μαθαίνουμε πώς δουλεύει η επιχείρησή σας και τι θέλετε να βλέπετε.</p></li>
   <li><h3>Εγκατάσταση</h3><p>Στήνουμε το SoftOne στον server σας ή στο cloud της Microsoft.</p></li>
   <li><h3>Παραμετροποίηση</h3><p>Προσαρμόζουμε παραστατικά, ροές και αναφορές στις δικές σας ανάγκες.</p></li>
   <li><h3>Υποστήριξη</h3><p>Άμεση βοήθεια με τηλέφωνο και απομακρυσμένη σύνδεση, χωρίς επίσκεψη.</p></li>
  </ol>
 </div>
</section>

<section>
 <div class="wrap">
  <div class="section-head"><span class="eyebrow">Από το blog</span><h2>Πρακτικά άρθρα για την επιχείρησή σας</h2></div>
  <div class="grid g3 posts">{blog.latest_cards(esc, ico)}</div>
  <p style="margin-top:22px"><a class="btn btn-ghost" href="blog/">Όλα τα άρθρα {ico("arrow-right")}</a></p>
 </div>
</section>

<section>
 <div class="wrap two-col">
  <div>
   <span class="eyebrow">Συχνές ερωτήσεις</span>
   <h2>Η Datalink με λίγα λόγια</h2>
   {faq_html(FAQ_HOME)}
  </div>
  <aside class="aside">
   <div class="box">
    <h3>Η Datalink με μια ματιά</h3>
    <dl class="kv">
     <dt>Από</dt><dd>Μάιος 2002</dd>
     <dt>Έδρα</dt><dd>{ADDRESS}, Αθήνα</dd>
     <dt>ERP</dt><dd>SoftOne, συνεργάτης από το 2005</dd>
     <dt>Ποιότητα</dt><dd>ISO 9001:2015, TÜV Hellas</dd>
     <dt>Διάκριση</dt><dd>Excellence in Customer Service, SoftOne 2017</dd>
     <dt>Προϊόν</dt><dd><a href="mars/">MARS</a>, αναφορές για SoftOne</dd>
    </dl>
   </div>
  </aside>
 </div>
</section>
''' + cta_band()

pages[""] = dict(
    title="Datalink | Μηχανογράφηση επιχειρήσεων από το 2002, συνεργάτης SoftOne",
    desc="Η Datalink, στη μηχανογράφηση από το 2002 και συνεργάτης της SoftOne από το 2005, εγκαθιστά και υποστηρίζει SoftOne ERP, CRM, Cloud, myDATA και e-shop/B2B. ISO 9001:2015. Δημιουργός του MARS για αναφορές στο SoftOne.",
    body=home_body,
    schema=[faq_schema(FAQ_HOME)],
)

# SOLUTIONS OVERVIEW ----------------------------------------------------
pages["luseis/"] = dict(
    title="Λύσεις μηχανογράφησης: ERP, CRM, Cloud, myDATA, B2B | Datalink",
    desc="Όλες οι λύσεις της Datalink γύρω από το SoftOne: ERP, CRM, Cloud ERP σε Azure, myDATA και ηλεκτρονική τιμολόγηση, e-shop και B2B, λιανική, web/mobile και MARS.",
    crumbs=[("luseis/", "Λύσεις")],
    body=f'''
<div class="page-hero"><div class="wrap">{{{{CRUMBS}}}}
<span class="eyebrow">Λύσεις</span>
<h1>Λύσεις μηχανογράφησης γύρω από το SoftOne</h1>
<p class="lead">Ένα ERP στο κέντρο, και γύρω του ό,τι χρειάζεται η επιχείρηση: πελάτες, cloud, ΑΑΔΕ, ηλεκτρονικό κατάστημα, ταμεία, κινητό και αναφορές.</p>
</div></div>
<section><div class="wrap"><div class="grid g4">{sol_cards()}</div></div></section>
<section class="bg-sand"><div class="wrap two-col">
<div class="prose">
<h2>Τι κάνει η Datalink σε κάθε λύση</h2>
<p>Η πιστοποίηση ISO 9001:2015 της Datalink καλύπτει την <strong>εγκατάσταση, την παραμετροποίηση και την υποστήριξη συστημάτων μηχανογράφησης</strong>. Αυτά κάνουμε σε κάθε έργο:</p>
<ul class="checks">
<li>Εγκατάσταση του λογισμικού, στον server σας ή στο cloud.</li>
<li>Παραμετροποίηση στις ροές, στα παραστατικά και στις αναφορές της επιχείρησης.</li>
<li>Υποστήριξη πρώτου, δεύτερου και τρίτου επιπέδου, διορθωτική και εξελικτική συντήρηση.</li>
</ul>
<h2>Τρόποι απόκτησης του SoftOne</h2>
<p>Οι εφαρμογές της SoftOne διατίθενται μέσω του δικτύου συνεργατών της με τρεις τρόπους:</p>
<table class="t"><thead><tr><th>Τρόπος</th><th>Τι σημαίνει</th></tr></thead><tbody>
<tr><td><strong>Cloud</strong></td><td>Το λογισμικό και τα δεδομένα βρίσκονται σε data center. Δουλεύετε μέσω internet, χωρίς επένδυση σε hardware.</td></tr>
<tr><td><strong>Άδεια χρήσης</strong></td><td>Αποκτάτε δικαίωμα χρήσης αορίστου χρόνου. Το λογισμικό εγκαθίσταται στους δικούς σας υπολογιστές.</td></tr>
<tr><td><strong>Συνδρομή</strong></td><td>Πληρώνετε για όσο χρόνο το χρησιμοποιείτε, και παίρνετε μαζί τις νέες εκδόσεις.</td></tr>
</tbody></table>
<p class="note">Τα πακέτα και οι τιμές ορίζονται από τη SoftOne και αλλάζουν. Ρωτήστε μας για ό,τι ισχύει σήμερα.</p>
</div>
<aside class="aside"><div class="box dark"><h3>Δεν ξέρετε από πού να ξεκινήσετε;</h3><p>Πείτε μας τι σας δυσκολεύει σήμερα. Θα σας προτείνουμε τι χρειάζεστε και τι όχι.</p><a class="btn btn-primary" href="{{{{ROOT}}}}epikoinonia/">Επικοινωνία {ico("arrow-right")}</a></div></aside>
</div></section>
''' + cta_band(),
)


HOW_WE_WORK = '''<h2>Πώς δουλεύουμε</h2>
<ol class="steps v">
<li><h3>Καταγραφή</h3><p>Μαθαίνουμε πώς δουλεύει σήμερα η επιχείρησή σας και τι θέλει να αλλάξει.</p></li>
<li><h3>Εγκατάσταση</h3><p>Στον δικό σας server ή στο cloud, όπως ταιριάζει.</p></li>
<li><h3>Παραμετροποίηση</h3><p>Ρυθμίζουμε ροές, παραστατικά και αναφορές στις δικές σας διαδικασίες.</p></li>
<li><h3>Υποστήριξη</h3><p>Με τηλέφωνο και απομακρυσμένη σύνδεση, από ανθρώπους που ξέρουν το SoftOne.</p></li>
</ol>'''


def sol_page(slug, h1, lead, summary, content, faq=None, aside_extra="", service_type=None, for_whom=None, article=None):
    s = SOL[slug]
    schema = [{
        "@type": "Service", "@id": SITE_URL + f"/luseis/{slug}/#service", "name": s[2], "description": s[3],
        "serviceType": service_type or s[2], "provider": {"@id": FINAL_URL + "/#org"},
        "areaServed": {"@type": "Country", "name": "Ελλάδα"}, "inLanguage": "el",
    }]
    if faq:
        schema.append(faq_schema(faq))
    others = "".join(
        f'<li><a href="{{{{ROOT}}}}{"mars/" if o[0] == "mars" else "luseis/" + o[0] + "/"}">{esc(o[2])}</a></li>'
        for o in SOLUTIONS if o[0] != slug)
    for_whom_html = ("<h2>Για ποιους είναι</h2>\n<ul class=\"checks\">" + "".join(f"<li>{x}</li>" for x in for_whom) + "</ul>") if for_whom else ""
    art = next((a for a in blog.ARTICLES if a["slug"] == article), None) if article else None
    if art:
        aside_extra += (f'<div class="box"><h3>Διαβάστε στο blog</h3><p class="small"><a href="{{{{ROOT}}}}blog/{art["slug"]}/">{esc(art["title"])}</a></p></div>')
    body = f'''
<div class="page-hero"><div class="wrap">{{{{CRUMBS}}}}
<span class="eyebrow">{ico(s[1])} Λύσεις</span>
<h1>{h1}</h1>
<p class="lead">{lead}</p>
<div class="btn-row" style="margin-top:22px"><a class="btn btn-primary" href="{{{{ROOT}}}}demo/?lusi={slug}">Ζητήστε επίδειξη {ico("arrow-right")}</a><a class="btn btn-ghost" href="tel:{PHONE_TEL}">{ico("phone")} {PHONE_DISPLAY}</a></div>
</div></div>
<section><div class="wrap two-col">
<article class="prose">
<p class="summary">{summary}</p>
{content}
{for_whom_html}
{HOW_WE_WORK}
{"<h2>Συχνές ερωτήσεις</h2>" + faq_html(faq) if faq else ""}
</article>
<aside class="aside">
{aside_extra}
<div class="box"><h3>Η Datalink</h3><ul class="checks small"><li>Από το 2002 στη μηχανογράφηση</li><li>Συνεργάτης SoftOne από το 2005</li><li>ISO 9001:2015, TÜV Hellas</li><li>Βραβείο Excellence in Customer Service 2017</li></ul></div>
<div class="box"><h3>Άλλες λύσεις</h3><ul class="small" style="margin:0;padding-left:1.1em">{others}</ul></div>
</aside>
</div></section>
''' + cta_band()
    pages[f"luseis/{slug}/"] = dict(body=body, crumbs=[("luseis/", "Λύσεις"), (f"luseis/{slug}/", s[2])], schema=schema)


sol_page("erp",
    "ERP SoftOne: εμπορική διαχείριση, λογιστική και μισθοδοσία",
    "Το SoftOne ERP συγκεντρώνει πωλήσεις, αγορές, αποθήκη, παραγωγή, λογιστική και ανθρώπινο δυναμικό σε ένα σύστημα, σε πραγματικό χρόνο. Η Datalink το εγκαθιστά και το προσαρμόζει στη δουλειά σας.",
    "<strong>Με λίγα λόγια:</strong> Ένα ERP (Enterprise Resource Planning) είναι το κεντρικό σύστημα της επιχείρησης. Η Datalink υλοποιεί το <strong>SoftOne ERP της SoftOne</strong> από το 2005: εγκατάσταση, παραμετροποίηση, υποστήριξη.",
    '''
<h2>Τι καλύπτει</h2>
<ul class="checks cols">
<li>Οικονομική και λογιστική διαχείριση</li><li>Πωλήσεις, αγορές και προμήθειες</li>
<li>Αποθήκη και αποθέματα</li><li>Προγραμματισμός και κοστολόγηση παραγωγής</li>
<li>Ανθρώπινο δυναμικό και μισθοδοσία</li><li>Διαχείριση ποιότητας και ροής εργασιών</li>
</ul>
<h2 id="logistiki">Λογιστική</h2>
<p>Για επιχειρήσεις και λογιστικά γραφεία που παλεύουν καθημερινά με προθεσμίες, αλλαγές στη νομοθεσία και καταχωρήσεις.</p>
<ul class="checks cols">
<li>Έσοδα - έξοδα και γενική λογιστική</li><li>Πάγια</li>
<li>Ταμεία, τράπεζες και εμβάσματα</li><li>Εισπράξεις, πληρωμές και αξιόγραφα</li>
<li>Έργα</li><li>Ενημερώσεις σύμφωνα με τις φορολογικές και ασφαλιστικές διατάξεις</li>
</ul>
<h2 id="misthodosia">Μισθοδοσία</h2>
<p>Η μισθοδοσία θέλει ακρίβεια: λάθη, καθυστερήσεις και αλλαγές νομοθεσίας κοστίζουν. Η μισθοδοσία της SoftOne δουλεύει αυτόνομα ή συνδεδεμένη με το ERP.</p>
<ul class="checks">
<li>Πλήρες αρχείο εργαζομένων</li>
<li>Αυτόματες υποβολές εντύπων και δηλώσεων μέσω internet, από την εφαρμογή</li>
<li>Λειτουργία και στο cloud, με πρόσβαση από παντού</li>
</ul>
<h2>Τι κερδίζετε</h2>
<ul class="checks">
<li><strong>Ταχύτητα:</strong> οι εργασίες γίνονται πιο γρήγορα και πιο σωστά, με έλεγχο της ροής τους.</li>
<li><strong>Πληροφόρηση:</strong> κάθε θέση εργασίας βλέπει όσα χρειάζεται, έγκαιρα.</li>
<li><strong>Οργάνωση:</strong> ενιαίες διαδικασίες για όλα τα τμήματα.</li>
<li><strong>Συνεργασία:</strong> καλύτερη επικοινωνία με πελάτες και συνεργάτες.</li>
</ul>
<p>Θέλετε αναφορές που αλλάζετε μόνοι σας; Δείτε το <a href="{{ROOT}}mars/">MARS</a>, το σύστημα αναφορών μας για το SoftOne.</p>
<h2 id="diathesi">Τρόποι απόκτησης</h2>
<p>Το ERP της SoftOne διατίθεται με τρεις τρόπους. Διαλέγετε αυτόν που ταιριάζει στον προϋπολογισμό και στην υποδομή σας.</p>
<div class="table-wrap"><table class="t"><thead><tr><th>Τρόπος</th><th>Πώς λειτουργεί</th><th>Πού είναι λογισμικό και δεδομένα</th></tr></thead><tbody>
<tr><td><strong>Άδεια χρήσης (license)</strong></td><td>Αποκτάτε δικαίωμα χρήσης αορίστου διάρκειας, για όσες θέσεις εργασίας χρειάζεστε.</td><td>Στους δικούς σας υπολογιστές</td></tr>
<tr><td><strong>Συνδρομή (ASK)</strong></td><td>Πληρώνετε μόνο για το διάστημα που το χρησιμοποιείτε, και παίρνετε μαζί τις νέες εκδόσεις.</td><td>Στον δικό σας εξοπλισμό</td></tr>
<tr><td><strong>Cloud</strong></td><td>Συνδρομή χωρίς επένδυση σε server. Δουλεύετε μέσω internet από παντού.</td><td>Σε data center της Microsoft (<a href="{{ROOT}}luseis/cloud/">Cloud ERP</a>)</td></tr>
</tbody></table></div>
''',
    faq=[("Τι είναι το ERP;", "ERP (Enterprise Resource Planning) είναι το κεντρικό σύστημα μιας επιχείρησης. Συγκεντρώνει πωλήσεις, αγορές, αποθήκη, παραγωγή, λογιστική και ανθρώπινο δυναμικό σε ένα σύστημα, με δεδομένα σε πραγματικό χρόνο."),
         ("Το SoftOne ERP μπαίνει στο cloud;", "Ναι. Μπορεί να εγκατασταθεί στον δικό σας server ή να λειτουργεί ως SoftOne Cloud ERP στο Microsoft Azure."),
         ("Πώς αποκτώ το SoftOne ERP;", "Με άδεια χρήσης αορίστου διάρκειας, με συνδρομή ASK που περιλαμβάνει τις νέες εκδόσεις, ή ως υπηρεσία cloud. Η Datalink σας βοηθά να διαλέξετε."),
         ("Λογιστική και μισθοδοσία είναι στο ίδιο σύστημα;", "Ναι. Η λογιστική είναι μέρος του SoftOne ERP. Η μισθοδοσία της SoftOne δουλεύει είτε αυτόνομα είτε συνδεδεμένη με το ERP."),
         ("Στέλνει το ERP τα παραστατικά στο myDATA;", "Ναι. Ρυθμίζουμε το SoftOne ERP ώστε τα παραστατικά να διαβιβάζονται στην ΑΑΔΕ. Δείτε τη σελίδα για το myDATA και την ηλεκτρονική τιμολόγηση."),
         ("Μπορεί να προσαρμοστεί στις διαδικασίες μας;", "Ναι. Η παραμετροποίηση στις ροές, τα παραστατικά και τις αναφορές της επιχείρησης είναι βασικό μέρος κάθε έργου της Datalink.")],
    for_whom=["Εμπορικές επιχειρήσεις και επιχειρήσεις χονδρικής", "Βιομηχανίες και μονάδες παραγωγής", "Επιχειρήσεις λιανικής με ένα ή περισσότερα καταστήματα", "Επιχειρήσεις service και συντήρησης", "Λογιστικά γραφεία"],
    article="metavasi-se-neo-erp",
    service_type="Υλοποίηση και υποστήριξη ERP SoftOne")
pages["luseis/erp/"].update(
    title="ERP SoftOne: εγκατάσταση & υποστήριξη | Datalink",
    desc="SoftOne ERP για εμπορική διαχείριση, λογιστική, αποθήκη, παραγωγή και μισθοδοσία. Η Datalink το εγκαθιστά, το παραμετροποιεί και το υποστηρίζει από το 2005.")

sol_page("crm",
    "CRM: όλη η σχέση με τον πελάτη σε ένα σημείο",
    "Ραντεβού, κλήσεις, email, προσφορές και παράπονα καταγράφονται στο ίδιο σύστημα με το ERP. Η ομάδα ξέρει τι έγινε και τι ακολουθεί.",
    "<strong>Με λίγα λόγια:</strong> Το CRM (Customer Relationship Management) οργανώνει τις επαφές και τις ενέργειες πωλήσεων. Με το CRM της SoftOne όλα συνδέονται με τα εμπορικά δεδομένα του ERP.",
    '''
<h2>Τι καλύπτει</h2>
<ul class="checks">
<li>Διαχείριση επαφών και λογαριασμών</li>
<li>Ενέργειες πωλήσεων: ευκαιρίες, προσφορές, παραγγελίες, προωθήσεις</li>
<li>Αυτόματες ειδοποιήσεις, υπενθυμίσεις και απαγορεύσεις</li>
<li>Ανάλυση ενεργειών με business intelligence</li>
<li>Σύνδεση με τηλεφωνικά κέντρα</li>
</ul>
<h2>Τι κερδίζετε</h2>
<ul class="checks">
<li><strong>Απλούστερες διαδικασίες:</strong> κάθε ραντεβού, email, κλήση ή ευκαιρία καταγράφεται και βρίσκεται αμέσως.</li>
<li><strong>Καλύτερη συνεργασία:</strong> η επικοινωνία με πελάτες και συνεργάτες γίνεται πιο γρήγορη.</li>
<li><strong>Εικόνα:</strong> βλέπετε πού χάνονται ευκαιρίες και πού υπάρχει περιθώριο.</li>
</ul>
''',
    faq=[("Τι είναι το CRM;", "CRM (Customer Relationship Management) σημαίνει διαχείριση πελατειακών σχέσεων. Συγκεντρώνει τα στοιχεία και την ιστορία κάθε πελάτη, για να ξέρει η ομάδα τι έγινε και τι ακολουθεί."),
         ("Χρειάζομαι ξεχωριστό πρόγραμμα από το ERP;", "Όχι. Το CRM της SoftOne δουλεύει πάνω στα ίδια δεδομένα με το SoftOne ERP, οπότε πελάτες, προσφορές και παραγγελίες είναι ήδη εκεί."),
         ("Συνδέεται με το τηλεφωνικό μας κέντρο;", "Ναι, η σύνδεση με τηλεφωνικά κέντρα είναι από τις λειτουργίες του CRM της SoftOne. Τι ακριβώς γίνεται εξαρτάται από το κέντρο σας, και το ελέγχουμε μαζί."),
         ("Μου θυμίζει τι πρέπει να κάνω;", "Ναι. Ορίζετε αυτόματες ειδοποιήσεις και υπενθυμίσεις, για παράδειγμα για ένα ραντεβού ή μια προσφορά που λήγει.")],
    for_whom=["Ομάδες πωλήσεων που κλείνουν ραντεβού και στέλνουν προσφορές", "Επιχειρήσεις με τμήμα εξυπηρέτησης ή παραπόνων", "Όσους θέλουν τα στοιχεία των πελατών σε ένα μέρος, όχι σε Excel και email"],
    service_type="Υλοποίηση CRM SoftOne")
pages["luseis/crm/"].update(
    title="CRM SoftOne για πωλήσεις και πελάτες | Datalink",
    desc="CRM της SoftOne με επαφές, ευκαιρίες, προσφορές, υπενθυμίσεις και σύνδεση με τηλεφωνικό κέντρο, συνδεδεμένο με το ERP. Υλοποίηση από τη Datalink.")

sol_page("cloud",
    "Cloud ERP: το SoftOne στο Microsoft Azure",
    "Το SoftOne Cloud ERP τρέχει στα data centers της Microsoft. Δεν αγοράζετε server, δεν ανησυχείτε για backup, και δουλεύετε από όπου βρίσκεστε.",
    "<strong>Με λίγα λόγια:</strong> Το <strong>SoftOne Cloud ERP</strong> είναι η συνδρομητική υπηρεσία της SoftOne για ERP στο cloud, πάνω στην πλατφόρμα <strong>Microsoft Azure</strong>. Η Datalink κάνει τη μετάβαση και την υποστήριξη.",
    '''
<h2>Γιατί cloud</h2>
<ul class="checks">
<li><strong>Χαμηλό κόστος επένδυσης:</strong> δεν χρειάζεται να αγοράσετε hardware.</li>
<li><strong>Χωρίς συντήρηση server:</strong> δεν πληρώνετε για συντήρηση συστημάτων και εξωτερικών δίσκων.</li>
<li><strong>Αντίγραφα ασφαλείας:</strong> τα δεδομένα σας έχουν πάντα αντίγραφο στο cloud.</li>
<li><strong>Πρόσβαση από παντού:</strong> από γραφείο, σπίτι ή κινητό.</li>
</ul>
<h2>Τι μπορείτε να έχετε στο cloud</h2>
<ul class="checks">
<li><strong>SoftOne Cloud ERP:</strong> ολοκληρωμένο σύστημα μηχανογράφησης στο cloud.</li>
<li><strong>Web εφαρμογές:</strong> πρόσβαση εξωτερικών χρηστών (π.χ. πελατών ή συνεργατών) στη μηχανογράφηση, σε ελεγχόμενο περιβάλλον.</li>
<li><strong>Ηλεκτρονική τιμολόγηση:</strong> αποστολή και αρχειοθέτηση παραστατικών με ένα κλικ. Δείτε <a href="{{ROOT}}luseis/mydata-ilektroniki-timologisi/">myDATA & ηλεκτρονική τιμολόγηση</a>.</li>
</ul>
<p>Η διαχείριση της υπηρεσίας γίνεται από το Soft1 Azure Hypervisor της SoftOne, που αυτοματοποιεί τις λειτουργίες του cloud.</p>
<h2>Από κινητό και tablet</h2>
<p>Με την εφαρμογή <strong>Soft1 360</strong> χρησιμοποιείτε τις περισσότερες λειτουργίες της μηχανογράφησης από οποιαδήποτε συσκευή. Οι εφαρμογές για κινητά λειτουργούν σε Android και iOS. Δείτε <a href="{{ROOT}}luseis/web-mobile/">web & mobile</a>.</p>
<h2>Cloud ή δικός σας server;</h2>
<p>Το cloud ταιριάζει όταν δεν θέλετε να αγοράσετε και να συντηρείτε server, ή όταν δουλεύετε από πολλά σημεία. Ο δικός σας server ταιριάζει όταν έχετε ήδη υποδομή και ανθρώπους για αυτήν. Τα κριτήρια αναλυτικά, στο <a href="{{ROOT}}blog/cloud-erp-i-server/">άρθρο μας για cloud ή server</a>.</p>
''',
    for_whom=["Επιχειρήσεις χωρίς δικό τους server ή τμήμα πληροφορικής", "Επιχειρήσεις με πολλά καταστήματα, υποκαταστήματα ή συνεργάτες εκτός γραφείου", "Όσους θέλουν αντίγραφα ασφαλείας χωρίς να τα φροντίζουν οι ίδιοι"],
    article="cloud-erp-i-server",
    faq=[("Χρειάζεται να κάνω εγώ backup;", "Όχι. Στο SoftOne Cloud ERP τα δεδομένα σας φυλάσσονται στο cloud με αντίγραφα ασφαλείας, χωρίς εξωτερικούς δίσκους στο γραφείο."),
         ("Μπορώ να δουλέψω από κινητό;", "Ναι. Με το Soft1 360 και τις εφαρμογές για Android και iOS έχετε πρόσβαση στη μηχανογράφηση από κινητό ή tablet."),
         ("Πού φυλάσσονται τα δεδομένα;", "Στα data centers της Microsoft, στην πλατφόρμα Azure, μέσω της υπηρεσίας SoftOne Cloud της SoftOne."),
         ("Μπορώ να περάσω στο cloud από εγκατάσταση σε δικό μου server;", "Ναι. Η Datalink αναλαμβάνει τη μετάβαση. Επικοινωνήστε μαζί μας για τα βήματα και το κόστος στη δική σας περίπτωση.")],
    service_type="Cloud ERP")
pages["luseis/cloud/"].update(
    title="SoftOne Cloud ERP σε Microsoft Azure | Datalink",
    desc="ERP στο cloud με SoftOne Cloud ERP στο Microsoft Azure: χωρίς server, με αντίγραφα ασφαλείας και πρόσβαση από παντού. Μετάβαση και υποστήριξη από τη Datalink.")

sol_page("mydata-ilektroniki-timologisi",
    "myDATA και ηλεκτρονική τιμολόγηση, χωρίς άγχος",
    "Τα παραστατικά σας πρέπει να φτάνουν στην ΑΑΔΕ σωστά και έγκαιρα. Ρυθμίζουμε το ERP σας και τη σύνδεση μέσω των υπηρεσιών της SoftOne.",
    "<strong>Με λίγα λόγια:</strong> Το <strong>myDATA</strong> είναι η πλατφόρμα της ΑΑΔΕ για τα ηλεκτρονικά βιβλία. Η <strong>ηλεκτρονική τιμολόγηση</strong> στις συναλλαγές μεταξύ επιχειρήσεων γίνεται σταδιακά υποχρεωτική μέσα στο 2026. Η Datalink συνδέει την επιχείρησή σας με την ΑΑΔΕ μέσω της SoftOne.",
    '''
<h2>Τι είναι το myDATA</h2>
<p>Τα ηλεκτρονικά βιβλία είναι τα «online λογιστικά βιβλία» των επιχειρήσεων, στους servers της ΑΑΔΕ. Στην πλατφόρμα <strong>myDATA</strong> (my Digital Accounting and Tax Application) διαβιβάζονται τα παραστατικά εσόδων και εξόδων και οι λογιστικές εγγραφές.</p>
<h2>ECOS myDATA της SoftOne</h2>
<p>Η cloud υπηρεσία της SoftOne που συνδέει την επιχείρηση με την ΑΑΔΕ. Λειτουργεί με κάθε ERP της αγοράς.</p>
<ul class="checks">
<li>Χωρίς αλλαγές στη μηχανογράφηση της επιχείρησης</li>
<li>Εναρμονισμένο με την ΑΑΔΕ και την εκάστοτε νομοθεσία</li>
<li>Απλή κονσόλα που δεν θέλει εκπαίδευση</li>
<li>Πιστοποιημένο με ISO και σύγχρονα πρωτόκολλα ασφαλείας</li>
</ul>
<h2>Ηλεκτρονική τιμολόγηση</h2>
<p>Η υπηρεσία ηλεκτρονικής τιμολόγησης της SoftOne αυτοματοποιεί την αποστολή και την αρχειοθέτηση των παραστατικών. Στέλνετε τιμολόγια στους πελάτες σας με ένα κλικ.</p>
<p>Για τις υποχρεώσεις και τις προθεσμίες που ισχύουν, δείτε την ενημέρωση της ΑΑΔΕ για την <a href="https://aade.gr/node/15728" rel="noopener">υποχρεωτική ηλεκτρονική τιμολόγηση</a> και το άρθρο μας για την <a href="{{ROOT}}blog/ilektroniki-timologisi-b2b/">ηλεκτρονική τιμολόγηση B2B</a>.</p>
''',
    for_whom=["Κάθε επιχείρηση που εκδίδει τιμολόγια και πρέπει να διαβιβάζει στο myDATA", "Επιχειρήσεις που πουλούν σε άλλες επιχειρήσεις (B2B) και μπαίνουν στην υποχρεωτική ηλεκτρονική τιμολόγηση", "Επιχειρήσεις με SoftOne ή με άλλο ERP"],
    article="ilektroniki-timologisi-b2b",
    faq=[("Τι είναι τα ηλεκτρονικά βιβλία;", "Είναι τα «online λογιστικά βιβλία» των επιχειρήσεων, που τηρούνται στους servers της ΑΑΔΕ. Ενημερώνονται από τα παραστατικά και τις εγγραφές που διαβιβάζονται στο myDATA."),
         ("Τι είναι το ECOS myDATA;", "Είναι η cloud υπηρεσία της SoftOne που συνδέει την επιχείρηση με την ΑΑΔΕ για τη διαβίβαση στο myDATA. Λειτουργεί με κάθε ERP της αγοράς."),
         ("Χρειάζεται να αλλάξω ERP για το myDATA;", "Όχι. Το ECOS myDATA της SoftOne λειτουργεί με κάθε ERP της αγοράς, χωρίς αλλαγές στη μηχανογράφηση."),
         ("Ποιος ρυθμίζει τη σύνδεση με την ΑΑΔΕ;", "Η Datalink ρυθμίζει τη σύνδεση και τα παραστατικά στο ERP σας και σας υποστηρίζει όταν κάτι δεν διαβιβάζεται.")],
    service_type="myDATA και ηλεκτρονική τιμολόγηση")
pages["luseis/mydata-ilektroniki-timologisi/"].update(
    title="myDATA & ηλεκτρονική τιμολόγηση με SoftOne | Datalink",
    desc="Σύνδεση με την ΑΑΔΕ για myDATA και ηλεκτρονική τιμολόγηση μέσω ECOS myDATA και eINVOICE της SoftOne. Ρύθμιση και υποστήριξη από τη Datalink.")

sol_page("eshop-b2b",
    "E-shop και B2B, συνδεδεμένα με το SoftOne",
    "Απόθεμα, παραγγελίες και πελάτες συγχρονίζονται αυτόματα ανάμεσα στο ηλεκτρονικό κατάστημα και το ERP. Και για χονδρική, B2B κατάστημα για τους πελάτες σας.",
    "<strong>Με λίγα λόγια:</strong> Η <strong>γέφυρα WooCommerce – SoftOne</strong> της Datalink συγχρονίζει αποθήκη, παραγγελίες, πελάτες, είδη και κατηγορίες. Για εταιρείες χονδρικής φτιάχνουμε <strong>B2B</strong> κατάστημα.",
    '''
<h2>Διασύνδεση e-shop με το SoftOne</h2>
<p>Κάθε πώληση στο e-shop δημιουργεί αυτόματα νέα παραγγελία στο SoftOne, με τα στοιχεία αποστολής και πληρωμής. Αντίστροφα, πώληση στο φυσικό κατάστημα ενημερώνει αμέσως τη διαθεσιμότητα στο e-shop.</p>
<ul class="checks cols">
<li><strong>Συγχρονισμός αποθέματος</strong> σε πραγματικό χρόνο</li>
<li><strong>Συγχρονισμός ειδών</strong> με πληροφορίες και παραλλαγές</li>
<li><strong>Νέοι πελάτες</strong> δημιουργούνται αυτόματα στο ERP</li>
<li><strong>Παραγγελίες</strong> περνούν στο ERP με αποστολή και πληρωμή</li>
<li><strong>Κατηγορίες</strong> ενημερώνονται από το ERP</li>
<li><strong>Αμφίδρομη ή μονόδρομη</strong>, όπως ταιριάζει στην επιχείρηση</li>
</ul>
<h2>B2B για εταιρείες χονδρικής</h2>
<p>Ένα B2B κατάστημα αφήνει τους επαγγελματίες πελάτες σας να παραγγέλνουν μόνοι τους, όποτε θέλουν. Το στήνουμε με βάση τις ανάγκες της επιχείρησής σας, πάνω στα δεδομένα του SoftOne.</p>
<p>Με την υπηρεσία B2B της SoftOne οι πελάτες σας κάνουν παραγγελίες, βλέπουν τα προϊόντα σας και την οικονομική τους καρτέλα με την επιχείρησή σας. Δεν χρειάζεται να σας τηλεφωνήσουν για ένα υπόλοιπο.</p>
''',
    for_whom=["Καταστήματα με e-shop σε WooCommerce και SoftOne στο κεντρικό", "Επιχειρήσεις που πουλούν και από φυσικό κατάστημα και online, από το ίδιο απόθεμα", "Εταιρείες χονδρικής που θέλουν να δέχονται παραγγελίες από πελάτες 24 ώρες το 24ωρο"],
    faq=[("Με ποιο e-shop συνδέεται;", "Η γέφυρα της Datalink συνδέει ηλεκτρονικά καταστήματα WooCommerce με το SoftOne ERP."),
         ("Τι συγχρονίζεται;", "Απόθεμα, είδη με τις παραλλαγές τους, κατηγορίες, πελάτες και παραγγελίες με στοιχεία αποστολής και πληρωμής."),
         ("Η σύνδεση είναι αμφίδρομη;", "Μπορεί να είναι αμφίδρομη ή μονόδρομη. Διαλέγετε τον τρόπο που ταιριάζει στην επιχείρησή σας."),
         ("Τι είναι το B2B κατάστημα;", "Είναι ηλεκτρονικό κατάστημα για επαγγελματίες πελάτες. Παραγγέλνουν μόνοι τους, με τις δικές τους τιμές, και βλέπουν την καρτέλα τους, πάνω στα δεδομένα του SoftOne.")],
    aside_extra='<div class="box"><h3>Δείτε demo</h3><p class="small">Soft1 My Customer / B2B, demo της SoftOne.</p><a class="btn btn-ghost btn-sm" href="https://webdemo.oncloud.gr/customer/Login.html?lang=el" rel="noopener">Άνοιγμα demo ' + ico("external-link") + '</a></div>',
    service_type="Διασύνδεση e-shop και B2B με SoftOne")
pages["luseis/eshop-b2b/"].update(
    title="Διασύνδεση e-shop (WooCommerce) με SoftOne & B2B | Datalink",
    desc="Γέφυρα WooCommerce με SoftOne ERP για απόθεμα, παραγγελίες, πελάτες και είδη σε πραγματικό χρόνο, και B2B καταστήματα για χονδρική. Από τη Datalink.")

sol_page("lianiki",
    "Λιανική: ταμεία και καταστήματα που μιλούν με το ERP",
    "Γρήγορο ταμείο, σωστές τιμές σε όλα τα καταστήματα και κάρτα πελάτη. Όλα ενημερώνουν αυτόματα το SoftOne ERP.",
    "<strong>Με λίγα λόγια:</strong> Συστήματα διαχείρισης λιανικής συνδεδεμένα με το <strong>SoftOne ERP</strong>, για καταστήματα, αλυσίδες και supermarket.",
    '''
<h2>Τι καλύπτει</h2>
<ul class="checks cols">
<li>Εύκολη διασύνδεση με το SoftOne ERP</li><li>Συμβατότητα με τον υπάρχοντα εξοπλισμό</li>
<li>Όλοι οι τρόποι πληρωμής</li><li>Αυτόματη ενημέρωση τιμών</li>
<li>Online, offline ή μικτή λειτουργία</li><li>Ανταλλαγή δεδομένων μεταξύ καταστημάτων</li>
<li>Κάρτα πελάτη (loyalty)</li><li>Καταγραφή συναλλαγών σε video</li>
</ul>
<h2>Για αλυσίδες και supermarket</h2>
<ul class="checks">
<li><strong>Κεντρικό (head office):</strong> συνολική και αναλυτική εικόνα όλων των καταστημάτων σε μία βάση.</li>
<li><strong>Φορητά τερματικά:</strong> απογραφή, παραλαβές, επιστροφές, έλεγχος τιμών και ετικέτες.</li>
<li><strong>SMS και email:</strong> καμπάνιες προς τους πελάτες σας.</li>
</ul>
<p>Δείτε και τις λύσεις ανά <a href="{{ROOT}}kladoi/#lianiki">κλάδο λιανικής</a>.</p>
''',
    for_whom=["Καταστήματα λιανικής με ένα ή περισσότερα ταμεία", "Αλυσίδες καταστημάτων με κεντρικό", "Supermarket, βιβλιοπωλεία, αρτοποιεία και ζαχαροπλαστεία"],
    faq=[("Δουλεύει το ταμείο αν πέσει το internet;", "Η λύση λιανικής μπορεί να δουλεύει online, offline ή μικτά. Ρυθμίζουμε μαζί τον τρόπο που ταιριάζει στα καταστήματά σας."),
         ("Κρατάω τον εξοπλισμό που έχω;", "Η λύση είναι συμβατή με τον υπάρχοντα εξοπλισμό. Ελέγχουμε μαζί τι έχετε πριν ξεκινήσουμε."),
         ("Αλλάζουν οι τιμές σε όλα τα καταστήματα μαζί;", "Ναι. Οι τιμές ενημερώνονται αυτόματα και τα δεδομένα ανταλλάσσονται μεταξύ καταστημάτων και κεντρικού."),
         ("Υποστηρίζει κάρτα πελάτη;", "Ναι, υποστηρίζει προγράμματα κάρτας πελάτη (loyalty).")],
    service_type="Διαχείριση λιανικής")
pages["luseis/lianiki/"].update(
    title="Διαχείριση λιανικής & ταμεία συνδεδεμένα με SoftOne | Datalink",
    desc="Ταμεία και καταστήματα συνδεδεμένα με το SoftOne ERP: τιμές, πληρωμές, κάρτα πελάτη, offline λειτουργία, κεντρικό και φορητά τερματικά. Από τη Datalink.")

sol_page("web-mobile",
    "Web και mobile εφαρμογές για όσους δουλεύουν εκτός γραφείου",
    "Πωλητές, τεχνικοί και στελέχη βλέπουν και ενημερώνουν τα δεδομένα του SoftOne από browser, κινητό ή tablet.",
    "<strong>Με λίγα λόγια:</strong> Web και mobile εφαρμογές (Android, iOS) με πρόσβαση στη μηχανογράφηση <strong>SoftOne</strong>, και κατασκευή ιστοσελίδων για την επιχείρησή σας.",
    '''
<h2>Web εφαρμογές</h2>
<p>Εξωτερικοί χρήστες, όπως πελάτες, συνεργάτες ή συνάδελφοι εκτός γραφείου, μπαίνουν στη μηχανογράφηση SoftOne από οποιονδήποτε browser, σε ασφαλές και ελεγχόμενο περιβάλλον.</p>
<h2>Mobile εφαρμογές</h2>
<p>Εφαρμογές για Android και iOS. Τα στελέχη σας βλέπουν τα δεδομένα της μηχανογράφησης από κινητό ή tablet, ακόμη και μακριά από το γραφείο.</p>
<h2>Ιστοσελίδες</h2>
<p>Κατασκευάζουμε εταιρικές ιστοσελίδες και ηλεκτρονικά καταστήματα, που μπορούν να συνδεθούν με το SoftOne. Δείτε <a href="{{ROOT}}luseis/eshop-b2b/">e-shop & B2B</a>.</p>
<h2>Soft1 360</h2>
<p>Η εφαρμογή Soft1 360 της SoftOne δίνει ασφαλή πρόσβαση στις περισσότερες λειτουργίες της μηχανογράφησης από οπουδήποτε και με οποιαδήποτε συσκευή.</p>
''',
    for_whom=["Πωλητές που παίρνουν παραγγελίες στον δρόμο", "Τεχνικοί και συνεργεία που δουλεύουν στον χώρο του πελάτη", "Στελέχη που θέλουν να βλέπουν τα νούμερα εκτός γραφείου", "Πελάτες και συνεργάτες που θέλετε να μπαίνουν στη μηχανογράφηση με ελεγχόμενη πρόσβαση"],
    faq=[("Σε ποια κινητά δουλεύουν οι εφαρμογές;", "Οι mobile εφαρμογές για το SoftOne λειτουργούν σε Android και iOS, σε κινητά και tablet."),
         ("Χρειάζεται εγκατάσταση για τις web εφαρμογές;", "Όχι. Οι web εφαρμογές ανοίγουν σε οποιονδήποτε browser."),
         ("Μπορούν οι πελάτες μου να μπαίνουν στη μηχανογράφηση;", "Ναι, με τις web εφαρμογές, σε ελεγχόμενο περιβάλλον. Βλέπουν και κάνουν μόνο ό,τι τους επιτρέπετε.")],
    aside_extra='<div class="box"><h3>Δείτε demo</h3><ul class="small" style="margin:0;padding-left:1.1em"><li><a href="https://demo.oncloud.gr/s360/web/Login.html" rel="noopener">S360 Web demo</a></li><li><a href="https://demo.oncloud.gr/s360/touch/" rel="noopener">S360 Touch Report demo</a></li></ul></div>',
    service_type="Web και mobile εφαρμογές")
pages["luseis/web-mobile/"].update(
    title="Web & mobile εφαρμογές για SoftOne, ιστοσελίδες | Datalink",
    desc="Πρόσβαση στο SoftOne ERP από browser, Android και iOS για πωλητές, τεχνικούς και στελέχη, και κατασκευή ιστοσελίδων. Από τη Datalink.")

# MARS (top level for visibility) ------------------------------------------
MARS_FAQ = [
    ("Τι είναι το MARS;", "Το MARS (My Advanced Reporting System) είναι σύστημα αναφορών για το SoftOne, που ανέπτυξε η Datalink. Φτιάχνετε και αλλάζετε μόνοι σας αναφορές από τα δεδομένα του SoftOne."),
    ("Με ποιο ERP λειτουργεί;", "Με το SoftOne."),
    ("Χρειάζεται εγκατάσταση στον υπολογιστή μου;", "Όχι. Το MARS ανοίγει από τον browser, σε υπολογιστή και κινητό."),
    ("Πρέπει να ξεκινήσω από το μηδέν;", "Όχι. Υπάρχουν έτοιμες Αναφορές Συστήματος, που τις τρέχετε όπως είναι ή τις αλλάζετε."),
    ("Μπορώ να έχω υπολογισμούς με τους κανόνες της εταιρείας μου;", "Ναι. Η Datalink ορίζει για εσάς δείκτες και αναλύσεις με τους κανόνες της εταιρείας σας."),
]
pages["mars/"] = dict(
    title="MARS: σύστημα αναφορών για SoftOne από τη Datalink",
    desc="Το MARS (My Advanced Reporting System) της Datalink: αναφορές στο SoftOne που αλλάζετε μόνοι σας. Φέτος vs πέρυσι, drill-down, Pareto, Excel, PDF, AI Assistant.",
    crumbs=[("mars/", "MARS")],
    schema=[{
        "@type": "SoftwareApplication", "@id": "https://mars-wiki.datalink.com.gr/#mars", "name": "MARS (My Advanced Reporting System)",
        "alternateName": "M.A.R.S.", "applicationCategory": "BusinessApplication", "operatingSystem": "Web browser",
        "description": "Σύστημα αναφορών για το SoftOne ERP. Αναφορές που αλλάζετε μόνοι σας, συγκρίσεις με πέρυσι, drill-down, Excel, PDF και AI Assistant.",
        "url": MARS_WIKI, "inLanguage": ["el", "en"], "publisher": {"@id": FINAL_URL + "/#org"}, "creator": {"@id": FINAL_URL + "/#org"},
        "sameAs": [MARS_WIKI],
    }, faq_schema(MARS_FAQ)],
    body=f'''
<div class="page-hero"><div class="wrap">{{{{CRUMBS}}}}
<span class="eyebrow">Δικό μας προϊόν</span>
<h1>MARS: οι αναφορές του SoftOne, όπως τις θέλετε εσείς</h1>
<p class="lead">Το MARS (My Advanced Reporting System) είναι το σύστημα αναφορών που ανέπτυξε η Datalink για το SoftOne. Διαλέγετε τι θα δείτε, για ποια περίοδο και με ποια φίλτρα. Το MARS απαντά από τα δεδομένα σας.</p>
<div class="btn-row" style="margin-top:22px"><a class="btn btn-primary" href="{MARS_WIKI}#demo" rel="noopener">Ζητήστε επίδειξη {ico("arrow-right")}</a><a class="btn btn-ghost" href="{MARS_WIKI}" rel="noopener">MARS Wiki: οδηγίες & τιμές {ico("external-link")}</a></div>
</div></div>
<section class="bg-ink mars"><div class="wrap mars-grid">
<div>
<h2>Στο MARS δεν περιμένετε νέα εκτύπωση. Αλλάζετε την αναφορά.</h2>
<ul class="mars-questions">
<li>Πώς πάμε σε σχέση με πέρυσι τέτοια μέρα;</li>
<li>Την ίδια αναφορά ανά πωλητή, ανά μήνα ή μόνο για έναν πελάτη;</li>
<li>Ποιοι πελάτες φέρνουν το 80% του τζίρου;</li>
<li>Ποιος πωλητής έπεσε, και σε ποιους πελάτες;</li>
<li>Πόσο πουλήσαμε χωρίς αυτές τις ομάδες ειδών;</li>
</ul>
</div>
<div class="stats">
<div class="stat"><b>650+</b><span>έτοιμοι δείκτες και αναλύσεις</span></div>
<div class="stat"><b>~1.000</b><span>έτοιμοι υπολογισμοί για πωλήσεις, αγορές, αποθήκη και οικονομικά</span></div>
<div class="stat"><b>10 λεπτά</b><span>για να είναι live</span></div>
<div class="stat"><b>5 χρόνια</b><span>ανάπτυξης σε πραγματικές επιχειρήσεις</span></div>
</div>
</div></section>
<section><div class="wrap">
<div class="section-head"><span class="eyebrow">Τι κάνει</span><h2>Όλα όσα χρειάζεστε για να διαβάσετε τα νούμερα</h2></div>
<div class="grid g3">
<div class="card"><div class="card-ico">{ico("search-check")}</div><h3>Εκατοντάδες διαστάσεις και φίλτρα</h3><p>Πελάτες, είδη, πωλητές, μήνες, κατηγορίες, σε όποιο συνδυασμό θέλετε.</p></div>
<div class="card"><div class="card-ico">{ico("chart-column")}</div><h3>Φέτος δίπλα στο πέρυσι</h3><p>Περίοδοι που υπολογίζονται μόνες τους, με διαφορά και ποσοστό μεταβολής στην ίδια αναφορά.</p></div>
<div class="card"><div class="card-ico">{ico("layers")}</div><h3>Drill-down</h3><p>Σύνοψη ανά διάσταση. Με ένα πάτημα ανοίγει η επόμενη, στην ίδια οθόνη.</p></div>
<div class="card"><div class="card-ico">{ico("gauge")}</div><h3>Θέση, ποσοστό, Pareto</h3><p>Ποιοι ανεβαίνουν, ποιοι πέφτουν, ποιοι πελάτες ή είδη φέρνουν τον τζίρο.</p></div>
<div class="card"><div class="card-ico">{ico("shield-check")}</div><h3>Ο καθένας βλέπει όσα πρέπει</h3><p>Ο διαχειριστής ορίζει ποιες εταιρείες, ποιους δείκτες και ποια δεδομένα βλέπει κάθε χρήστης.</p></div>
<div class="card"><div class="card-ico o">{ico("sparkles")}</div><h3>AI Assistant</h3><p>Ρωτάτε την ανοιχτή αναφορά σε απλά ελληνικά και παίρνετε κείμενο, πίνακα ή γράφημα.</p></div>
</div>
</div></section>
<section class="bg-sand"><div class="wrap two-col">
<div class="prose">
<h2>Για ποιον είναι</h2>
<p>Η ίδια αναφορά για όλους, με άλλα δεδομένα για τον καθένα: διοίκηση, διεύθυνση πωλήσεων, πωλητές, οικονομική διεύθυνση και IT.</p>
<ul class="checks">
<li>Ανοίγει από τον browser, σε υπολογιστή και κινητό, χωρίς εγκατάσταση.</li>
<li>Έτοιμες αναφορές από την πρώτη μέρα, που τις αλλάζετε και τις κρατάτε δικές σας.</li>
<li>Εξαγωγή σε Excel και PDF, και σύνδεσμοι για τον συνάδελφο.</li>
</ul>
<h2>Συχνές ερωτήσεις</h2>
{faq_html(MARS_FAQ)}
</div>
<aside class="aside">
<div class="box dark"><h3>MARS Wiki</h3><p>Οδηγίες χρήσης, «Οι 10 πληγές του CEO», MARS & AI, τιμοκατάλογος και σύγκριση με εργαλεία BI.</p><a class="btn btn-primary" href="{MARS_WIKI}" rel="noopener">mars-wiki.datalink.com.gr {ico("external-link")}</a></div>
<div class="box"><h3>Οι 10 πληγές του CEO</h3><p class="small">Δέκα προβλήματα που ζει κάθε διοίκηση με τις αναφορές, και πώς τα λύνει το MARS. Μια σειρά άρθρων στο blog μας.</p><a href="{{{{ROOT}}}}blog/oi-10-plighes-tou-ceo/">Διαβάστε τη σειρά {ico("arrow-right")}</a></div>
<div class="box"><h3>Επίδειξη με τις δικές σας ερωτήσεις</h3><p class="small">Φέρτε τρεις ερωτήσεις της επιχείρησής σας και δείτε τις απαντήσεις στο MARS.</p><a href="mailto:mars@datalink.com.gr">mars@datalink.com.gr</a></div>
</aside>
</div></section>
''' + cta_band("Δείτε το MARS με τα δικά σας δεδομένα", "Μια επίδειξη αρκεί για να δείτε τι αλλάζει στις αναφορές σας."),
)

# INDUSTRIES ---------------------------------------------------------------
def feat(items):
    return '<div class="feat">' + "".join(f'<div><h3>{esc(t)}</h3><p>{esc(d)}</p></div>' for t, d in items) + "</div>"

IND_CONTENT = {
    "viomihania": ("Κόστος, ιχνηλασιμότητα και αναλυτική λογιστική για τη σωστή εικόνα της παραγωγής.", [
        ("Κοστολόγηση παραγωγής", "Κόστος ετοίμων, συμπαράγωγων και υποπροϊόντων στην ίδια εργασία, για όποια περίοδο ορίσετε."),
        ("Ιχνηλασιμότητα προϊόντος", "Παρακολούθηση των προϊόντων σε όλες τις φάσεις της παραγωγής."),
        ("Αναλυτική λογιστική", "Αυτόματη ενημέρωση αναλυτικής λογιστικής, αποθήκης και κοστολογικών στοιχείων σε κάθε στάδιο."),
        ("Διαχείριση έργων", "Παρακολούθηση των έργων των πελατών σας μέσα από το ERP."),
    ]),
    "trofima": ("Παρτίδες, ημερομηνίες λήξης, ζύγιση και ασφάλεια τροφίμων.", [
        ("Παρτίδες και λήξεις", "Παρακολούθηση παρτίδων (lot numbers) με άμεση συσχέτιση της ημερομηνίας λήξης."),
        ("Ιχνηλασιμότητα", "Από την πρώτη ύλη μέχρι τον πελάτη, σε όλα τα στάδια."),
        ("Ζύγιση και καταγραφή", "Έλεγχος αποθεμάτων και τμηματοποίηση προϊόντων σε όλα τα στάδια της επεξεργασίας."),
        ("Προγραμματισμός αγορών", "Παραγγελίες αγορών (QuickOrder) σύμφωνα με την εποχικότητα και τις πωλήσεις σας. Υποστήριξη HACCP."),
    ]),
    "lianiki": ("Γρήγορο ταμείο, σωστό απόθεμα και πελάτες που επιστρέφουν.", [
        ("Απόθεμα σε πολλές αποθήκες", "Εναλλακτικοί κωδικοί, κατηγορίες ειδών, απογραφή και FIFO/LIFO."),
        ("Ταχύτητα στο ταμείο", "Ευρετήρια αναζήτησης ειδών σε πραγματικό χρόνο, πολλοί τρόποι πληρωμής."),
        ("Κάρτα πελάτη", "Σενάρια επιβράβευσης, πόντοι και προνόμια, αυτόματα."),
        ("Αυτόματες ανατιμήσεις", "Ομαδικές ή μεμονωμένες αλλαγές τιμών, για βιβλιοπωλεία και καταστήματα με πολλά είδη."),
    ]),
    "service": ("Εγγυήσεις, σειριακοί αριθμοί, κάρτες επισκευών και τεχνικοί στο πεδίο.", [
        ("Έλεγχος εγγύησης", "Αυτόματος έλεγχος για συσκευές, ανταλλακτικά και εργασίες που είναι στο σύστημα."),
        ("Serial numbers και εντολές εργασίας", "Παρακολούθηση σειριακών αριθμών και πλήρης διαδικασία service πάγκου."),
        ("Κάρτες επισκευών", "Κάρτα για κάθε επισκευή, με υπηρεσίες και ανταλλακτικά, χωρίς χαρτάκια."),
        ("Τεχνικοί στο πεδίο", "Ανάθεση εργασιών, ηλεκτρονικό δελτίο επίσκεψης από tablet ή κινητό, προγραμματισμένες συντηρήσεις και ενοικιάσεις."),
    ]),
}
ind_html = "".join(
    f'''<div class="ind" id="{k}"><div class="ind-head"><div class="card-ico">{ico(i)}</div><h2>{esc(t)}</h2><p class="muted">{esc(IND_CONTENT[k][0])}</p></div>{feat(IND_CONTENT[k][1])}</div>'''
    for k, i, t in INDUSTRIES)
pages["kladoi/"] = dict(
    title="Λύσεις ERP ανά κλάδο: βιομηχανία, τρόφιμα, λιανική, service | Datalink",
    desc="Λύσεις SoftOne ανά κλάδο: κοστολόγηση και ιχνηλασιμότητα για βιομηχανία, παρτίδες για τρόφιμα, ταμεία για λιανική, εγγυήσεις και επισκευές για service.",
    crumbs=[("kladoi/", "Κλάδοι")],
    body=f'''
<div class="page-hero"><div class="wrap">{{{{CRUMBS}}}}
<span class="eyebrow">Κλάδοι</span>
<h1>Λύσεις για τον τρόπο που δουλεύει ο κλάδος σας</h1>
<p class="lead">Το SoftOne ERP έχει εξειδικευμένες λειτουργίες για κάθε κλάδο. Εμείς διαλέγουμε όσες χρειάζεστε και τις στήνουμε σωστά.</p>
<div class="chips" style="margin-top:22px">{"".join(f'<a class="chip" href="#{k}">{ico(i)} {esc(t)}</a>' for k, i, t in INDUSTRIES)}</div>
</div></div>
<section><div class="wrap">{ind_html}</div></section>
''' + cta_band("Ο κλάδος σας δεν είναι εδώ;", "Πείτε μας πώς δουλεύετε. Το SoftOne καλύπτει πολύ περισσότερους κλάδους."),
)

# SUPPORT -------------------------------------------------------------------
pages["ypostiriksi/"] = dict(
    title="Υποστήριξη πελατών SoftOne: τηλέφωνο & απομακρυσμένη βοήθεια | Datalink",
    desc="Υποστήριξη για πελάτες της Datalink: τηλέφωνο 210 213 6377, απομακρυσμένη σύνδεση με AnyDesk, B2B, demos και επίπεδα υποστήριξης.",
    crumbs=[("ypostiriksi/", "Υποστήριξη")],
    body=f'''
<div class="page-hero"><div class="wrap">{{{{CRUMBS}}}}
<span class="eyebrow">Για πελάτες</span>
<h1>Υποστήριξη: λύνουμε το πρόβλημα χωρίς να έρθουμε στο γραφείο σας</h1>
<p class="lead">Καλέστε μας και ένας τεχνικός συνδέεται στον υπολογιστή σας με ασφάλεια, για να δει και να λύσει το θέμα.</p>
<div class="btn-row" style="margin-top:22px"><a class="btn btn-primary" href="tel:{PHONE_TEL}">{ico("phone")} {PHONE_DISPLAY}</a><a class="btn btn-ghost" href="mailto:{EMAIL}">{ico("mail")} {EMAIL}</a></div>
</div></div>
<section><div class="wrap">
<div class="section-head"><h2>Απομακρυσμένη σύνδεση σε 3 βήματα</h2></div>
<ol class="steps" style="grid-template-columns:repeat(3,1fr)">
<li><h3>Καλέστε μας</h3><p>Στο {PHONE_DISPLAY}. Ο τεχνικός σας λέει ποιο πρόγραμμα να ανοίξετε.</p></li>
<li><h3>Κατεβάστε το πρόγραμμα</h3><p>Το AnyDesk της Datalink, από το κουμπί παρακάτω. Ανοίγει χωρίς εγκατάσταση.</p></li>
<li><h3>Δώστε τον κωδικό</h3><p>Λέτε στον τεχνικό τον αριθμό που βλέπετε στην οθόνη και εγκρίνετε τη σύνδεση.</p></li>
</ol>
<div class="grid g2" style="margin-top:22px">
<div class="card"><div class="card-ico">{ico("monitor-down")}</div><h3>Datalink AnyDesk</h3><p>Το πρόγραμμα απομακρυσμένης σύνδεσης της Datalink για Windows.</p><a class="btn btn-dark btn-sm" style="margin-top:12px;align-self:flex-start" href="https://my.anydesk.com/v2/api/v2/custom-clients/downloads/public/PZMPAWZ6ICTC/AnyDeskClient.exe" rel="noopener">Λήψη AnyDesk</a></div>
</div>
<p class="note" style="margin-top:16px">Για την ασφάλειά σας: δίνετε πρόσβαση μόνο όταν μιλάτε με τεχνικό της Datalink στο {PHONE_DISPLAY}. Η σύνδεση κλείνει όταν κλείσετε το πρόγραμμα.</p>
</div></section>
<section class="bg-sand"><div class="wrap two-col">
<div class="prose">
<h2>Τι καλύπτει η υποστήριξη</h2>
<table class="t"><thead><tr><th>Υπηρεσία</th><th>Τι σημαίνει</th></tr></thead><tbody>
<tr><td>1ο επίπεδο</td><td>Ερωτήσεις χρήσης και καθημερινά θέματα.</td></tr>
<tr><td>2ο επίπεδο</td><td>Ρυθμίσεις, παραμετροποίηση και πιο σύνθετα προβλήματα.</td></tr>
<tr><td>3ο επίπεδο</td><td>Εξειδικευμένα τεχνικά θέματα, σε συνεργασία με τη SoftOne όπου χρειάζεται.</td></tr>
<tr><td>Διορθωτική συντήρηση</td><td>Διόρθωση όταν κάτι δεν λειτουργεί όπως πρέπει.</td></tr>
<tr><td>Εξελικτική συντήρηση</td><td>Αλλαγές και βελτιώσεις καθώς αλλάζει η επιχείρησή σας.</td></tr>
</tbody></table>
<p class="note">Οι περιγραφές των επιπέδων είναι σύντομη απόδοση. Οι όροι κάθε σύμβασης υποστήριξης συμφωνούνται μαζί σας.</p>
</div>
<aside class="aside">
<div class="box"><h3>Χρήσιμοι σύνδεσμοι</h3><ul class="small" style="margin:0;padding-left:1.1em">
<li><a href="https://datalink.oncloud.gr/b2b/Login.html?lang=el" rel="noopener">Datalink B2B (είσοδος πελατών)</a></li>
<li><a href="https://webdemo.oncloud.gr/customer/Login.html?lang=el" rel="noopener">Soft1 My Customer / B2B demo</a></li>
<li><a href="https://demo.oncloud.gr/s360/web/Login.html" rel="noopener">S360 Web demo</a></li>
<li><a href="https://demo.oncloud.gr/s360/touch/" rel="noopener">S360 Touch Report demo</a></li>
<li><a href="{MARS_WIKI}manual/index.html" rel="noopener">Οδηγίες MARS</a></li>
</ul></div>
<div class="box"><h3>Ώρες</h3><p class="small" style="margin:0">{HOURS}</p></div>
</aside>
</div></section>
''',
)

# COMPANY --------------------------------------------------------------------
TIMELINE = [
    ("2002", "Το ξεκίνημα", "Τον Μάιο του 2002 ιδρύεται η DataLink: Data όπως δεδομένα, Link όπως σύνδεση. Ξεκινά αμέσως συνεργασία με τη Singular."),
    ("2004", "Νέα γραφεία στο Γαλάτσι", "Δύο χρόνια μετά, η εταιρεία μεγαλώνει και μεταφέρεται σε νέα γραφεία με νέο εξοπλισμό."),
    ("2005", "Συνεργασία με τη SoftOne", "Η DataLink γίνεται από τους πρώτους συνεργάτες της SoftOne Technologies και μεγαλώνει την ομάδα της."),
    ("2010", "Σύμπραξη δυνάμεων", "Νέα σύμπραξη και μεταφορά σε μεγαλύτερο χώρο."),
    ("2013", "Στην πρώτη πεντάδα", "Από τους κορυφαίους συνεργάτες της SoftOne, στην πρώτη πεντάδα πανελλαδικά σε πιστοποιήσεις."),
    ("2015", "Ανάπτυξη", "Νέοι πελάτες και νέα μέλη στην ομάδα."),
    ("2016", "Δεύτερη θέση", "Δεύτερη θέση στις πιστοποιήσεις συνεργατών της SoftOne."),
    ("2017", "Excellence in Customer Service", "Βράβευση από τη SoftOne στο Ίδρυμα Σταύρος Νιάρχος, με 95% ικανοποίηση πελατών."),
    ("Σήμερα", "Κουρτίου 11-15, Γαλάτσι", "Στα νέα γραφεία μας, με ISO 9001:2015 και το δικό μας σύστημα αναφορών, το MARS."),
]
pages["etaireia/"] = dict(
    title="Η εταιρεία: Datalink, μηχανογράφηση από το 2002 | Datalink",
    desc="Η Datalink δραστηριοποιείται στη μηχανογράφηση επιχειρήσεων από το 2002. Συνεργάτης SoftOne από το 2005, ISO 9001:2015, βραβείο Excellence in Customer Service 2017.",
    crumbs=[("etaireia/", "Η εταιρεία")],
    schema=[{"@type": "AboutPage", "@id": SITE_URL + "/etaireia/#about", "about": {"@id": FINAL_URL + "/#org"}}],
    body=f'''
<div class="page-hero"><div class="wrap">{{{{CRUMBS}}}}
<span class="eyebrow">Η εταιρεία</span>
<h1>Είμαστε η Datalink. Από το 2002 στη μηχανογράφηση επιχειρήσεων.</h1>
<p class="lead">Παρέχουμε αξιόπιστες και ολοκληρωμένες λύσεις πληροφορικής, ώστε οι επιχειρήσεις να αξιοποιούν σωστά τα μηχανογραφικά τους συστήματα. Με εξειδικευμένο προσωπικό στις εφαρμογές της SoftOne.</p>
</div></div>
<section><div class="wrap">{team_photo()}<div class="two-col">
<div>
<h2>Η ιστορία μας</h2>
<ol class="timeline">{"".join(f'<li><time>{y}</time><div><h3>{esc(t)}</h3><p>{esc(d)}</p></div></li>' for y, t, d in TIMELINE)}</ol>
</div>
<aside class="aside">
<div class="box"><h3>Γιατί εμάς</h3><ul class="checks small"><li>Εμπειρία από το 2002</li><li>Ποιότητα με ISO 9001:2015</li><li>Αξιοπιστία</li><li>Άμεση εξυπηρέτηση, και από απόσταση</li><li>Εξειδίκευση στη SoftOne</li><li>Ευελιξία στις ανάγκες σας</li></ul></div>
<div class="box"><h3>Στοιχεία</h3><dl class="kv small"><dt>Έδρα</dt><dd>{ADDRESS}</dd><dt>ΓΕΜΗ</dt><dd>{GEMI}</dd><dt>Τηλ.</dt><dd><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></dd><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></dl></div>
</aside>
</div></div></section>
<section class="bg-sand" id="poiotita"><div class="wrap grid g2">
<div class="card"><div class="card-ico">{ico("shield-check")}</div><h3>ISO 9001:2015</h3><p>Σύστημα Διαχείρισης Ποιότητας ΕΛΟΤ EN ISO 9001:2015 για την <strong>παροχή υπηρεσιών εγκατάστασης, παραμετροποίησης και υποστήριξης συστημάτων μηχανογράφησης</strong>. Οι διεργασίες πιστοποιήθηκαν από τον ανεξάρτητο φορέα TÜV Hellas και αξιολογούνται διαρκώς.</p></div>
<div class="card" id="vraveio"><div class="card-ico o">{ico("award")}</div><h3>Excellence in Customer Service</h3><p>Στις 10/10/2017, στην εκδήλωση της SoftOne για τη σειρά Soft1 Series 5 στο Ίδρυμα Σταύρος Νιάρχος, η Datalink βραβεύτηκε για την εξυπηρέτηση πελατών. Η διάκριση προήλθε από έρευνα της SoftOne σε όλη την εγκατεστημένη βάση πελατών της: <strong>95% συνολική ικανοποίηση</strong>.</p></div>
</div></section>
''' + cta_band(),
)

# CONTACT ----------------------------------------------------------------------
TOPICS = [("", "Γενική ερώτηση"), ("demo", "Επίδειξη"), ("erp", "ERP SoftOne"), ("crm", "CRM"), ("cloud", "Cloud ERP"),
          ("mydata-ilektroniki-timologisi", "myDATA / ηλεκτρονική τιμολόγηση"), ("mars", "MARS"), ("eshop-b2b", "E-shop / B2B"),
          ("lianiki", "Λιανική"), ("web-mobile", "Web / mobile"), ("ypostiriksi", "Υποστήριξη")]
pages["epikoinonia/"] = dict(
    title="Επικοινωνία: 210 213 6377, Γαλάτσι | Datalink",
    desc="Επικοινωνήστε με τη Datalink: τηλέφωνο 210 213 6377, email info@datalink.com.gr, Κουρτίου 11-15, Γαλάτσι. Ζητήστε επίδειξη SoftOne ή MARS.",
    crumbs=[("epikoinonia/", "Επικοινωνία")],
    schema=[{"@type": "ContactPage", "@id": SITE_URL + "/epikoinonia/#contact", "about": {"@id": FINAL_URL + "/#org"}}],
    body=f'''
<div class="page-hero"><div class="wrap">{{{{CRUMBS}}}}
<span class="eyebrow">Επικοινωνία</span>
<h1>Μιλήστε μαζί μας</h1>
<p class="lead">Τηλεφωνήστε, στείλτε email ή γράψτε μας παρακάτω. Θα σας απαντήσει άνθρωπος που ξέρει το SoftOne.</p>
</div></div>
<section><div class="wrap contact-grid">
<div>
<ul class="contact-list">
<li><div class="card-ico">{ico("phone")}</div><div><b>Τηλέφωνο</b><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></div></li>
<li><div class="card-ico">{ico("mail")}</div><div><b>Email</b><a href="mailto:{EMAIL}">{EMAIL}</a></div></li>
<li><div class="card-ico">{ico("map-pin")}</div><div><b>Διεύθυνση</b><span>{ADDRESS}, 111 46 Αθήνα</span><br><a class="small" href="{MAPS}" rel="noopener">Άνοιγμα στον χάρτη {ico("external-link")}</a></div></li>
<li><div class="card-ico">{ico("clock")}</div><div><b>Ώρες</b><span>{HOURS}</span></div></li>
<li><div class="card-ico o">{ico("chart-column")}</div><div><b>MARS</b><a href="mailto:mars@datalink.com.gr">mars@datalink.com.gr</a></div></li>
</ul>
</div>
<form class="f" id="contact-form" action="mailto:{EMAIL}" method="post" enctype="text/plain" novalidate>
<h2 style="font-size:1.4rem;margin:0">Στείλτε μας μήνυμα</h2>
<p class="small muted" style="margin:0">Συμπληρώστε τα στοιχεία και πατήστε «Αποστολή». Θα ανοίξει το πρόγραμμα email σας με το μήνυμα έτοιμο, για να το στείλετε.</p>
<div class="row2"><label>Ονοματεπώνυμο *<input name="name" autocomplete="name" required maxlength="120"></label><label>Εταιρεία<input name="company" autocomplete="organization" maxlength="120"></label></div>
<div class="row2"><label>Email *<input type="email" name="email" autocomplete="email" required maxlength="160"></label><label>Τηλέφωνο<input type="tel" name="phone" autocomplete="tel" maxlength="40"></label></div>
<label>Θέμα<select name="topic" id="topic">{"".join(f'<option value="{v}">{esc(t)}</option>' for v, t in TOPICS)}</select></label>
<label>Μήνυμα *<textarea name="message" required maxlength="1500" placeholder="Πείτε μας τι χρειάζεστε"></textarea></label>
<button class="btn btn-primary" type="submit">Αποστολή μηνύματος {ico("arrow-right")}</button>
<p class="form-status" id="f-status" role="status" aria-live="polite"></p>
<p class="small muted" style="margin:0">Δείτε πώς χρησιμοποιούμε τα στοιχεία σας στην <a href="../aporrito/">πολιτική απορρήτου</a>. Δεν άνοιξε κάτι; Στείλτε email απευθείας στο <a href="mailto:{EMAIL}">{EMAIL}</a> ή καλέστε στο <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.</p>
</form>
</div></section>
<script>
(function(){{var f=document.getElementById('contact-form'),t=document.getElementById('topic'),st=document.getElementById('f-status');
var q=new URLSearchParams(location.search).get('thema');if(q){{for(var i=0;i<t.options.length;i++)if(t.options[i].value===q)t.selectedIndex=i;}}
f.addEventListener('submit',function(e){{e.preventDefault();if(!f.checkValidity()){{f.reportValidity();return;}}
var d=new FormData(f),th=t.options[t.selectedIndex].text;
var b='Όνομα: '+d.get('name')+'\\nΕταιρεία: '+(d.get('company')||'-')+'\\nEmail: '+d.get('email')+'\\nΤηλέφωνο: '+(d.get('phone')||'-')+'\\nΘέμα: '+th+'\\n\\n'+d.get('message');
location.href='mailto:'+'info'+String.fromCharCode(64)+'datalink.com.gr'+'?subject='+encodeURIComponent('Site Datalink: '+th+' ('+d.get('name')+')')+'&body='+encodeURIComponent(b);
st.className='form-status ok';st.textContent='Άνοιξε το πρόγραμμα email σας με το μήνυμα έτοιμο. Πατήστε «Αποστολή» εκεί.';}});}})();
</script>
''',
)

# ENGLISH --------------------------------------------------------------------------
SOL_EN = [
    ("erp", "layers", "SoftOne ERP", "Commercial and financial management, inventory, production, accounting and payroll in one system.",
     ["Accounting, banks, payments and fixed assets", "Sales, purchasing and inventory", "Production planning and costing", "Payroll, standalone or linked to the ERP"],
     "Available as a perpetual licence, as an ASK subscription that includes new versions, or as a cloud service."),
    ("crm", "users", "CRM", "Contacts, sales activities, quotes and reminders, on the same data as the ERP.",
     ["Contacts and accounts", "Opportunities, quotes, orders and campaigns", "Automatic alerts and reminders", "Call-centre integration"], ""),
    ("cloud", "cloud", "Cloud ERP", "SoftOne Cloud ERP runs in Microsoft data centres on Azure. No server in the office, work from anywhere.",
     ["No hardware investment", "No server maintenance", "Backups in the cloud", "Access from office, home or phone"], ""),
    ("mydata-ilektroniki-timologisi", "file-check", "myDATA & e-invoicing", "Connection to myDATA, the Greek tax authority's (AADE) e-books platform, and e-invoicing through SoftOne services.",
     ["ECOS myDATA by SoftOne works with any ERP", "ERP set up so documents are transmitted correctly", "SoftOne e-invoicing: send and archive invoices in one click"], ""),
    ("eshop-b2b", "shopping-cart", "E-shop & B2B", "A WooCommerce–SoftOne bridge that keeps stock, orders and customers in sync, and B2B stores for wholesale.",
     ["Stock, items, variants and categories in sync", "Online orders created in SoftOne with shipping and payment details", "One-way or two-way sync", "B2B portal: customers order and see their account statement"], ""),
    ("lianiki", "store", "Retail & POS", "Tills and stores linked to SoftOne ERP, with central management and loyalty cards.",
     ["Works with existing equipment", "Online, offline or mixed operation", "Automatic price updates and data exchange between stores", "Loyalty card programmes"], ""),
    ("web-mobile", "monitor-smartphone", "Web & mobile apps", "Access to SoftOne from any browser, phone or tablet, and website development.",
     ["Web apps for external users in a controlled environment", "Mobile apps for Android and iOS", "Soft1 360 for most ERP functions on any device", "Company websites and online stores"], ""),
]
SOL_EN_NAMES = [x[2] for x in SOL_EN]
EN_NOTE = '<p class="small muted">Our services are for businesses in Greece, and most of this site is in Greek. Pages marked “in Greek” open the Greek version.</p>'


def en_cta(title="Let’s talk about your business", text="Tell us how you work today. We will show you in practice what changes with SoftOne and MARS."):
    return f'''<section><div class="wrap"><div class="cta">
<div><h2>{title}</h2><p>{text}</p></div>
<div class="btn-row"><a class="btn btn-primary" href="tel:{PHONE_TEL}">{ico("phone")} +30 {PHONE_DISPLAY}</a><a class="btn btn-light" href="{{{{ROOT}}}}en/contact/">Contact us {ico("arrow-right")}</a></div>
</div></div></section>'''


pages["en/"] = dict(
    title="Datalink | SoftOne ERP partner in Athens, since 2002",
    desc="Datalink installs, configures and supports SoftOne ERP, CRM, Cloud ERP, myDATA, e-shop and B2B for businesses in Greece. Creator of MARS reporting for SoftOne.",
    body=f'''
<section class="hero"><div class="wrap hero-grid">
<div>
<span class="eyebrow">Datalink · SoftOne partner since 2005</span>
<h1>Business software <span class="hl">since 2002</span>.</h1>
<p class="lead">Datalink, based in Athens, installs, configures and supports SoftOne ERP and everything around it: CRM, cloud, myDATA, e-shop and B2B. And with MARS, our own reporting system, you see your numbers the way you want.</p>
<div class="btn-row"><a class="btn btn-primary" href="{{{{ROOT}}}}en/contact/">Contact us {ico("arrow-right")}</a><a class="btn btn-ghost" href="tel:{PHONE_TEL}">{ico("phone")} +30 {PHONE_DISPLAY}</a><a class="btn btn-ghost" href="{{{{ROOT}}}}en/mars/">{ico("chart-column")} See MARS</a></div>
</div>
{hero_art()}
</div></section>
<section class="bg-sand"><div class="wrap">
<div class="facts" role="list">
<div class="fact" role="listitem"><b>2002</b><span>In business software for Greek companies.</span></div>
<div class="fact" role="listitem"><b>2005</b><span>One of SoftOne’s first partners.</span></div>
<div class="fact" role="listitem"><b>ISO</b><span>9001:2015 quality system, certified by TÜV Hellas.</span></div>
<div class="fact" role="listitem"><b>95%</b><span>Customer satisfaction in SoftOne’s survey, Excellence in Customer Service award.</span></div>
</div></div></section>
<section><div class="wrap">
<div class="section-head"><span class="eyebrow">Solutions</span><h2>What we do</h2></div>
<div class="grid g4">{"".join(f'<a class="card" href="{{{{ROOT}}}}en/solutions/#{s[0]}"><div class="card-ico">{ico(s[1])}</div><h3>{esc(s[2])}</h3><p>{esc(s[3])}</p></a>' for s in SOL_EN)}
<a class="card" href="{{{{ROOT}}}}en/mars/"><div class="card-ico o">{ico("chart-column")}</div><h3>MARS reporting</h3><p>Our own reporting system on SoftOne data: this year next to last year, drill-down, Excel and PDF.</p></a></div>
{EN_NOTE}
</div></section>
''' + en_cta(),
)

pages["en/solutions/"] = dict(
    title="Solutions: SoftOne ERP, CRM, Cloud, myDATA, e-shop | Datalink",
    desc="SoftOne ERP, CRM, Cloud ERP on Azure, myDATA and e-invoicing, WooCommerce and B2B, retail and mobile apps. Implementation and support by Datalink in Athens.",
    crumbs=[("en/solutions/", "Solutions")],
    schema=[{"@type": "Service", "@id": SITE_URL + f"/en/solutions/#{s[0]}", "name": s[2], "description": s[3],
             "provider": {"@id": FINAL_URL + "/#org"}, "areaServed": {"@type": "Country", "name": "Greece"}, "inLanguage": "en"} for s in SOL_EN],
    body=f'''
<div class="page-hero"><div class="wrap">{{{{CRUMBS}}}}
<span class="eyebrow">Solutions</span>
<h1>Solutions around SoftOne ERP</h1>
<p class="lead">We install, configure and support SoftOne ERP and the applications that connect it to your daily work. We work in four steps: we learn how you work, install on your server or in the cloud, configure it to your processes, and support you by phone and remote connection.</p>
</div></div>
<section><div class="wrap prose">
{"".join(f'<h2 id="{s[0]}">{esc(s[2])}</h2><p>{esc(s[3])}</p><ul class="checks">' + "".join(f"<li>{esc(b)}</li>" for b in s[4]) + "</ul>" + (f"<p>{esc(s[5])}</p>" if s[5] else "") + f'<p class="small"><a href="{{{{ROOT}}}}luseis/{s[0]}/" hreflang="el">Full page (in Greek)</a></p>' for s in SOL_EN)}
<h2 id="mars">MARS reporting</h2>
<p>MARS is the reporting system we built for SoftOne. <a href="{{{{ROOT}}}}en/mars/">Read about MARS</a>.</p>
{EN_NOTE}
</div></section>
''' + en_cta(),
)

MARS_FAQ_EN = [
    ("What is MARS?", "MARS (My Advanced Reporting System) is a reporting system for SoftOne ERP developed by Datalink. You build and change your own reports from SoftOne data."),
    ("Which ERP does it work with?", "With SoftOne."),
    ("Do I need to install anything?", "No. MARS runs in the browser, on computers and phones."),
    ("Do I start from scratch?", "No. Ready-made system reports are included. You run them as they are or change them."),
]
pages["en/mars/"] = dict(
    title="MARS: reporting system for SoftOne ERP by Datalink",
    desc="MARS (My Advanced Reporting System) by Datalink: SoftOne reports you change yourself. This year vs last year, drill-down, Pareto, Excel, PDF and an AI Assistant.",
    crumbs=[("en/mars/", "MARS")],
    schema=[faq_schema(MARS_FAQ_EN)],
    body=f'''
<div class="page-hero"><div class="wrap">{{{{CRUMBS}}}}
<span class="eyebrow">{ico("chart-column")} Our own product</span>
<h1>MARS: SoftOne reports, the way you want them</h1>
<p class="lead">MARS (My Advanced Reporting System) is the reporting system Datalink built for SoftOne. You choose what to see, for which period and with which filters. MARS answers from your data.</p>
<div class="btn-row" style="margin-top:22px"><a class="btn btn-primary" href="{MARS_WIKI}" rel="noopener">MARS Wiki {ico("external-link")}</a><a class="btn btn-ghost" href="mailto:mars@datalink.com.gr">{ico("mail")} mars@datalink.com.gr</a></div>
</div></div>
<section class="bg-sand"><div class="wrap"><div class="facts" role="list">
<div class="fact" role="listitem"><b>650+</b><span>Ready-made indicators and analyses</span></div>
<div class="fact" role="listitem"><b>~1,000</b><span>Ready-made calculations for sales, purchasing, inventory and finance</span></div>
<div class="fact" role="listitem"><b>10 min</b><span>To go live</span></div>
<div class="fact" role="listitem"><b>5 years</b><span>Of development in real businesses</span></div>
</div></div></section>
<section><div class="wrap prose">
<h2>What it does</h2>
<ul class="checks">
<li><strong>Hundreds of dimensions and filters:</strong> customers, items, salespeople, months and categories, in any combination.</li>
<li><strong>This year next to last year:</strong> periods that calculate themselves, with the difference and percentage change in the same report.</li>
<li><strong>Drill-down:</strong> a summary by one dimension, and one click opens the next on the same screen.</li>
<li><strong>Rank, share, Pareto:</strong> who is rising, who is falling, which customers or items bring in the revenue.</li>
<li><strong>Each user sees what they should:</strong> the administrator sets which companies, indicators and data each user sees.</li>
<li><strong>AI Assistant:</strong> ask the open report a question in plain language and get text, a table or a chart.</li>
<li><strong>Export</strong> to Excel and PDF, and links to share with a colleague.</li>
</ul>
<h2>Frequently asked questions</h2>
{faq_html(MARS_FAQ_EN)}
</div></section>
''' + en_cta("See MARS with your own data", "One demo is enough to see what changes in your reports."),
)

pages["en/about/"] = dict(
    title="About Datalink: SoftOne partner in Athens since 2005",
    desc="Datalink has worked in business software since May 2002 and with SoftOne since 2005. ISO 9001:2015 by TÜV Hellas and SoftOne’s Excellence in Customer Service award.",
    crumbs=[("en/about/", "About")],
    body=f'''
<div class="page-hero"><div class="wrap">{{{{CRUMBS}}}}
<span class="eyebrow">About</span>
<h1>We are Datalink. In business software since 2002.</h1>
<p class="lead">Data as in data, Link as in connection. We help Greek businesses work in a more organised way with SoftOne.</p>
</div></div>
<section><div class="wrap prose">
<h2>Our story</h2>
<ul class="checks">
<li><strong>2002:</strong> Datalink is founded in May 2002.</li>
<li><strong>2004:</strong> we move to new offices in Galatsi, Athens.</li>
<li><strong>2005:</strong> we become one of the first partners of SoftOne Technologies.</li>
<li><strong>2013:</strong> among SoftOne’s top five partners nationwide in certifications.</li>
<li><strong>2016:</strong> second place in SoftOne partner certifications.</li>
<li><strong>2017:</strong> SoftOne’s Excellence in Customer Service award, with 95% customer satisfaction.</li>
<li><strong>Today:</strong> at Kourtiou 11-15, Galatsi, with ISO 9001:2015 and our own reporting system, MARS.</li>
</ul>
<h2>Quality</h2>
<p>Datalink runs an ISO 9001:2015 quality management system, certified by TÜV Hellas, for the installation, configuration and support of business software.</p>
<h2>The award</h2>
<p>On 10 October 2017, at SoftOne’s Soft1 Series 5 event at the Stavros Niarchos Foundation, Datalink received the Excellence in Customer Service award. It came from SoftOne’s survey of its whole installed customer base: 95% overall satisfaction.</p>
<p class="small"><a href="{{{{ROOT}}}}etaireia/" hreflang="el">Full page (in Greek)</a></p>
</div></section>
''' + en_cta(),
)

pages["en/contact/"] = dict(
    title="Contact Datalink: +30 210 213 6377, Galatsi, Athens",
    desc="Contact Datalink: phone +30 210 213 6377, email info@datalink.com.gr, Kourtiou 11-15, Galatsi, Athens. Monday to Friday, 09:00–18:00.",
    crumbs=[("en/contact/", "Contact")],
    schema=[{"@type": "ContactPage", "@id": SITE_URL + "/en/contact/#contact", "about": {"@id": FINAL_URL + "/#org"}, "inLanguage": "en"}],
    body=f'''
<div class="page-hero"><div class="wrap">{{{{CRUMBS}}}}
<span class="eyebrow">Contact</span>
<h1>Talk to us</h1>
<p class="lead">Call or email us. A person who knows SoftOne will answer.</p>
</div></div>
<section><div class="wrap">
<ul class="contact-list">
<li><div class="card-ico">{ico("phone")}</div><div><b>Phone</b><a href="tel:{PHONE_TEL}">+30 {PHONE_DISPLAY}</a></div></li>
<li><div class="card-ico">{ico("mail")}</div><div><b>Email</b><a href="mailto:{EMAIL}">{EMAIL}</a></div></li>
<li><div class="card-ico">{ico("map-pin")}</div><div><b>Address</b><span>Kourtiou 11-15, 111 46 Galatsi, Athens, Greece</span><br><a class="small" href="{MAPS}" rel="noopener">Open in maps {ico("external-link")}</a></div></li>
<li><div class="card-ico">{ico("clock")}</div><div><b>Hours</b><span>{HOURS_EN} (Greek time)</span></div></li>
<li><div class="card-ico o">{ico("chart-column")}</div><div><b>MARS</b><a href="mailto:mars@datalink.com.gr">mars@datalink.com.gr</a></div></li>
</ul>
{EN_NOTE}
</div></section>
''',
)


# MAILTO FORMS (κοινό script) ------------------------------------------------------
def mailto_js(form_id, subject_prefix, ok_msg="Άνοιξε το πρόγραμμα email σας με το μήνυμα έτοιμο. Πατήστε «Αποστολή» εκεί."):
    """Μαζεύει τα πεδία της φόρμας (data-l = ετικέτα) και ανοίγει το email του επισκέπτη."""
    return f'''<script>
(function(){{var f=document.getElementById('{form_id}'),st=f.querySelector('.form-status');
var q=new URLSearchParams(location.search);
f.querySelectorAll('[data-q]').forEach(function(el){{var v=q.get(el.getAttribute('data-q'));if(!v)return;
if(el.type==='checkbox'){{if(el.value===v)el.checked=true;}}else{{for(var i=0;i<el.options.length;i++)if(el.options[i].value===v)el.selectedIndex=i;}}}});
f.addEventListener('submit',function(e){{e.preventDefault();if(!f.checkValidity()){{f.reportValidity();return;}}
var lines=[],seen={{}};
f.querySelectorAll('[data-l]').forEach(function(el){{var l=el.getAttribute('data-l');if(seen[l])return;
var v;if(el.type==='checkbox'){{seen[l]=1;v=[].map.call(f.querySelectorAll('[data-l="'+l+'"]:checked'),function(c){{return c.getAttribute('data-t')||c.value;}}).join(', ');}}
else if(el.tagName==='SELECT'){{v=el.options[el.selectedIndex].text;}}else v=el.value.trim();
lines.push(l+': '+(v||'-'));}});
var n=(f.querySelector('[name=name]')||{{}}).value||'';
location.href='mailto:'+'info'+String.fromCharCode(64)+'datalink.com.gr'+'?subject='+encodeURIComponent('{subject_prefix} ('+n+')')+'&body='+encodeURIComponent(lines.join('\\n'));
st.className='form-status ok';st.textContent='{ok_msg}';}});}})();
</script>'''


def contact_fields():
    return '''<div class="row2"><label>Ονοματεπώνυμο *<input name="name" data-l="Όνομα" autocomplete="name" required maxlength="120"></label><label>Εταιρεία<input name="company" data-l="Εταιρεία" autocomplete="organization" maxlength="120"></label></div>
<div class="row2"><label>Email *<input type="email" name="email" data-l="Email" autocomplete="email" required maxlength="160"></label><label>Τηλέφωνο *<input type="tel" name="phone" data-l="Τηλέφωνο" autocomplete="tel" required maxlength="40"></label></div>'''


def checks(name, label, items, q=None):
    return (f'<fieldset class="choices"><legend>{label}</legend><div class="choice-grid">' + "".join(
        f'<label class="choice"><input type="checkbox" name="{name}" value="{v}" data-t="{esc(t)}" data-l="{label.rstrip(" *")}"{(" data-q=" + chr(34) + q + chr(34)) if q else ""}> <span>{esc(t)}</span></label>'
        for v, t in items) + '</div></fieldset>')


# DEMO -------------------------------------------------------------------------------
DEMO_SOLUTIONS = [(s[0], s[2]) for s in SOLUTIONS]
pages["demo/"] = dict(
    title="Ζητήστε επίδειξη SoftOne ERP ή MARS | Datalink",
    desc="Κλείστε επίδειξη για SoftOne ERP, CRM, Cloud, myDATA, e-shop/B2B, λιανική ή MARS. Διαλέξτε τι θέλετε να δείτε και πότε σας βολεύει.",
    crumbs=[("demo/", "Ζητήστε επίδειξη")],
    body=f'''
<div class="page-hero"><div class="wrap">{{{{CRUMBS}}}}
<span class="eyebrow">{ico("presentation")} Επίδειξη</span>
<h1>Ζητήστε επίδειξη</h1>
<p class="lead">Πείτε μας τι θέλετε να δείτε και πότε σας βολεύει. Θα σας καλέσουμε για να κλείσουμε ραντεβού.</p>
</div></div>
<section><div class="wrap contact-grid">
<div>
<h2 style="font-size:1.35rem">Πώς γίνεται</h2>
<ol class="steps">
<li><h3>Στέλνετε το αίτημα</h3><p>Διαλέγετε λύσεις και ώρες που σας βολεύουν.</p></li>
<li><h3>Σας τηλεφωνούμε</h3><p>Μαθαίνουμε πώς δουλεύετε σήμερα και τι θέλετε να λύσετε.</p></li>
<li><h3>Βλέπετε το σύστημα</h3><p>Η επίδειξη εστιάζει στα δικά σας θέματα, όχι σε γενική παρουσίαση.</p></li>
</ol>
<div class="box" style="margin-top:22px"><h3>Βιάζεστε;</h3><p class="small">Καλέστε μας στο <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>. Ώρες: {HOURS}.</p></div>
<div class="box" style="margin-top:14px"><h3>Δοκιμάστε μόνοι σας</h3><p class="small">Η SoftOne έχει ανοιχτά demos για το <a href="https://webdemo.oncloud.gr/customer/Login.html?lang=el" rel="noopener">Soft1 My Customer / B2B</a> και το <a href="https://demo.oncloud.gr/s360/web/Login.html" rel="noopener">S360 Web</a>. Για το MARS δείτε το <a href="{MARS_WIKI}" rel="noopener">MARS Wiki</a>.</p></div>
</div>
<form class="f" id="demo-form" action="mailto:{EMAIL}" method="post" enctype="text/plain" novalidate>
<h2 style="font-size:1.4rem;margin:0">Τι θέλετε να δείτε;</h2>
{checks("lusi", "Λύσεις", DEMO_SOLUTIONS, q="lusi")}
{contact_fields()}
<div class="row2"><label>Χρήστες του συστήματος<select name="users" data-l="Χρήστες"><option value="">Δεν ξέρω ακόμη</option><option>1-5</option><option>6-20</option><option>21-50</option><option>Πάνω από 50</option></select></label>
<label>Τι χρησιμοποιείτε σήμερα;<input name="current" data-l="Σημερινό σύστημα" maxlength="120" placeholder="π.χ. SoftOne, άλλο ERP, Excel"></label></div>
<label>Πού προτιμάτε την επίδειξη;<select name="where" data-l="Τρόπος"><option>Online, με σύνδεση από τον υπολογιστή μου</option><option>Στα γραφεία της Datalink, στο Γαλάτσι</option><option>Στην επιχείρησή μας</option></select></label>
{checks("days", "Μέρες που βολεύουν", [("Δε", "Δευτέρα"), ("Τρ", "Τρίτη"), ("Τε", "Τετάρτη"), ("Πε", "Πέμπτη"), ("Πα", "Παρασκευή")])}
{checks("time", "Ώρες που βολεύουν", [("pr", "09:00–12:00"), ("me", "12:00–15:00"), ("ap", "15:00–18:00")])}
<label>Κάτι που θέλετε να δούμε μαζί;<textarea name="message" data-l="Σημειώσεις" maxlength="1200" placeholder="π.χ. πώς βγαίνουν οι πωλήσεις ανά πελάτη, πώς στέλνω στο myDATA"></textarea></label>
<button class="btn btn-primary" type="submit">Αποστολή αιτήματος {ico("arrow-right")}</button>
<p class="form-status" role="status" aria-live="polite"></p>
<p class="small muted" style="margin:0">Με το «Αποστολή» ανοίγει το πρόγραμμα email σας με το αίτημα έτοιμο. Δείτε την <a href="../aporrito/">πολιτική απορρήτου</a>.</p>
</form>
</div></section>
{mailto_js("demo-form", "Αίτημα επίδειξης")}
''',
)

# CAREERS -----------------------------------------------------------------------------
CAREER_AREAS = [("ypostiriksi", "Υποστήριξη πελατών SoftOne"), ("ylopoiisi", "Υλοποίηση και παραμετροποίηση ERP"),
                ("logistiki", "Λογιστική και μισθοδοσία στο ERP"), ("anaptyxi", "Ανάπτυξη λογισμικού (MARS, web)"), ("allo", "Κάτι άλλο")]
pages["karriera/"] = dict(
    title="Καριέρα στη Datalink: θέσεις και βιογραφικά | Datalink",
    desc="Θέλετε να δουλέψετε σε έργα SoftOne ERP και στο MARS; Στείλτε το βιογραφικό σας στη Datalink, Γαλάτσι Αθήνας.",
    crumbs=[("karriera/", "Καριέρα")],
    body=f'''
<div class="page-hero"><div class="wrap">{{{{CRUMBS}}}}
<span class="eyebrow">{ico("briefcase")} Καριέρα</span>
<h1>Δουλέψτε μαζί μας</h1>
<p class="lead">Από το 2002 βοηθάμε ελληνικές επιχειρήσεις να δουλεύουν πιο οργανωμένα με το SoftOne. Αν σας ενδιαφέρει η μηχανογράφηση, θέλουμε να σας γνωρίσουμε.</p>
</div></div>
<section><div class="wrap two-col">
<article class="prose">
<h2>Τι κάνουμε</h2>
<ul class="checks">
<li>Εγκαθιστούμε και παραμετροποιούμε το SoftOne ERP σε επιχειρήσεις διαφορετικών κλάδων.</li>
<li>Υποστηρίζουμε τους πελάτες μας με τηλέφωνο και απομακρυσμένη σύνδεση.</li>
<li>Αναπτύσσουμε το <a href="{{{{ROOT}}}}mars/">MARS</a>, το δικό μας σύστημα αναφορών για το SoftOne.</li>
<li>Δουλεύουμε με σύστημα ποιότητας ISO 9001:2015.</li>
</ul>
<h2>Ανοιχτές θέσεις</h2>
<p>Αυτή τη στιγμή δεν έχουμε ανακοινώσει ανοιχτή θέση. Δεχόμαστε όμως βιογραφικά, και όταν ανοίξει θέση που σας ταιριάζει, θα σας καλέσουμε.</p>
<h2>Πώς στέλνετε βιογραφικό</h2>
<p>Συμπληρώστε τη φόρμα. Θα ανοίξει το πρόγραμμα email σας με το μήνυμα έτοιμο, και εκεί <strong>επισυνάπτετε το βιογραφικό σας</strong> (PDF). Μπορείτε επίσης να γράψετε απευθείας στο <a href="mailto:{EMAIL}?subject=%CE%92%CE%B9%CE%BF%CE%B3%CF%81%CE%B1%CF%86%CE%B9%CE%BA%CF%8C">{EMAIL}</a>.</p>
<p class="small muted">Χρησιμοποιούμε το βιογραφικό σας μόνο για να αξιολογήσουμε αν ταιριάζετε σε θέση στη Datalink. Δεν το δίνουμε σε τρίτους, και μπορείτε να ζητήσετε να το διαγράψουμε όποτε θέλετε. Δείτε την <a href="{{{{ROOT}}}}aporrito/">πολιτική απορρήτου</a>.</p>
</article>
<aside class="aside">
<form class="f" id="cv-form" action="mailto:{EMAIL}" method="post" enctype="text/plain" novalidate>
<h2 style="font-size:1.25rem;margin:0">Στείλτε βιογραφικό</h2>
<label>Ονοματεπώνυμο *<input name="name" data-l="Όνομα" autocomplete="name" required maxlength="120"></label>
<label>Email *<input type="email" name="email" data-l="Email" autocomplete="email" required maxlength="160"></label>
<label>Τηλέφωνο<input type="tel" name="phone" data-l="Τηλέφωνο" autocomplete="tel" maxlength="40"></label>
{checks("area", "Τι σας ενδιαφέρει", CAREER_AREAS)}
<label>Λίγα λόγια για εσάς<textarea name="message" data-l="Σημείωμα" maxlength="1200" placeholder="Εμπειρία, γνώσεις, τι ψάχνετε"></textarea></label>
<button class="btn btn-primary" type="submit">Συνέχεια στο email {ico("arrow-right")}</button>
<p class="form-status" role="status" aria-live="polite"></p>
</form>
</aside>
</div></section>
{mailto_js("cv-form", "Βιογραφικό", "Άνοιξε το πρόγραμμα email σας. Επισυνάψτε το βιογραφικό σας και πατήστε «Αποστολή».")}
''',
)

# PRIVACY ------------------------------------------------------------------------
STATS_SENTENCE = "" if (ANALYTICS_ON or GA_ON) else " Δεν έχει ούτε άλλα εργαλεία μέτρησης επισκεψιμότητας."
PRIVACY_LEAD = ("Σύντομα και καθαρά: τι μετράμε, με ποια εργαλεία και τι επιλέγετε εσείς." if GA_ON else "Σύντομα και καθαρά: αυτό το site δεν σας παρακολουθεί.")
if GA_ON:
    COOKIES_SECTION = ('<h2 id="cookies">Cookies</h2>\n<p>Το site βάζει cookies μόνο αν τα αποδεχτείτε. Χωρίς την άδειά σας δεν φορτώνει καν το Google Analytics. '
        'Δεν έχει Facebook Pixel ή διαφημίσεις. Οι γραμματοσειρές και τα εικονίδια φορτώνουν από το ίδιο το site.</p>\n'
        '<div class="table-wrap"><table class="small"><thead><tr><th>Όνομα</th><th>Ποιος</th><th>Σκοπός</th><th>Διάρκεια</th></tr></thead><tbody>'
        '<tr><td><code>_ga</code>, <code>_ga_*</code></td><td>Google Analytics</td><td>Μέτρηση επισκέψεων, μόνο αν πατήσετε «Αποδοχή»</td><td>έως 2 χρόνια</td></tr>'
        '<tr><td><code>dl-consent</code> (αποθήκευση στον browser, όχι cookie)</td><td>Datalink</td><td>Θυμάται την επιλογή σας, για να μη σας ξαναρωτάμε</td><td>μέχρι να την αλλάξετε</td></tr>'
        '<tr><td><code>dl-look</code> (αποθήκευση στον browser, όχι cookie)</td><td>Datalink</td><td>Θυμάται την εμφάνιση που διαλέξατε (θέμα, μέγεθος), μόνο αν την αλλάξετε</td><td>μέχρι να την αλλάξετε</td></tr>'
        '</tbody></table></div>\n'
        '<p>Το Google Analytics καταγράφει ποιες σελίδες ανοίγετε, από πού ήρθατε, τη συσκευή και την κατά προσέγγιση περιοχή σας. Τα δεδομένα τα επεξεργάζεται η Google '
        '(<a href="https://policies.google.com/privacy" rel="noopener">πολιτική απορρήτου Google</a>) και μπορεί να μεταφερθούν εκτός ΕΕ, με τις εγγυήσεις του EU-US Data Privacy Framework. '
        'Δεν χρησιμοποιούμε τα δεδομένα για διαφημίσεις.</p>\n'
        '<p><button type="button" class="btn btn-ghost btn-sm" data-cc-open>Αλλαγή ρυθμίσεων cookies</button> Αν ανακαλέσετε τη συγκατάθεση, σβήνουμε τα cookies του Google Analytics.</p>\n')
else:
    COOKIES_SECTION = ('<h2 id="cookies">Cookies</h2>\n<p>Το site δεν βάζει cookies. Αν αλλάξετε την εμφάνιση από το «Aa» (θέμα, μέγεθος), η επιλογή σας μένει μόνο στον browser σας (<code>dl-look</code>), για να τη βρίσκετε την επόμενη φορά. Δεν στέλνεται πουθενά. Δεν έχει Google Analytics, Facebook Pixel ή διαφημίσεις.' + STATS_SENTENCE +
        " Οι γραμματοσειρές και τα εικονίδια φορτώνουν από το ίδιο το site, όχι από Google ή άλλες υπηρεσίες. Γι' αυτό δεν εμφανίζουμε μήνυμα για cookies: η αποθήκευση μιας προτίμησης που ζητήσατε εσείς δεν χρειάζεται συγκατάθεση.</p>\n")
STATS_SECTION = ("<h2>Μέτρηση επισκεψιμότητας</h2>\n<p>Για να ξέρουμε ποιες σελίδες διαβάζονται, χρησιμοποιούμε το Cloudflare Web Analytics. "
    "Μετράει συνολικά τις επισκέψεις (σελίδα, χώρα, τύπος συσκευής, από πού ήρθατε) χωρίς cookies και χωρίς να σας αναγνωρίζει ή να σας ακολουθεί σε άλλα sites. "
    "Δείτε την <a href=\"https://www.cloudflare.com/privacypolicy/\" rel=\"noopener\">πολιτική απορρήτου της Cloudflare</a>."
    + (" Το Google Analytics, που βάζει cookies, λειτουργεί μόνο αν το αποδεχτείτε (δείτε παραπάνω)." if GA_ON else "") + "</p>\n") if ANALYTICS_ON else ""
pages["aporrito/"] = dict(
    title="Πολιτική απορρήτου και cookies | Datalink",
    desc="Πολιτική απορρήτου της Datalink: το site δεν χρησιμοποιεί cookies, η φόρμα ανοίγει το δικό σας email και τα στοιχεία σας χρησιμοποιούνται μόνο για να σας απαντήσουμε.",
    crumbs=[("aporrito/", "Απόρρητο & cookies")],
    body=f'''
<div class="page-hero"><div class="wrap">{{{{CRUMBS}}}}
<h1>Πολιτική απορρήτου και cookies</h1>
<p class="lead">{PRIVACY_LEAD}</p>
</div></div>
<section><div class="wrap prose">
<h2>Ποιος είναι υπεύθυνος</h2>
<p>Υπεύθυνη για τα στοιχεία που μας στέλνετε είναι η Datalink, {ADDRESS}, ΓΕΜΗ {GEMI}. Για κάθε θέμα απορρήτου γράψτε στο <a href="mailto:{EMAIL}">{EMAIL}</a> ή καλέστε στο <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.</p>
{COOKIES_SECTION}{STATS_SECTION}<h2>Φόρμα επικοινωνίας</h2>
<p>Η φόρμα δεν στέλνει τίποτα σε server. Όταν πατάτε «Αποστολή», ανοίγει το δικό σας πρόγραμμα email με το μήνυμα έτοιμο, και το στέλνετε εσείς. Μέχρι να το στείλετε, τα στοιχεία δεν φεύγουν από τη συσκευή σας.</p>
<h2>Τι κάνουμε με τα στοιχεία σας</h2>
<p>Όταν μας στέλνετε email ή μας καλείτε, χρησιμοποιούμε το όνομα, την εταιρεία, το email, το τηλέφωνο και το μήνυμά σας μόνο για να σας απαντήσουμε και, αν συνεργαστούμε, για την υποστήριξή σας. Δεν τα πουλάμε και δεν τα δίνουμε σε τρίτους για διαφήμιση. Τα κρατάμε όσο χρειάζεται για αυτόν τον σκοπό ή όσο ορίζει ο νόμος.</p>
<h2>Βιογραφικά</h2>
<p>Όταν μας στέλνετε βιογραφικό, το χρησιμοποιούμε μόνο για να αξιολογήσουμε αν ταιριάζετε σε θέση στη Datalink. Δεν το δίνουμε σε τρίτους και το διαγράφουμε όταν μας το ζητήσετε.</p>
<h2>Σύνδεσμοι σε άλλα sites</h2>
<p>Το site έχει συνδέσμους σε άλλες υπηρεσίες: Google Maps, LinkedIn, Facebook, YouTube, Instagram, το MARS Wiki, τα demos της SoftOne και το πρόγραμμα απομακρυσμένης υποστήριξης AnyDesk. Όταν ανοίγετε κάποιον από αυτούς, ισχύει η πολιτική απορρήτου εκείνης της υπηρεσίας.</p>
<h2>Απομακρυσμένη υποστήριξη</h2>
<p>Με το AnyDesk ο τεχνικός μας βλέπει την οθόνη σας μόνο όταν εσείς του δώσετε τον κωδικό και αποδεχτείτε τη σύνδεση. Μπορείτε να τη διακόψετε όποτε θέλετε.</p>
<h2>Φιλοξενία</h2>
<p>Το site φιλοξενείται στο GitHub Pages. Όπως κάθε web server, μπορεί να καταγράφει τεχνικά στοιχεία της επίσκεψης, όπως τη διεύθυνση IP, για λόγους ασφάλειας. Η Datalink δεν έχει πρόσβαση σε αυτά.</p>
<h2>Τα δικαιώματά σας</h2>
<p>Σύμφωνα με τον Γενικό Κανονισμό Προστασίας Δεδομένων (GDPR), μπορείτε να ζητήσετε πρόσβαση, διόρθωση ή διαγραφή των στοιχείων σας, ή να αντιταχθείτε στη χρήση τους, στο <a href="mailto:{EMAIL}">{EMAIL}</a>. Αν θεωρείτε ότι δεν σεβαστήκαμε τα δικαιώματά σας, μπορείτε να απευθυνθείτε στην <a href="https://www.dpa.gr/" rel="noopener">Αρχή Προστασίας Δεδομένων Προσωπικού Χαρακτήρα</a>.</p>
<p class="note">Τελευταία ενημέρωση: {TODAY}.</p>
</div></section>
''',
)

# 404 ------------------------------------------------------------------------------
NOT_FOUND = f'''
<div class="page-hero"><div class="wrap">
<span class="eyebrow">Σφάλμα 404</span>
<h1>Αυτή η σελίδα δεν υπάρχει πια</h1>
<p class="lead">Το site της Datalink ανανεώθηκε και κάποιες διευθύνσεις άλλαξαν. Δοκιμάστε από εδώ:</p>
<div class="btn-row" style="margin-top:22px"><a class="btn btn-primary" href="{SITE_URL}/">Αρχική</a><a class="btn btn-ghost" href="{SITE_URL}/luseis/">Λύσεις</a><a class="btn btn-ghost" href="{SITE_URL}/epikoinonia/">Επικοινωνία</a></div>
</div></div>
<section><div class="wrap"><div class="grid g4">{sol_cards(root=SITE_URL + "/")}</div></div></section>
'''

# BLOG -----------------------------------------------------------------------------
blog.register(pages, esc=esc, ico=ico, cta_band=cta_band, faq_html=faq_html, faq_schema=faq_schema,
              SITE_URL=SITE_URL, FINAL_URL=FINAL_URL)

# ------------------------------------------------------------------ redirects
REDIRECTS = {
    "εμεις/": "etaireia/", "timelineselida/": "etaireia/", "διασφάλιση-ποιότητας/": "etaireia/#poiotita",
    "βραβευση/": "etaireia/#vraveio", "επικοινωνια/": "epikoinonia/", "privacypolicy/": "aporrito/",
    "συστηματα-erp/": "luseis/erp/", "συστηματα-crm/": "luseis/crm/", "εφαρμογεσ-λογιστικησ/": "luseis/erp/#logistiki",
    "μισθοδοσια/": "luseis/erp/#misthodosia", "διαχειριση-λιανικησ/": "luseis/lianiki/", "cloud/": "luseis/cloud/",
    "my-data/": "luseis/mydata-ilektroniki-timologisi/", "κατασκευή-b2b/": "luseis/eshop-b2b/",
    "διασύνδεση-e-shop-softone/": "luseis/eshop-b2b/", "web-mobile-apps/": "luseis/web-mobile/",
    "web-design-development/": "luseis/web-mobile/", "mars.html": "mars/",
    "βιομηχανιεσ/": "kladoi/#viomihania", "φαρμακοβιομηχανιεσ/": "kladoi/#viomihania", "security/": "kladoi/",
    "security-2/": "kladoi/", "supermarket/": "kladoi/#lianiki", "supermarket-2/": "kladoi/#lianiki", "λιανικη/": "kladoi/#lianiki",
    "βιβλιοπωλεια/": "kladoi/#lianiki", "αρτοποιεια-ζαχαροπλαστεια/": "kladoi/#trofima", "εμπόριο-τροφίμων-κρεάτων/": "kladoi/#trofima",
    "service/": "kladoi/#service", "service-2/": "kladoi/#service", "εμποριο-ανταλλακτικων/": "kladoi/#service",
    "συντηρηση-εγκαταστασεων/": "kladoi/#service",
}


def redirect_html(target):
    url = SITE_URL + "/" + target
    return f'''<!DOCTYPE html><html lang="el"><head><meta charset="utf-8"><title>Η σελίδα μεταφέρθηκε | Datalink</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{url}"><meta http-equiv="refresh" content="0; url={url}">
</head><body><p>Η σελίδα μεταφέρθηκε. <a href="{url}">Συνέχεια</a>.</p></body></html>
'''


# ------------------------------------------------------------------ write
# Προστασία από spam: τα email δεν γράφονται «καθαρά» μέσα στο HTML, για να μην τα μαζεύουν bots.
# Τα links γίνονται href="#" data-em="<ανάποδα>" και τα συμπληρώνει το EMAIL_JS· το κείμενο μπαίνει με HTML entities.
_EMAIL_RE = re.compile(r'([a-z0-9._-]+)@datalink\.com\.gr')
EMAIL_JS = ("<script>document.querySelectorAll('a[data-em]').forEach(function(a){"
            "a.href='mailto:'+a.getAttribute('data-em').split('').reverse().join('');});</script>")


def protect_emails(html):
    html = re.sub(r'href="mailto:([a-z0-9._-]+@datalink\.com\.gr)"',
                  lambda m: 'href="#" data-em="' + m.group(1)[::-1] + '"', html)
    html = re.sub(r'action="mailto:[^"]*"', 'action="#"', html)
    html = _EMAIL_RE.sub(lambda m: m.group(1) + "&#64;datalink&#46;com&#46;gr", html)
    if "data-em=" in html:
        html = html.replace("</body>", EMAIL_JS + "</body>", 1)
    return html


def write(rel, content):
    if rel.endswith(".html"):
        content = protect_emails(content)
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def main():
    build_themes_css()
    for path, d in pages.items():
        write(path + "index.html", page(path, d["title"], d["desc"], d["body"], crumbs=d.get("crumbs"), schema=d.get("schema"),
                                        og_type=d.get("og_type", "website"), article_meta=d.get("article_meta")))
    write("404.html", page("", "Η σελίδα δεν βρέθηκε | Datalink", "Η σελίδα δεν βρέθηκε.", NOT_FOUND)
          .replace('content="index, follow, max-image-preview:large"', 'content="noindex"'))
    for src, dst in REDIRECTS.items():
        write(src if src.endswith(".html") else src + "index.html", redirect_html(dst))

    urls = "".join(f"<url><loc>{SITE_URL}/{p}</loc><lastmod>{TODAY}</lastmod></url>\n" for p in pages)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    if PREVIEW:
        robots = "# Προεπισκόπηση: οι σελίδες έχουν noindex μέχρι να μεταφερθεί το domain.\nUser-agent: *\nAllow: /\n"
    else:
        robots = "User-agent: *\nAllow: /\n"
    cname = ROOT / "CNAME"
    if PREVIEW:
        cname.unlink(missing_ok=True)
    else:
        write("CNAME", FINAL_URL.split("://", 1)[1] + "\n")
    write("robots.txt", robots + f"\nSitemap: {SITE_URL}/sitemap.xml\n")

    sol_lines = "\n".join(
        f"- [{s[2]}]({SITE_URL}/{'mars/' if s[0] == 'mars' else 'luseis/' + s[0] + '/'}): {s[3]}" for s in SOLUTIONS)
    faq_lines = "\n".join(f"### {q}\n{a}\n" for q, a in FAQ_HOME)
    write("llms.txt", f"""# Datalink

> Η Datalink είναι ελληνική εταιρεία μηχανογράφησης επιχειρήσεων στο Γαλάτσι Αθήνας, ενεργή από τον Μάιο του 2002. Είναι συνεργάτης της SoftOne από το 2005 και εγκαθιστά, παραμετροποιεί και υποστηρίζει το SoftOne ERP και τις εφαρμογές του. Έχει ISO 9001:2015 (TÜV Hellas) και το βραβείο Excellence in Customer Service της SoftOne (2017, 95% ικανοποίηση). Ανέπτυξε το MARS, σύστημα αναφορών για το SoftOne.

## Βασικά στοιχεία
- Επωνυμία: Datalink (DataLink)
- Διεύθυνση: Κουρτίου 11-15, Γαλάτσι, Αττική
- Τηλέφωνο: {PHONE_DISPLAY} ({PHONE_TEL})
- Email: info [at] datalink.com.gr
- Ωράριο: {HOURS}
- Αρ. ΓΕΜΗ: {GEMI}
- Site: {FINAL_URL}
- MARS Wiki: {MARS_WIKI}

## Λύσεις
{sol_lines}
- [Λύσεις ανά κλάδο]({SITE_URL}/kladoi/): βιομηχανία, τρόφιμα, λιανική, service.
- [Υποστήριξη]({SITE_URL}/ypostiriksi/): τηλέφωνο και απομακρυσμένη σύνδεση (AnyDesk).
- [Η εταιρεία]({SITE_URL}/etaireia/): ιστορία από το 2002, ISO, βραβεία.
- [Επικοινωνία]({SITE_URL}/epikoinonia/)

## Άρθρα (blog)
- [Όλα τα άρθρα]({SITE_URL}/blog/)
{blog.llms_lines(SITE_URL)}

## English
- [Datalink in English]({SITE_URL}/en/): SoftOne ERP partner in Athens since 2005, in business software since 2002.
- [Solutions]({SITE_URL}/en/solutions/): SoftOne ERP, CRM, Cloud ERP, myDATA, e-shop/B2B, retail, web & mobile.
- [MARS]({SITE_URL}/en/mars/): reporting system for SoftOne ERP by Datalink.

## Συχνές ερωτήσεις
{faq_lines}""")
    print(f"OK: {len(pages)} pages, {len(REDIRECTS)} redirects")


if __name__ == "__main__":
    main()
