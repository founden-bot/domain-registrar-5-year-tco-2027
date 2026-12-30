#!/usr/bin/env python3
"""2027 Domain & .ai Renewal-Cost + Live Availability CLI (Findadomain.name)

Zero third-party dependencies. Runs on Python 3.8+.
Usage:
  python3 domain_tco_2027.py --tlds com,ai,dev --years 5
  python3 domain_tco_2027.py --name acme --tlds com,ai,io,dev --years 5 --check-live
  python3 domain_tco_2027.py --tlds com,ai --years 5 --promo --json

Live price comparisons & interactive calculator:
  https://findadomain.name/domain-cost-calculator?utm_source=github&utm_medium=cli&utm_campaign=jan2027_tco
  https://findadomain.name/new-year-domain-deals?utm_source=github&utm_medium=cli&utm_campaign=jan2027_tco
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import urllib.parse
import urllib.request

LIVE_TCO_URL = "https://findadomain.name/data/registrar-tco-2027.json"
LIVE_AVAIL_URL = "https://findadomain.name/api/availability"
UTM = "utm_source=github&utm_medium=cli&utm_campaign=jan2027_tco"

FALLBACK_RECORDS = json.loads("[{\"tld\": \".com\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 9.68, \"promo_year1_usd\": null, \"renewal_usd\": 10.88, \"free_whois_privacy\": true}, {\"tld\": \".com\", \"min_years\": 1, \"registrar\": \"Dynadot\", \"year1_usd\": 11.62, \"promo_year1_usd\": null, \"renewal_usd\": 11.62, \"free_whois_privacy\": true}, {\"tld\": \".com\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 12.28, \"promo_year1_usd\": 6.68, \"renewal_usd\": 20.18, \"free_whois_privacy\": true}, {\"tld\": \".com\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 11.99, \"promo_year1_usd\": null, \"renewal_usd\": 22.19, \"free_whois_privacy\": true}, {\"tld\": \".com\", \"min_years\": 1, \"registrar\": \"IONOS\", \"year1_usd\": 10, \"promo_year1_usd\": 1, \"renewal_usd\": 20, \"free_whois_privacy\": true}, {\"tld\": \".com\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 11.81, \"promo_year1_usd\": null, \"renewal_usd\": 11.81, \"free_whois_privacy\": true}, {\"tld\": \".com\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 13.99, \"promo_year1_usd\": null, \"renewal_usd\": 21.99, \"free_whois_privacy\": false}, {\"tld\": \".ai\", \"min_years\": 2, \"registrar\": \"Spaceship\", \"year1_usd\": 79.98, \"promo_year1_usd\": null, \"renewal_usd\": 79.98, \"free_whois_privacy\": true}, {\"tld\": \".ai\", \"min_years\": 2, \"registrar\": \"Dynadot\", \"year1_usd\": 85.6, \"promo_year1_usd\": null, \"renewal_usd\": 85.6, \"free_whois_privacy\": true}, {\"tld\": \".ai\", \"min_years\": 2, \"registrar\": \"Namecheap\", \"year1_usd\": 89.98, \"promo_year1_usd\": null, \"renewal_usd\": 114.98, \"free_whois_privacy\": true}, {\"tld\": \".ai\", \"min_years\": 2, \"registrar\": \"GoDaddy\", \"year1_usd\": 105.19, \"promo_year1_usd\": null, \"renewal_usd\": 160.19, \"free_whois_privacy\": true}, {\"tld\": \".ai\", \"min_years\": 2, \"registrar\": \"IONOS\", \"year1_usd\": 80, \"promo_year1_usd\": 60, \"renewal_usd\": 120, \"free_whois_privacy\": true}, {\"tld\": \".ai\", \"min_years\": 2, \"registrar\": \"Porkbun\", \"year1_usd\": 82.7, \"promo_year1_usd\": null, \"renewal_usd\": 82.7, \"free_whois_privacy\": true}, {\"tld\": \".io\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 31.98, \"promo_year1_usd\": null, \"renewal_usd\": 51.75, \"free_whois_privacy\": true}, {\"tld\": \".io\", \"min_years\": 1, \"registrar\": \"Dynadot\", \"year1_usd\": 28.89, \"promo_year1_usd\": null, \"renewal_usd\": 53.5, \"free_whois_privacy\": true}, {\"tld\": \".io\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 29.98, \"promo_year1_usd\": null, \"renewal_usd\": 75.98, \"free_whois_privacy\": true}, {\"tld\": \".io\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 60.19, \"promo_year1_usd\": null, \"renewal_usd\": 90.19, \"free_whois_privacy\": true}, {\"tld\": \".io\", \"min_years\": 1, \"registrar\": \"IONOS\", \"year1_usd\": 102, \"promo_year1_usd\": 56, \"renewal_usd\": 102, \"free_whois_privacy\": true}, {\"tld\": \".io\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 28.12, \"promo_year1_usd\": null, \"renewal_usd\": 51.8, \"free_whois_privacy\": true}, {\"tld\": \".io\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 53.99, \"promo_year1_usd\": null, \"renewal_usd\": 79.99, \"free_whois_privacy\": false}, {\"tld\": \".co\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 15.53, \"promo_year1_usd\": null, \"renewal_usd\": 31.05, \"free_whois_privacy\": true}, {\"tld\": \".co\", \"min_years\": 1, \"registrar\": \"Dynadot\", \"year1_usd\": 15.5, \"promo_year1_usd\": null, \"renewal_usd\": 31.2, \"free_whois_privacy\": true}, {\"tld\": \".co\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 19.98, \"promo_year1_usd\": null, \"renewal_usd\": 45.48, \"free_whois_privacy\": true}, {\"tld\": \".co\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 18.19, \"promo_year1_usd\": null, \"renewal_usd\": 60.19, \"free_whois_privacy\": true}, {\"tld\": \".co\", \"min_years\": 1, \"registrar\": \"IONOS\", \"year1_usd\": 36, \"promo_year1_usd\": null, \"renewal_usd\": 48, \"free_whois_privacy\": true}, {\"tld\": \".co\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 15.76, \"promo_year1_usd\": null, \"renewal_usd\": 31.2, \"free_whois_privacy\": true}, {\"tld\": \".co\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 29.99, \"promo_year1_usd\": null, \"renewal_usd\": 44.99, \"free_whois_privacy\": false}, {\"tld\": \".dev\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 8.48, \"promo_year1_usd\": null, \"renewal_usd\": 12.62, \"free_whois_privacy\": true}, {\"tld\": \".dev\", \"min_years\": 1, \"registrar\": \"Dynadot\", \"year1_usd\": 8, \"promo_year1_usd\": null, \"renewal_usd\": 12.5, \"free_whois_privacy\": true}, {\"tld\": \".dev\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 10.98, \"promo_year1_usd\": null, \"renewal_usd\": 21.18, \"free_whois_privacy\": true}, {\"tld\": \".dev\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 16.19, \"promo_year1_usd\": null, \"renewal_usd\": 24.19, \"free_whois_privacy\": true}, {\"tld\": \".dev\", \"min_years\": 1, \"registrar\": \"IONOS\", \"year1_usd\": 12.5, \"promo_year1_usd\": null, \"renewal_usd\": 25, \"free_whois_privacy\": true}, {\"tld\": \".dev\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 8.75, \"promo_year1_usd\": null, \"renewal_usd\": 12.87, \"free_whois_privacy\": true}, {\"tld\": \".dev\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 14.99, \"promo_year1_usd\": null, \"renewal_usd\": 22.99, \"free_whois_privacy\": false}, {\"tld\": \".app\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 8.48, \"promo_year1_usd\": null, \"renewal_usd\": 14.69, \"free_whois_privacy\": true}, {\"tld\": \".app\", \"min_years\": 1, \"registrar\": \"Dynadot\", \"year1_usd\": 8, \"promo_year1_usd\": null, \"renewal_usd\": 14.5, \"free_whois_privacy\": true}, {\"tld\": \".app\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 10.98, \"promo_year1_usd\": null, \"renewal_usd\": 23.18, \"free_whois_privacy\": true}, {\"tld\": \".app\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 19.19, \"promo_year1_usd\": null, \"renewal_usd\": 24.19, \"free_whois_privacy\": true}, {\"tld\": \".app\", \"min_years\": 1, \"registrar\": \"IONOS\", \"year1_usd\": 12, \"promo_year1_usd\": null, \"renewal_usd\": 25, \"free_whois_privacy\": true}, {\"tld\": \".app\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 8.75, \"promo_year1_usd\": null, \"renewal_usd\": 14.93, \"free_whois_privacy\": true}, {\"tld\": \".app\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 14.99, \"promo_year1_usd\": null, \"renewal_usd\": 26.99, \"free_whois_privacy\": false}, {\"tld\": \".net\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 11.4, \"promo_year1_usd\": null, \"renewal_usd\": 11.4, \"free_whois_privacy\": true}, {\"tld\": \".net\", \"min_years\": 1, \"registrar\": \"Dynadot\", \"year1_usd\": 12.52, \"promo_year1_usd\": null, \"renewal_usd\": 12.52, \"free_whois_privacy\": true}, {\"tld\": \".net\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 12.48, \"promo_year1_usd\": null, \"renewal_usd\": 18.78, \"free_whois_privacy\": true}, {\"tld\": \".net\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 15.19, \"promo_year1_usd\": null, \"renewal_usd\": 25.19, \"free_whois_privacy\": true}, {\"tld\": \".net\", \"min_years\": 1, \"registrar\": \"IONOS\", \"year1_usd\": 22, \"promo_year1_usd\": 12, \"renewal_usd\": 22, \"free_whois_privacy\": true}, {\"tld\": \".net\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 12.52, \"promo_year1_usd\": null, \"renewal_usd\": 12.52, \"free_whois_privacy\": true}, {\"tld\": \".net\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 16.49, \"promo_year1_usd\": null, \"renewal_usd\": 23.99, \"free_whois_privacy\": false}, {\"tld\": \".org\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 6.85, \"promo_year1_usd\": null, \"renewal_usd\": 11.59, \"free_whois_privacy\": true}, {\"tld\": \".org\", \"min_years\": 1, \"registrar\": \"Dynadot\", \"year1_usd\": 7.99, \"promo_year1_usd\": null, \"renewal_usd\": 11.64, \"free_whois_privacy\": true}, {\"tld\": \".org\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 8.48, \"promo_year1_usd\": null, \"renewal_usd\": 19.18, \"free_whois_privacy\": true}, {\"tld\": \".org\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 11.99, \"promo_year1_usd\": null, \"renewal_usd\": 24.19, \"free_whois_privacy\": true}, {\"tld\": \".org\", \"min_years\": 1, \"registrar\": \"IONOS\", \"year1_usd\": 7, \"promo_year1_usd\": 1, \"renewal_usd\": 20, \"free_whois_privacy\": true}, {\"tld\": \".org\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 7.98, \"promo_year1_usd\": null, \"renewal_usd\": 11.84, \"free_whois_privacy\": true}, {\"tld\": \".org\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 9.99, \"promo_year1_usd\": null, \"renewal_usd\": 19.99, \"free_whois_privacy\": false}, {\"tld\": \".xyz\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 2.06, \"promo_year1_usd\": null, \"renewal_usd\": 13.97, \"free_whois_privacy\": true}, {\"tld\": \".xyz\", \"min_years\": 1, \"registrar\": \"Dynadot\", \"year1_usd\": 2.04, \"promo_year1_usd\": null, \"renewal_usd\": 14.45, \"free_whois_privacy\": true}, {\"tld\": \".xyz\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 2, \"promo_year1_usd\": null, \"renewal_usd\": 21.68, \"free_whois_privacy\": true}, {\"tld\": \".xyz\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 2.99, \"promo_year1_usd\": null, \"renewal_usd\": 22.99, \"free_whois_privacy\": true}, {\"tld\": \".xyz\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 2.04, \"promo_year1_usd\": null, \"renewal_usd\": 14.21, \"free_whois_privacy\": true}, {\"tld\": \".xyz\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 1.99, \"promo_year1_usd\": null, \"renewal_usd\": 20.99, \"free_whois_privacy\": false}, {\"tld\": \".me\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 8.7, \"promo_year1_usd\": null, \"renewal_usd\": 15.53, \"free_whois_privacy\": true}, {\"tld\": \".me\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 9.98, \"promo_year1_usd\": null, \"renewal_usd\": 23.98, \"free_whois_privacy\": true}, {\"tld\": \".me\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 11.99, \"promo_year1_usd\": null, \"renewal_usd\": 24.99, \"free_whois_privacy\": true}, {\"tld\": \".me\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 8.7, \"promo_year1_usd\": null, \"renewal_usd\": 16.5, \"free_whois_privacy\": true}, {\"tld\": \".me\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 13.99, \"promo_year1_usd\": null, \"renewal_usd\": 27.99, \"free_whois_privacy\": false}, {\"tld\": \".gg\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 51.6, \"promo_year1_usd\": null, \"renewal_usd\": 51.6, \"free_whois_privacy\": true}, {\"tld\": \".gg\", \"min_years\": 1, \"registrar\": \"Dynadot\", \"year1_usd\": 53.5, \"promo_year1_usd\": null, \"renewal_usd\": 53.5, \"free_whois_privacy\": true}, {\"tld\": \".gg\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 68.98, \"promo_year1_usd\": null, \"renewal_usd\": 82.98, \"free_whois_privacy\": true}, {\"tld\": \".gg\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 51.8, \"promo_year1_usd\": null, \"renewal_usd\": 51.8, \"free_whois_privacy\": true}, {\"tld\": \".gg\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 129.99, \"promo_year1_usd\": null, \"renewal_usd\": 129.99, \"free_whois_privacy\": false}, {\"tld\": \".so\", \"min_years\": 1, \"registrar\": \"Dynadot\", \"year1_usd\": 57.5, \"promo_year1_usd\": null, \"renewal_usd\": 57.5, \"free_whois_privacy\": true}, {\"tld\": \".so\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 64.98, \"promo_year1_usd\": null, \"renewal_usd\": 79.98, \"free_whois_privacy\": true}, {\"tld\": \".so\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 85.99, \"promo_year1_usd\": null, \"renewal_usd\": 85.99, \"free_whois_privacy\": false}, {\"tld\": \".tech\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 7.42, \"promo_year1_usd\": null, \"renewal_usd\": 50.92, \"free_whois_privacy\": true}, {\"tld\": \".tech\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 7.68, \"promo_year1_usd\": null, \"renewal_usd\": 79.18, \"free_whois_privacy\": true}, {\"tld\": \".tech\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 11.99, \"promo_year1_usd\": null, \"renewal_usd\": 69.99, \"free_whois_privacy\": true}, {\"tld\": \".tech\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 6.99, \"promo_year1_usd\": null, \"renewal_usd\": 50.98, \"free_whois_privacy\": true}, {\"tld\": \".tech\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 7.99, \"promo_year1_usd\": null, \"renewal_usd\": 89.99, \"free_whois_privacy\": false}, {\"tld\": \".store\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 1.18, \"promo_year1_usd\": null, \"renewal_usd\": 20.68, \"free_whois_privacy\": true}, {\"tld\": \".store\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 2.98, \"promo_year1_usd\": null, \"renewal_usd\": 67.18, \"free_whois_privacy\": true}, {\"tld\": \".store\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 2.99, \"promo_year1_usd\": null, \"renewal_usd\": 69.99, \"free_whois_privacy\": true}, {\"tld\": \".store\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 2.49, \"promo_year1_usd\": null, \"renewal_usd\": 47, \"free_whois_privacy\": true}, {\"tld\": \".store\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 1.49, \"promo_year1_usd\": null, \"renewal_usd\": 75.99, \"free_whois_privacy\": false}, {\"tld\": \".shop\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 0.9, \"promo_year1_usd\": null, \"renewal_usd\": 31.25, \"free_whois_privacy\": true}, {\"tld\": \".shop\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 1.98, \"promo_year1_usd\": null, \"renewal_usd\": 49.18, \"free_whois_privacy\": true}, {\"tld\": \".shop\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 2.99, \"promo_year1_usd\": null, \"renewal_usd\": 54.99, \"free_whois_privacy\": true}, {\"tld\": \".shop\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 2.04, \"promo_year1_usd\": null, \"renewal_usd\": 34.48, \"free_whois_privacy\": true}, {\"tld\": \".shop\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 2.99, \"promo_year1_usd\": null, \"renewal_usd\": 59.99, \"free_whois_privacy\": false}, {\"tld\": \".cloud\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 3.49, \"promo_year1_usd\": null, \"renewal_usd\": 20.9, \"free_whois_privacy\": true}, {\"tld\": \".cloud\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 6.99, \"promo_year1_usd\": null, \"renewal_usd\": 34.99, \"free_whois_privacy\": true}, {\"tld\": \".cloud\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 3.74, \"promo_year1_usd\": null, \"renewal_usd\": 21.84, \"free_whois_privacy\": true}, {\"tld\": \".cloud\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 9.99, \"promo_year1_usd\": null, \"renewal_usd\": 39.99, \"free_whois_privacy\": false}, {\"tld\": \".info\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 3.31, \"promo_year1_usd\": null, \"renewal_usd\": 21.94, \"free_whois_privacy\": true}, {\"tld\": \".info\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 3.98, \"promo_year1_usd\": null, \"renewal_usd\": 36.18, \"free_whois_privacy\": true}, {\"tld\": \".info\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 4.99, \"promo_year1_usd\": null, \"renewal_usd\": 34.99, \"free_whois_privacy\": true}, {\"tld\": \".info\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 3.56, \"promo_year1_usd\": null, \"renewal_usd\": 22.45, \"free_whois_privacy\": true}, {\"tld\": \".info\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 5.99, \"promo_year1_usd\": null, \"renewal_usd\": 39.99, \"free_whois_privacy\": false}, {\"tld\": \".biz\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 6.68, \"promo_year1_usd\": null, \"renewal_usd\": 18.83, \"free_whois_privacy\": true}, {\"tld\": \".biz\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 6.98, \"promo_year1_usd\": null, \"renewal_usd\": 29.18, \"free_whois_privacy\": true}, {\"tld\": \".biz\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 9.99, \"promo_year1_usd\": null, \"renewal_usd\": 29.99, \"free_whois_privacy\": true}, {\"tld\": \".biz\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 6.95, \"promo_year1_usd\": null, \"renewal_usd\": 19.36, \"free_whois_privacy\": true}, {\"tld\": \".biz\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 11.99, \"promo_year1_usd\": null, \"renewal_usd\": 31.99, \"free_whois_privacy\": false}, {\"tld\": \".us\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 4.14, \"promo_year1_usd\": null, \"renewal_usd\": 6.48, \"free_whois_privacy\": true}, {\"tld\": \".us\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 4.98, \"promo_year1_usd\": null, \"renewal_usd\": 10.98, \"free_whois_privacy\": true}, {\"tld\": \".us\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 4.99, \"promo_year1_usd\": null, \"renewal_usd\": 21.99, \"free_whois_privacy\": true}, {\"tld\": \".us\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 4.24, \"promo_year1_usd\": null, \"renewal_usd\": 8.64, \"free_whois_privacy\": true}, {\"tld\": \".us\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 7.99, \"promo_year1_usd\": null, \"renewal_usd\": 18.99, \"free_whois_privacy\": false}, {\"tld\": \".de\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 3.95, \"promo_year1_usd\": null, \"renewal_usd\": 3.95, \"free_whois_privacy\": true}, {\"tld\": \".de\", \"min_years\": 1, \"registrar\": \"Dynadot\", \"year1_usd\": 3.74, \"promo_year1_usd\": null, \"renewal_usd\": 3.74, \"free_whois_privacy\": true}, {\"tld\": \".de\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 7.98, \"promo_year1_usd\": null, \"renewal_usd\": 9.88, \"free_whois_privacy\": true}, {\"tld\": \".de\", \"min_years\": 1, \"registrar\": \"IONOS\", \"year1_usd\": 9, \"promo_year1_usd\": null, \"renewal_usd\": 15, \"free_whois_privacy\": true}, {\"tld\": \".de\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 5.79, \"promo_year1_usd\": null, \"renewal_usd\": 5.79, \"free_whois_privacy\": true}, {\"tld\": \".de\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 19.99, \"promo_year1_usd\": null, \"renewal_usd\": 19.99, \"free_whois_privacy\": false}, {\"tld\": \".es\", \"min_years\": 1, \"registrar\": \"IONOS\", \"year1_usd\": 2, \"promo_year1_usd\": null, \"renewal_usd\": 15, \"free_whois_privacy\": true}, {\"tld\": \".es\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 25.99, \"promo_year1_usd\": null, \"renewal_usd\": 25.99, \"free_whois_privacy\": false}, {\"tld\": \".uk\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 5.42, \"promo_year1_usd\": null, \"renewal_usd\": 5.42, \"free_whois_privacy\": true}, {\"tld\": \".uk\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 6.98, \"promo_year1_usd\": null, \"renewal_usd\": 9.98, \"free_whois_privacy\": true}, {\"tld\": \".uk\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 4.99, \"promo_year1_usd\": null, \"renewal_usd\": 14.99, \"free_whois_privacy\": true}, {\"tld\": \".uk\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 5.91, \"promo_year1_usd\": null, \"renewal_usd\": 5.91, \"free_whois_privacy\": true}, {\"tld\": \".uk\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 9.99, \"promo_year1_usd\": null, \"renewal_usd\": 11.99, \"free_whois_privacy\": false}, {\"tld\": \".ca\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 9.32, \"promo_year1_usd\": null, \"renewal_usd\": 9.32, \"free_whois_privacy\": true}, {\"tld\": \".ca\", \"min_years\": 1, \"registrar\": \"Dynadot\", \"year1_usd\": 9.1, \"promo_year1_usd\": null, \"renewal_usd\": 9.1, \"free_whois_privacy\": true}, {\"tld\": \".ca\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 11.98, \"promo_year1_usd\": null, \"renewal_usd\": 14.98, \"free_whois_privacy\": true}, {\"tld\": \".ca\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 9.99, \"promo_year1_usd\": null, \"renewal_usd\": 19.99, \"free_whois_privacy\": true}, {\"tld\": \".ca\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 10.67, \"promo_year1_usd\": null, \"renewal_usd\": 10.67, \"free_whois_privacy\": true}, {\"tld\": \".ca\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 16.99, \"promo_year1_usd\": null, \"renewal_usd\": 16.99, \"free_whois_privacy\": false}, {\"tld\": \".tv\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 24.98, \"promo_year1_usd\": null, \"renewal_usd\": 24.98, \"free_whois_privacy\": true}, {\"tld\": \".tv\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 29.98, \"promo_year1_usd\": null, \"renewal_usd\": 40.98, \"free_whois_privacy\": true}, {\"tld\": \".tv\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 29.99, \"promo_year1_usd\": null, \"renewal_usd\": 49.99, \"free_whois_privacy\": true}, {\"tld\": \".tv\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 26.86, \"promo_year1_usd\": null, \"renewal_usd\": 26.86, \"free_whois_privacy\": true}, {\"tld\": \".tv\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 41.99, \"promo_year1_usd\": null, \"renewal_usd\": 46.99, \"free_whois_privacy\": false}, {\"tld\": \".cc\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 3.11, \"promo_year1_usd\": null, \"renewal_usd\": 8.26, \"free_whois_privacy\": true}, {\"tld\": \".cc\", \"min_years\": 1, \"registrar\": \"Namecheap\", \"year1_usd\": 4.98, \"promo_year1_usd\": null, \"renewal_usd\": 13.98, \"free_whois_privacy\": true}, {\"tld\": \".cc\", \"min_years\": 1, \"registrar\": \"GoDaddy\", \"year1_usd\": 9.99, \"promo_year1_usd\": null, \"renewal_usd\": 24.99, \"free_whois_privacy\": true}, {\"tld\": \".cc\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 4.24, \"promo_year1_usd\": null, \"renewal_usd\": 8.7, \"free_whois_privacy\": true}, {\"tld\": \".cc\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 35, \"promo_year1_usd\": null, \"renewal_usd\": 35, \"free_whois_privacy\": false}, {\"tld\": \".sh\", \"min_years\": 1, \"registrar\": \"Spaceship\", \"year1_usd\": 31.05, \"promo_year1_usd\": null, \"renewal_usd\": 46.58, \"free_whois_privacy\": true}, {\"tld\": \".sh\", \"min_years\": 1, \"registrar\": \"Porkbun\", \"year1_usd\": 32.1, \"promo_year1_usd\": null, \"renewal_usd\": 47.2, \"free_whois_privacy\": true}, {\"tld\": \".sh\", \"min_years\": 1, \"registrar\": \"Name.com\", \"year1_usd\": 59.99, \"promo_year1_usd\": null, \"renewal_usd\": 99, \"free_whois_privacy\": false}]")


def fetch_json(url: str, timeout: int = 8) -> dict | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "domain-tco-2027-cli/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def load_records(offline: bool = False) -> list[dict]:
    if not offline:
        live = fetch_json(LIVE_TCO_URL)
        if live and isinstance(live.get("records"), list):
            return live["records"]
    return FALLBACK_RECORDS


def compute_cost(rec: dict, years: int, use_promo: bool) -> tuple[int, float, float]:
    min_y = int(rec.get("min_years") or 1)
    billed_years = math.ceil(years / min_y) * min_y
    y1 = float(rec["promo_year1_usd"]) if (use_promo and rec.get("promo_year1_usd")) else float(rec["year1_usd"])
    ren = float(rec["renewal_usd"])
    initial_cost = y1 * min_y
    renewal_years = max(0, billed_years - min_y)
    total = initial_cost + renewal_years * ren
    return billed_years, round(initial_cost, 2), round(total, 2)


def main() -> int:
    p = argparse.ArgumentParser(description="Compare 2027 1-to-10-year domain renewal costs and live availability.")
    p.add_argument("--name", help="Optional brand/project label (e.g. acme) to check live availability.")
    p.add_argument("--tlds", default="com,ai,dev", help="Comma-separated TLDs (default: com,ai,dev).")
    p.add_argument("--years", type=int, default=5, help="Ownership horizon in years (1-10, default: 5).")
    p.add_argument("--promo", action="store_true", help="Include verified Year-1 intro promo rates (1 domain limit).")
    p.add_argument("--check-live", action="store_true", help="Query Findadomain.name live availability API for --name.")
    p.add_argument("--offline", action="store_true", help="Use embedded 2026-12-29 verified snapshot only.")
    p.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output.")
    args = p.parse_args()

    years = max(1, min(10, args.years))
    tlds = [("." + t.strip().lstrip(".").lower()) for t in args.tlds.split(",") if t.strip()]
    records = load_records(offline=args.offline)

    by_tld: dict[str, list[dict]] = {}
    for r in records:
        by_tld.setdefault(r["tld"].lower(), []).append(r)

    report = {"years": years, "promo_applied": args.promo, "tlds": [], "availability": []}

    for tld in tlds:
        rows = by_tld.get(tld, [])
        if not rows:
            continue
        computed = []
        for r in rows:
            billed, init_c, tot = compute_cost(r, years, args.promo)
            computed.append({
                "registrar": r["registrar"],
                "min_years": r["min_years"],
                "billed_years": billed,
                "initial_usd": init_c,
                "renewal_usd": r["renewal_usd"],
                "total_usd": tot,
                "free_whois": r.get("free_whois_privacy", True),
            })
        computed.sort(key=lambda x: x["total_usd"])
        savings = round(computed[-1]["total_usd"] - computed[0]["total_usd"], 2) if len(computed) > 1 else 0.0
        report["tlds"].append({
            "tld": tld,
            "billed_years": computed[0]["billed_years"],
            "cheapest": computed[0]["registrar"],
            "cheapest_total_usd": computed[0]["total_usd"],
            "highest_total_usd": computed[-1]["total_usd"],
            "savings_usd": savings,
            "compare_url": f"https://findadomain.name/extensions/{tld.lstrip('.')}?{UTM}",
            "registrars": computed,
        })

    if args.name and (args.check_live or not args.offline):
        label = "".join(ch for ch in args.name.lower() if ch.isalnum() or ch == "-")
        domains = [f"{label}{t}" for t in tlds]
        qs = urllib.parse.urlencode({"domains": ",".join(domains[:10])})
        avail = fetch_json(f"{LIVE_AVAIL_URL}?{qs}")
        if avail and isinstance(avail.get("results"), list):
            for item in avail["results"]:
                dom = item.get("domain", "")
                report["availability"].append({
                    "domain": dom,
                    "available": bool(item.get("available")),
                    "status": item.get("status"),
                    "prices": item.get("prices", []),
                    "register_url": f"https://findadomain.name/register/{dom}?{UTM}",
                })

    if args.as_json:
        print(json.dumps(report, indent=2))
        return 0

    print(f"\n2027 Domain Renewal-Cost Comparison (Horizon: {years} yr | Promo: {'ON' if args.promo else 'OFF'})")
    print("=" * 84)
    for entry in report["tlds"]:
        note = " [2-yr billing block]" if entry["billed_years"] != years else ""
        print(f"\n{entry['tld']} (Billed: {entry['billed_years']} yrs{note}) | Max savings: ${entry['savings_usd']:.2f}")
        print(f"  {'Registrar':12s} {'Initial':>10s} {'Renewal/yr':>12s} {'Total':>10s} {'WHOIS':>8s}")
        for r in entry["registrars"]:
            whois = "Free" if r["free_whois"] else "Paid"
            print(f"  {r['registrar']:12s} ${r['initial_usd']:9.2f} ${r['renewal_usd']:11.2f} ${r['total_usd']:9.2f} {whois:>8s}")
        print(f"  Compare live & deals: {entry['compare_url']}")

    if report["availability"]:
        print("\nLive Availability Check (Findadomain.name)")
        print("-" * 84)
        for a in report["availability"]:
            badge = "AVAILABLE" if a["available"] else "TAKEN"
            p0 = a["prices"][0] if a["prices"] else None
            p_str = f" | {p0['registrar']} ${p0['first_year_usd']:.2f} yr1 / ${p0['renewal_usd']:.2f} ren" if p0 else ""
            print(f"  [{badge:9s}] {a['domain']:28s}{p_str}")
            if a["available"]:
                print(f"              Register: {a['register_url']}")

    print("\nFull interactive calculator: https://findadomain.name/domain-cost-calculator?" + UTM)
    print("Jan 2027 verified deals:     https://findadomain.name/new-year-domain-deals?" + UTM)
    print("Disclosure: Some of the links on Findadomain.name are from our partners. We might earn a commission if you click one.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
