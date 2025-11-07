# main.py
from leaders_scraper import WikipediaScraper  # import your class

def main():
    # Create an instance of your scraper
    scraper = WikipediaScraper()

    # Step 1: get the list of countries
    countries = scraper.get_countries()

    # Step 2: loop through countries and get their leaders
    for country in countries:
        scraper.get_leaders(country)

    # Step 3: save everything to JSON
    scraper.to_json_file("leaders.json")

    print("All leaders data saved successfully!")


# Run the program when you call: python3 main.py
if __name__ == "__main__":
    main()
