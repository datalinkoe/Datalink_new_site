# Λίστα για το launch στο datalink.com.gr

Μέχρι το launch το site είναι προεπισκόπηση: `noindex` σε όλες τις σελίδες και κίτρινη μπάρα. Και τα δύο ελέγχονται από **μία** ρύθμιση.

## 1. Πριν αλλάξει οτιδήποτε

- [ ] Τελικός έλεγχος κειμένων, ωραρίου (`HOURS` στο `tools/build.py`) και στοιχείων επικοινωνίας.
- [ ] Δοκιμή της φόρμας: ανοίγει το email του επισκέπτη με το μήνυμα έτοιμο προς info@datalink.com.gr.
- [ ] Πλήρες backup του παλιού WordPress (αρχεία και βάση).
- [ ] Λίστα όλων των URL του παλιού site από το sitemap του (για τον έλεγχο των redirects).

## 2. Ενεργοποίηση

- [ ] Στο `tools/build.py`: `PREVIEW = False`.
- [ ] `python3 tools/build.py`. Με `PREVIEW = False` αυτόματα:
  - φεύγουν το `noindex` και η κίτρινη μπάρα από όλες τις σελίδες,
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

- [ ] Google Search Console: επιβεβαίωση του domain και υποβολή του νέου `sitemap.xml`.
- [ ] Αίτημα αφαίρεσης για τις παλιές spam σελίδες (καζίνο, forex κ.λπ.), το demo κατάστημα `/shop/` και τις δοκιμαστικές σελίδες.
- [ ] Ενημέρωση του Google Business Profile (ωράριο, site).
- [ ] Κλείσιμο του παλιού WordPress αφού όλα δουλεύουν.
