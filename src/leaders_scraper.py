import requests
from bs4 import BeautifulSoup
import json

class WikipediaScraper:
    def __init__(self):
        self.base_url = "https://country-leaders.onrender.com/cookie"
        self.country_endpoint = "/countries"
        self.leaders_endpoint = "/leaders"
        self.cookies_endpoint = "/cookie"

        #storage for leaders data
        self.leaders_data = {}

        #Initialize session and cookie
        self.session = requests.Session()
        self.cookie = self.refresh_cookie()

    def refresh_cookie(self):
        """Get a new cookie if expired"""
        url = f"{self.base_url}{self.cookies_endpoint}"
        print(f"[INFO] Refreshing cookie from: {url}")
        response = self.session.get(self.cookies_endpoint)
        response.raise_for_status()
        return response.cookies

    def get_countries(self):
        """Return a list of countries supported by the API"""
        response = self.session.get(f"{self.base_url}{self.country_endpoint}", cookies=self.cookie)
        response.raise_for_status()
        return response.json()

    def get_leaders(self, country):
        """Populate the leaders_data dict with leaders for a given country"""
        response = self.session.get(
            f"{self.base_url}{self.leaders_endpoint}",
            params={"country": country},
            cookies=self.cookie
        )

        # Refresh cookie if expired
        if response.status_code == 403:
            self.cookie = self.refresh_cookie()
            response = self.session.get(
                f"{self.base_url}{self.leaders_endpoint}",
                params={"country": country},
                cookies=self.cookie
            )

        leaders = response.json()
        for leader in leaders:
            full_name = f"{leader['first_name']} {leader['last_name']}"
            print(f"Fetching paragraph for {full_name}...")
            paragraph = self.get_first_paragraph(leader["wiki_url"])
            leader["first_paragraph"] = paragraph

        self.leaders_data[country] = leaders

    def get_first_paragraph(self, wikipedia_url):
        """Return the first paragraph from a Wikipedia page"""
        response = self.session.get(wikipedia_url)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        paragraphs = soup.find_all("p")

        first_paragraph = None
        name = wikipedia_url.split("/")[-1].replace("_", " ")
        for p in paragraphs:
            text = p.text.strip()
            if name.split(" ")[0] in text:
                first_paragraph = text
                break
        return first_paragraph

    def to_json_file(self, filepath="leaders.json"):
        """Save the leaders_data dictionary into a JSON file"""
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.leaders_data, f, ensure_ascii=False, indent=4)
        print(f"{filepath} saved successfully!")