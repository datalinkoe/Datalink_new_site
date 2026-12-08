# Λίστα για το launch στο datalink.com.gr

Μέχρι το launch το site είναι προεπισκόπηση: `noindex` σε όλες τις σελίδες, ώστε η Google να μην καταχωρίσει το αντίγραφο στο github.io. Ελέγχεται από **μία** ρύθμιση (`PREVIEW`). Η κίτρινη μπάρα έχει αφαιρεθεί (`SHOW_PREVIEW_BANNER = False`).

## 1. Πριν αλλάξει οτιδήποτε

- [ ] Τελικός έλεγχος κειμένων, ωραρίου (`HOURS` στο `tools/build.py`) και στοιχείων επικοινωνίας.
- [ ] Δοκιμή της φόρμας: ανοίγει το email του επισκέπτη με το μήνυμα έτοιμο προς info@datalink.com.gr.
- [ ] Πλήρες backup του παλιού WordPress (αρχεία και βάση).
- [ ] Λίστα όλων των URL του παλιού site από το sitemap του (για τον έλεγχο των redirects).
- [ ] Cloudflare Web Analytics (δωρεάν, χωρίς cookies): dash.cloudflare.com → Web Analytics → Add a site → `datalink.com.gr` → αντιγραφή του token στο `CF_ANALYTICS_TOKEN`. Δεν χρειάζεται να αλλάξει το DNS. Το script μπαίνει μόνο όταν `PREVIEW = False`, και η πολιτική απορρήτου προσθέτει μόνη της την παράγραφο για τη μέτρηση.
- [ ] Google Analytics 4: analytics.google.com → Admin → Create property «Datalink» → Web stream `https://datalink.com.gr` → αντιγραφή του Measurement ID (`G-...`) στο `GA4_ID`. Με το ID εμφανίζεται αυτόματα η μπάρα cookies (Αποδοχή / Απόρριψη), το link «Ρυθμίσεις cookies» στο footer και ο πίνακας cookies στην πολιτική απορρήτου. Στο GA: Admin → Data settings → Data retention όπως θέλετε, και απενεργοποίηση του Google Signals (δεν χρειάζεται).
- [ ] Google Search Console → Add property → «URL prefix» `https://datalink.com.gr/` → μέθοδος «HTML tag»: ο κωδικός του `content="..."` στο `GOOGLE_SITE_VERIFICATION`. (Εναλλακτικά «Domain» με εγγραφή TXT στο DNS.)
- [ ] Bing Webmaster Tools (τροφοδοτεί και το ChatGPT search / Copilot): εισαγωγή από το Search Console, ή meta tag στο `BING_SITE_VERIFICATION`.

## 2. Ενεργοποίηση

- [x] Στο `tools/build.py`: `PREVIEW = False` (launch PR).
- [ ] `python3 tools/build.py`. Με `PREVIEW = False` αυτόματα:
  - φεύγει το `noindex` από όλες τις σελίδες,
  - τα canonical URLs, το Open Graph και το JSON-LD δείχνουν στο `https://datalink.com.gr/...`,
  - το `sitemap.xml` γράφεται με URLs του datalink.com.gr,
  - το `robots.txt` δείχνει στο `https://datalink.com.gr/sitemap.xml`,
  - δημιουργείται το αρχείο `CNAME` με `datalink.com.gr`.
- [ ] Commit και push στο `main`.

## 3. Domain και DNS (TopHost)

Τρέχουσα κατάσταση (έλεγχος 8/12/2026): nameservers `ns403/ns404.grserver.gr` (TopHost). Το `datalink.com.gr` και το `mail.datalink.com.gr` δείχνουν στον ίδιο server της TopHost (213.158.90.196). Το email (MX → `mail.datalink.com.gr`) μένει εκεί.

**Σειρά:** πρώτα merge του launch PR (ορίζει το custom domain στο GitHub μέσω του `CNAME`), αμέσως μετά οι αλλαγές DNS.

Στο TopHost: Πίνακας ελέγχου → Domains → datalink.com.gr → Διαχείριση DNS (DNS Zone Editor):

| Όνομα | Τύπος | Τώρα | Νέα τιμή |
|---|---|---|---|
| `datalink.com.gr` | A | 213.158.90.196 | **4 εγγραφές:** 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153 |
| `datalink.com.gr` | AAAA | 2a00:1c98:1010:1::ba | **4 εγγραφές:** 2606:50c0:8000::153, 2606:50c0:8001::153, 2606:50c0:8002::153, 2606:50c0:8003::153 (ή διαγραφή της AAAA) |
| `www` | CNAME | datalink.com.gr | **datalinkoe.github.io** |

**ΜΗΝ αλλάξετε:** `mail` (A 213.158.90.196), MX, TXT/SPF, `mars-wiki`, ούτε άλλες εγγραφές email (autodiscover, DKIM). **ΜΗΝ ακυρώσετε το hosting στην TopHost**: εκεί είναι το email.

- [ ] GitHub → Settings → Pages: το Custom domain γράφει `datalink.com.gr` και ο έλεγχος DNS περνάει.
- [ ] Μόλις βγει το πιστοποιητικό (λίγα λεπτά έως 1 ώρα): «Enforce HTTPS».
- [ ] Προαιρετικά: GitHub → Settings (λογαριασμού) → Pages → «Add a verified domain», για προστασία από κατάληψη του domain.

## 4. Έλεγχος μετά το launch

- [ ] `https://datalink.com.gr/` και `https://www.datalink.com.gr/` ανοίγουν το νέο site με HTTPS.
- [ ] Όλα τα εσωτερικά links δουλεύουν στο νέο domain (μενού, footer, κάρτες, κουμπιά, 404).
- [ ] View source σε 2-3 σελίδες: δεν υπάρχει `noindex`, το canonical είναι `https://datalink.com.gr/...`.
- [ ] `https://datalink.com.gr/sitemap.xml`, `/robots.txt` και `/llms.txt` ανοίγουν.
- [ ] Redirects από τα παλιά URL: δοκιμάστε π.χ. `/συστηματα-erp/`, `/my-data/`, `/βιομηχανιεσ/`, `/επικοινωνια/`, `/mars.html`. Η πλήρης λίστα είναι στο `REDIRECTS` του `tools/build.py`.
- [ ] Παλιά URL που δεν καλύπτονται (π.χ. `/?page_id=13036`, spam άρθρα, `/shop/`) πέφτουν στη σελίδα 404, που δείχνει τις βασικές σελίδες.
- [ ] Φόρμα επικοινωνίας: μία δοκιμή από κινητό και μία από υπολογιστή.
- [ ] Έλεγχος του structured data στο [Rich Results Test](https://search.google.com/test/rich-results).

## 5. Google και καθαρισμός

- [ ] Google Search Console: «Verify» και υποβολή του νέου `sitemap.xml`. Το ίδιο στο Bing Webmaster Tools.
- [ ] Cloudflare Web Analytics: την επόμενη μέρα εμφανίζονται επισκέψεις.
- [ ] Google Analytics: Αποδοχή στη μπάρα και έλεγχος στο Realtime ότι μετράει. Μετά «Ρυθμίσεις cookies» → Απόρριψη: σβήνουν τα cookies `_ga`.
- [ ] Αίτημα αφαίρεσης για τις παλιές spam σελίδες (καζίνο, forex κ.λπ.), το demo κατάστημα `/shop/` και τις δοκιμαστικές σελίδες.
- [ ] Ενημέρωση του Google Business Profile (ωράριο, site).
- [ ] Κλείσιμο του παλιού WordPress αφού όλα δουλεύουν.
