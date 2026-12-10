# Datalink – Νέο site

Το νέο site για το [datalink.com.gr](https://datalink.com.gr). Στατικό HTML, χωρίς WordPress, φιλοξενία στο GitHub Pages (branch `main`, ρίζα).

Προεπισκόπηση: https://datalinkoe.github.io/Datalink_new_site/

## Πώς αλλάζει το περιεχόμενο

Όλα τα κείμενα βρίσκονται στο `tools/build.py`. Μετά από αλλαγή:

```
python3 tools/build.py
```

Ξαναγράφει όλες τις σελίδες, το `sitemap.xml`, το `robots.txt` και το `llms.txt`. Το στυλ είναι στο `assets/site.css`. Θέματα εμφάνισης (Εταιρικό, Τεχνολογικό, Κλασικό, εποχικά): δείτε το [THEMES.md](THEMES.md).

## Δομή

| Σελίδα | Διεύθυνση |
| --- | --- |
| Αρχική | `/` |
| Λύσεις | `/luseis/` και `/luseis/erp/`, `crm/`, `cloud/`, `mydata-ilektroniki-timologisi/`, `eshop-b2b/`, `lianiki/`, `web-mobile/` |
| MARS | Δεν έχει σελίδα εδώ: το μενού πάει στο https://mars-wiki.datalink.com.gr/ (το `/mars/` και το `/en/mars/` ανακατευθύνουν) |
| Κλάδοι | `/kladoi/` |
| Υποστήριξη | `/ypostiriksi/` |
| Η εταιρεία | `/etaireia/` |
| Επικοινωνία | `/epikoinonia/` |
| Απόρρητο | `/aporrito/` |

Οι φάκελοι με ελληνικά ονόματα (π.χ. `συστηματα-erp/`) είναι ανακατευθύνσεις από τα παλιά URLs του WordPress, για να μη χαθούν θέσεις στο Google.

## SEO και GEO

- Κάθε σελίδα: δικό της title, meta description, ένα H1, canonical, Open Graph.
- Structured data (JSON-LD): Organization/ProfessionalService, WebSite, WebPage, BreadcrumbList, Service, SoftwareApplication (MARS), FAQPage.
- `llms.txt` με τα βασικά στοιχεία της εταιρείας για μηχανές AI.
- Χωρίς cookies, analytics ή διαφημιστικά scripts.

## Launch στο datalink.com.gr

Μία ρύθμιση: `PREVIEW = False` στο `tools/build.py`. Όλα τα βήματα στο [LAUNCH_CHECKLIST.md](LAUNCH_CHECKLIST.md).

Επισκεψιμότητα: Cloudflare Web Analytics, χωρίς cookies (`CF_ANALYTICS_TOKEN`), και Google Analytics 4 μόνο μετά από «Αποδοχή» στη μπάρα cookies (`GA4_ID`, Consent Mode v2). Επαλήθευση Search Console / Bing: `GOOGLE_SITE_VERIFICATION`, `BING_SITE_VERIFICATION`. Όλα μπαίνουν μόνο με `PREVIEW = False`.

## Περιεχόμενο που προσθέτετε εσείς

- Λογότυπα πελατών: `assets/clients/`
- Μαρτυρίες: `data/testimonials.json`
- Screenshot MARS και φωτογραφία ομάδας: `assets/img/`

Κάθε ενότητα εμφανίζεται μόνο όταν υπάρχει το υλικό.

## Άδειες

Γραμματοσειρά Inter (SIL OFL, `assets/fonts/OFL-Inter.txt`). Εικονίδια Lucide (ISC, `tools/LICENSE-lucide.txt`).
