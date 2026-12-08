# Datalink – Νέο site

Το νέο site για το [datalink.com.gr](https://datalink.com.gr). Στατικό HTML, χωρίς WordPress, φιλοξενία στο GitHub Pages (branch `main`, ρίζα).

Προεπισκόπηση: https://datalinkoe.github.io/Datalink_new_site/

## Πώς αλλάζει το περιεχόμενο

Όλα τα κείμενα βρίσκονται στο `tools/build.py`. Μετά από αλλαγή:

```
python3 tools/build.py
```

Ξαναγράφει όλες τις σελίδες, το `sitemap.xml`, το `robots.txt` και το `llms.txt`. Το στυλ είναι στο `assets/site.css`.

## Δομή

| Σελίδα | Διεύθυνση |
| --- | --- |
| Αρχική | `/` |
| Λύσεις | `/luseis/` και `/luseis/erp/`, `crm/`, `cloud/`, `mydata-ilektroniki-timologisi/`, `eshop-b2b/`, `lianiki/`, `web-mobile/` |
| MARS | `/mars/` (σύνδεσμος στο https://mars-wiki.datalink.com.gr/) |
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

## Πριν μπει στο datalink.com.gr

1. Στο `tools/build.py`: `PREVIEW = False` και `SITE_URL = "https://datalink.com.gr"`, μετά `python3 tools/build.py`.
2. Αρχείο `CNAME` με `datalink.com.gr` και ρύθμιση DNS.
3. Google Search Console: νέο sitemap και αίτημα αφαίρεσης των spam σελίδων του παλιού site.

## Άδειες

Γραμματοσειρά Inter (SIL OFL, `assets/fonts/OFL-Inter.txt`). Εικονίδια Lucide (ISC, `tools/LICENSE-lucide.txt`).
