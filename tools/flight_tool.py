import os
import re
import certifi
import airportsdata
import pycountry
import requests
from dotenv import load_dotenv

load_dotenv()

os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

AVIATIONSTACK_API_KEY = os.getenv("AVIATIONSTACK_API_KEY")

DEFAULT_ORIGIN_IATA = os.getenv("DEFAULT_ORIGIN_IATA", "JFK")
BASE_URL = "https://api.aviationstack.com/v1/flights"
AIRPORTS = airportsdata.load("IATA")

COUNTRY_ALIASES = {
    "usa": "US",
    "u.s.a": "US",
    "u.s.": "US",
    "america": "US",
    "united states": "US",
    "uk": "GB",
    "u.k.": "GB",
    "britain": "GB",
    "england": "GB",
    "uae": "AE",
    "dubai": "AE",
    "south korea": "KR",
    "korea": "KR",
    "russia": "RU",
    "vietnam": "VN",
    "bangladesh": "BD",
    "india": "IN",
    "japan": "JP",
    "china": "CN",
    "singapore": "SG",
    "malaysia": "MY",
    "thailand": "TH",
    "indonesia": "ID",
    "nepal": "NP",
    "qatar": "QA",
    "saudi arabia": "SA",
    "turkey": "TR",
    "canada": "CA",
    "australia": "AU",
    "germany": "DE",
    "france": "FR",
    "italy": "IT",
    "spain": "ES",
}
COUNTRY_MAIN_AIRPORT = {
    "BD": "DAC",
    "IN": "DEL",
    "JP": "NRT",
    "US": "JFK",
    "GB": "LHR",
    "AE": "DXB",
    "SG": "SIN",
    "MY": "KUL",
    "TH": "BKK",
    "ID": "CGK",
    "CN": "PEK",
    "KR": "ICN",
    "NP": "KTM",
    "QA": "DOH",
    "SA": "JED",
    "TR": "IST",
    "CA": "YYZ",
    "AU": "SYD",
    "DE": "FRA",
    "FR": "CDG",
    "IT": "FCO",
    "ES": "MAD",
}
CITY_MAIN_AIRPORT = {
    "dhaka": "DAC",
    "delhi": "DEL",
    "new delhi": "DEL",
    "mumbai": "BOM",
    "kolkata": "CCU",
    "chennai": "MAA",
    "bangalore": "BLR",
    "bengaluru": "BLR",
    "tokyo": "NRT",
    "osaka": "KIX",
    "kyoto": "KIX",
    "new york": "JFK",
    "london": "LHR",
    "dubai": "DXB",
    "singapore": "SIN",
    "kuala lumpur": "KUL",
    "bangkok": "BKK",
    "doha": "DOH",
    "istanbul": "IST",
    "toronto": "YYZ",
    "sydney": "SYD",
    "paris": "CDG",
    "rome": "FCO",
    "madrid": "MAD",
    "frankfurt": "FRA",
}


def clean_text(text: str) -> str:
    
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    stop_words = [
        "flight", "flights", "ticket", "tickets", "trip", "travel",
        "plan", "complete", "days", "day", "including", "hotel",
        "hotels", "sightseeing", "under", "budget", "info", "information"
    ]
    words = [word for word in text.split() if word not in stop_words]
    return " ".join(words).strip()


def country_name_to_code(text):
    
    text = clean_text(text)
    
    if text in COUNTRY_ALIASES:
        return COUNTRY_ALIASES["text"]
    
    
    try:
        country = pycountry.countries.lookup(text)
        return country.alpha_2
    except LookupError:
        pass
    
    
    for country in pycountry.countries:
        country_name = country.name.lower()
        if country_name in text:
            return country.alpha_2
        
    for alias, code in COUNTRY_ALIASES.items():
        if alias in text:
            return code
    
    return None


def airport_country_matches(airport: dict, country_code: str) -> bool:
    
    airport_country = str(airport.get("country", "")).upper().strip()
    
    if airport_country == country_code:
        return True
    
    try:
        country = pycountry.countries.get(alpha_2=country_code)
        if country and airport_country.lower() == country.name.lower():
            return True
    except Exception:
        pass
    
    return False


