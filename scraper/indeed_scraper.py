import requests
from bs4 import BeautifulSoup
import pandas as pd
from urllib.parse import urlencode, urljoin

BASE_URL = "https://www.indeed.com"

def scrape_indeed_jobs(position: str, location: str, days: int = 7, max_pages: int = 5):
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120 Safari/537.36"
    }

    results = []
    for page in range(max_pages):
        params = {"q": position, "l": location, "fromage": days, "start": page * 10}
        url = f"{BASE_URL}/jobs?{urlencode(params)}"
        resp = requests.get(url, headers=headers, timeout=15)
        if resp.status_code != 200:
            break

        soup = BeautifulSoup(resp.text, "html.parser")
        cards = soup.find_all("div", class_="job_seen_beacon")
        if not cards:
            break

        for card in cards:
            title_tag = card.find("h2")
            title = title_tag.get_text(strip=True) if title_tag else None

            company = (card.find("span", class_="companyName") or 
                       card.find("span", class_="company"))
            company_name = company.get_text(strip=True) if company else ""

            location_tag = card.find("div", class_="companyLocation")
            location_name = location_tag.get_text(strip=True) if location_tag else ""

            summary_tag = card.find("div", class_="job-snippet")
            summary = " ".join(summary_tag.stripped_strings) if summary_tag else ""

            date_tag = card.find("span", class_="date")
            date_posted = date_tag.get_text(strip=True) if date_tag else ""

            a = card.find("a", href=True)
            job_url = urljoin(BASE_URL, a["href"]) if a else ""

            if title and job_url:
                results.append({
                    "title": title,
                    "company": company_name,
                    "location": location_name,
                    "date_posted": date_posted,
                    "summary": summary,
                    "job_url": job_url,
                })

    if results:
        pd.DataFrame(results).drop_duplicates(subset=["job_url"]).to_csv("indeed_jobs.csv", index=False)
    return results
