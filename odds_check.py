import requests
import json
import os
from dotenv import load_dotenv

user_input = input("do you want to read the data from the API or text file? Enter 1 for API and 2 for text file: \n")
count=0

if user_input == "1":

    # params to request data from API
    load_dotenv()
    API_KEY = os.getenv("ODDS_API_KEY")
    SPORT_LEAGUE = input("Enter the number of the league  you want: \n 1) Premier league \n 2) La Liga \n 3) Bundesliga \n 4) Serie A \n 5) Ligue 1 \n")
    REGION = "uk"       
    MARKETS = "h2h" 

    # Create map and get league
    int_to_league = {"1": "soccer_epl", "2": "soccer_spain_la_liga", "3": "soccer_germany_bundesliga", "4": "soccer_italy_serie_a", "5": "soccer_france_ligue1"}
    SPORT = int_to_league[SPORT_LEAGUE]

    # fetch dada from API
    url = f'https://api.the-odds-api.com/v4/sports/{SPORT}/odds/?apiKey={API_KEY}&regions={REGION}&markets={MARKETS}'

    response = requests.get(url)

    #print(response)

    if response.status_code != 200:
        print(f'Error: {response.status_code}')
    else:
        odds_data = response.json()
    
    # write data into a Json file to minimize API calls
    with open('Odds.json', 'w') as f:
        json.dump(odds_data, f, indent=4)
    
    print("Data has been saved to Odds.json you can now select option 2.")

else: 
    
    with open('Odds.json', 'r') as f:
        odds_data = json.load(f)
    

for game in odds_data:
    home_team = game['home_team']
    away_team = game['away_team']

        #print(home_team)
    best_odds = {
    "h": {"price": 0, "bookie": '', "home": ""},
    "d": {"price": 0, "bookie": ''},
    "a": {"price": 0, "bookie": '', "away": ""}
    }

    # find highest odds for each outcome of each game
    for bookmaker in game['bookmakers']:
        market = bookmaker['markets'][0] 
        for outcome in market['outcomes']:
            name = outcome['name']
            price = outcome['price']
        
            if name == game['home_team'] and price > best_odds['h']['price']:
                best_odds['h'] = {'price': price, 'bookie': bookmaker['title'], "home": game["home_team"] }
            elif name == game['away_team'] and price > best_odds['a']['price']:
                best_odds['a'] = {'price': price, 'bookie': bookmaker['title'], "away": game["away_team"]}
            elif name == 'Draw' and price > best_odds['d']['price']:
                best_odds['d'] = {'price': price, 'bookie': bookmaker['title']}
        
    #print(best_odds['h'])

    # check if theres an inefficiency
    ineffiency_percent = (1/best_odds['h']['price']) + (1/best_odds['d']['price']) + (1/best_odds['a']['price'])

    if ineffiency_percent < 1.0:
        count=1
        ineffiency = round((1 - ineffiency_percent) * 100, 2)
        print(f"PRICE DIVERGENCE DETECTED! Market ineffiency: {ineffiency}%")
        print(f"----{best_odds['h']['home']} vs {best_odds['a']['away']}----")
        print(f"Bet on {best_odds['h']['home']} at {best_odds['h']['price']} on {best_odds['h']['bookie']}")
        print(f"Bet Draw at {best_odds['d']['price']} on {best_odds['d']['bookie']}")
        print(f"Bet on {best_odds['a']['away']} at {best_odds['a']['price']} on {best_odds['a']['bookie']}")
        print("")
    
if count != 1:
    print("No Inefficiencies Found for upcoming fixtures, Try a different league!")   
        