def get_best_airport_for_country(country_code: str):
    
    preferred = COUNTRY_MAIN_AIRPORT.get(country_code)
    
    if preferred and preferred in AIRPORTS:
        return preferred
    
    candidates = []
    for iata, airport in AIRPORTS.items():
        if not iata:
            continue
        if airport_country_matches(airport=airport, country_code=country_code):
            name = str(airport.get("name", "")).lower()
            city = str(airport.get("city", "")).lower()
            score = 0
            
            if "international" in name:
                score += 50
            if "intl" in name:
                score += 40
            if "capital" in name:
                score += 20
            if city:
                score += 5
            
            candidates.append((score, iata))
                
    if not candidates:
        return None
    candidates.sort(reverse=True)
    return candidates[0][1]


def convert_location_to_iata(location: str):
    
    if not location:
        return None
    
    raw_location = location.strip()
    
    if re.fullmatch(r"[A-Za-z]{3}", raw_location):
        code = raw_location.upper()
        if code in AIRPORTS:
            return code
        
    clean_location = clean_text(raw_location)
    if not clean_location:
        return None
    
    if clean_location in CITY_MAIN_AIRPORT:
        return CITY_MAIN_AIRPORT[clean_location]
    
    country_code = country_name_to_code(clean_location)
    if country_code:
        airport = get_best_airport_for_country(country_code=country_code)
        if airport:
            return airport
        
        
    city_matches = []
    for iata, airport in AIRPORTS.items():
        city = str(airport.get("city", "")).lower().strip()
        name = str(airport.get("name", "")).lower().strip()
        score = 0
        
        if city == clean_location:
            score += 100
        elif clean_location in city:
            score += 70
        if clean_location in name:
            score += 50
        if "international" in name:
            score += 10
        if score > 0:
            city_matches.append((score, iata))
        
    if city_matches:
        city_matches.sort(reverse=True)
        return city_matches[0][1]

    return None


def find_location_in_query(query: str):
    
    query  = query.lower()
    mentions = []
    
    for alias in COUNTRY_ALIASES:
        if re.search(rf"\b{re.escape(alias)}\b", query):
            mentions.append(alias)
    
    for country in pycountry.countries:
        country_name = country.name.lower()
        if re.search(rf"\b{re.escape(country_name)}\b", query):
            mentions.append(country_name)
            
    for city in CITY_MAIN_AIRPORT:
            if re.search(rf"\b{re.escape(city)}\b", query):
                mentions.append(city)    
                
    deduplicated_mentions = []
    for item in mentions:
        if item not in deduplicated_mentions:
            deduplicated_mentions.append(item)
            
    return deduplicated_mentions


def route(query: str):
    
    strip_query = query.strip()
    lower_query = strip_query.lower()
    
    global_keywords = [
        "all country",
        "all countries",
        "global flight",
        "global flights",
        "all flight",
        "all flights",
        "worldwide flight",
        "worldwide flights",
    ]
    
    if any(keyword in lower_query for keyword in global_keywords):
        return None, None
    
    codes = re.findall(r"\b[A-Z]{3}\b", strip_query)
    if len(codes) >= 2:
        departure = codes[0].upper()
        arrival = codes[1].upper()
        return departure, arrival
    
    # from X to Y
    match = re.search(
        r"\bfrom\s+(.+?)\s+\bto\s+(.+?)(?:\s+(?:on|for|under|including|with|in|at)\b|[.!?]|$)",
        lower_query,
    )
    if match:
        origin_text = match.group(1)
        destination_text = match.group(2)

        departure_iata = convert_location_to_iata(origin_text)
        arrival_iata = convert_location_to_iata(destination_text)

        return departure_iata, arrival_iata
    
    # to Y from x
    match = re.search(
        r"\bto\s+(.+?)\s+\bfrom\s+(.+?)(?:\s+(?:on|for|under|including|with|in|at)\b|[.!?]|$)",
        lower_query,
    )
    if match:
            origin_text = match.group(1)
            destination_text = match.group(2)

            departure_iata = convert_location_to_iata(origin_text)
            arrival_iata = convert_location_to_iata(destination_text)

            return departure_iata, arrival_iata
        
        
    # flights from X
    match = re.search(
        r"\bfrom\s+(.+?)(?:[.!?]|$)", lower_query,
    )
    if match:
            origin_text = match.group(1)

            departure_iata = convert_location_to_iata(origin_text)
            
            return departure_iata, None
        
    
    # flights to Y
    match = re.search(
        r"\bto\s+(.+?)(?:[.!?]|$)", lower_query,
    )
    if match:
            destination_text = match.group(2)

            arrival_iata = convert_location_to_iata(destination_text)

            return None, arrival_iata
    
    
    # country/city mentions in query
    mentions = find_location_in_query(strip_query)
    if len(mentions) == 1:
        arrival_iata = convert_location_to_iata(mentions[0])
        return DEFAULT_ORIGIN_IATA, arrival_iata
    if len(mentions) >= 2:
        departure_iata = convert_location_to_iata(mentions[0])
        arrival_iata = convert_location_to_iata(mentions[1])
        return departure_iata, arrival_iata
    
    return None, None


