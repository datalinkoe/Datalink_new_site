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

- [ ] Στο `tools/build.py`: `PREVIEW = False`.
- [ ] `python3 tools/build.py`. Με `PREVIEW = False` αυτόματα:
  - φεύγει το `noindex` από όλες τις σελίδες,
  - τα canonical URLs, το Open Graph και το JSON-LD δείχνουν στο `https://datalink.com.gr/...`,
  - το `sitemap.xml` γράφεται με URLs του datalink.com.gr,
  - το `robots.txt` δείχνει στο `https://datalink.com.gr/sitemap.xml`,
  - δημιουργείται το αρχείο `CNAME` με `datalink.com.gr`.
- [ ] Commit και push στο `main`.

## 3. Domain και DNS

- [ ] GitHub → Settings → Pages → Custom domain: `datalink.com.gr`.
- [ ] Στον πάροχο DNS: εγγραφές A για το `datalink.com.gr` προς τις IP του GitHub Pages (185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153) και CNAME για το `www` προς `datalinkoe.github.io`. Επιβεβαιώστε τις IP στις [οδηγίες του GitHub](https://docs.github.com/pages/configuring-a-custom-domain-for-your-github-pages-site).
- [ ] Μην αλλάξετε τις εγγραφές MX: το email πρέπει να συνεχίσει να δουλεύει.
- [ ] Μόλις βγει το πιστοποιητικό: «Enforce HTTPS».
- [ ] Το subdomain `mars-wiki.datalink.com.gr` πρέπει να μείνει όπως είναι.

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