def construct_flight_data(flight: dict):
    
    airline = flight.get("airline", {}).get("name") or "Unknown Airline"
    flight_number = flight.get("flight", {}).get("iata") or "Unknown Flight Number"
    status = flight.get("flight", {}).get("status") or "Unknown"
    departure = flight.get("departure", {}) or {}   
    departure_airport = departure.get("airport") or "Unknown Departure Airport"
    departure_iata = departure.get("iata") or "Unknown"
    departure_terminal = departure.get("terminal") or "N/A"
    departure_gate = departure.get("gate") or "N/A"
    departure_scheduled = departure.get("scheduled") or "Unknown"
    departure_delay = departure.get("delay")
    departure_delay_text = f"{departure_delay} minutes" if departure_delay is not None else "N/A"
    arrival = flight.get("arrival", {}) or {}
    arrival_airport = arrival.get("airport") or "Unknown Departure Airport"
    arrival_iata = arrival.get("iata") or "Unknown"
    arrival_terminal = arrival.get("terminal") or "N/A"
    arrival_gate = arrival.get("gate") or "N/A"
    arrival_scheduled = arrival.get("scheduled") or "Unknown"
    arrival_delay = arrival.get("delay")
    arrival_delay_text = f"{arrival_delay} minutes" if arrival_delay is not None else "N/A"
    
    return f"""
Airline: {airline}
Flight: {flight_number}
Status: {status}

Departure:
- Airport: {departure_airport}
- IATA: {departure_iata}
- Terminal: {departure_terminal}
- Gate: {departure_gate}
- Scheduled: {departure_scheduled}
- Delay: {departure_delay_text}

Arrival:
- Airport: {arrival_airport}
- IATA: {arrival_iata}
- Terminal: {arrival_terminal}
- Gate: {arrival_gate}
- Scheduled: {arrival_scheduled}
- Delay: {arrival_delay_text}
""".strip()
    
        
def search_flights(query: str, limit: int = 5):
        
    if not AVIATIONSTACK_API_KEY:
        return (f"Please set AVIATIONSTACK_API_KEY in .env file.")
    
    departure_iata, arrival_iata = route(query=query)
    parameters = {
        "access_key": AVIATIONSTACK_API_KEY,
        "limit": min(limit, 50)
    }
    if departure_iata:
        parameters["dep_iata"] = departure_iata
    if arrival_iata:
        parameters["arr_iata"] = arrival_iata
        
    try:
        response = requests.get(BASE_URL, params=parameters, timeout=60)
        data = response.json()
    except requests.exceptions.RequestException as e:
        return f"Flight API request failed: {e}"
    except ValueError as e:
        return f"Flight API returned invalid JSON: {e}"
    
    if "error" in data:
        error = data["error"]
        return (f"""Flight API error:\n
                Error code: {error.get('code', 'Unknown')}\n
                Error message: {error.get('message', 'Unknown Error')}""")
        
    flight_data = data.get('data', [])
    if not flight_data:
        route_text = ""
        if departure_iata and arrival_iata:
            route_text = f" for route {departure_iata} to {arrival_iata}"
        elif departure_iata:
            route_text = f" from {departure_iata}"
        elif arrival_iata:
            route_text = f" to {arrival_iata}"
        
        return (f"No live flight data found{route_text}.\n\n")

    route_info = "Global live flights"
    if departure_iata and arrival_iata:
        route_info = f"Live flights from {departure_iata} to {arrival_iata}"
    elif departure_iata:
        route_info = f"Live flights from {departure_iata}"
    elif arrival_iata:
        route_info = f"Live flights to {arrival_iata}"
    
    constructed_flights = [construct_flight_data(flight) for flight in flight_data[:limit]]
    return (f"No live flight data found{route_text}.\n\n")


if __name__ == "__main__":
    
    flights = search_flights(query="Plan a 7 days Japan trip from us")
    print(flights)

    