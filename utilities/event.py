from bs4 import BeautifulSoup
import csv
import requests
import traceback
from utilities.data import create_match_data
from utilities.match import get_map_score, update_match_results

def create_matches_file(event):
  print('---Creating matches file for ' + event + '---')
  requesturl = "https://www.vlr.gg/event/matches/"+event+"/?series_id=all"
  request = requests.get(requesturl)
  data = request.text
  soup = BeautifulSoup(data, 'lxml')

  matchfile = 'data/matches-'+event.replace('/', '-')+'.csv'
  with open(matchfile, 'w', encoding='utf-8', newline='') as csvfile:
    fieldnames = ['loser', 'winner', 'total rounds', 'loser rounds', 'winner rounds',
                  'loser kills', 'loser deaths', 'loser pistols', 'loser conversions', 'loser bonuses',
                  'winner kills', 'winner deaths', 'winner pistols', 'winner conversions', 'winner bonuses']
    matchwriter = csv.DictWriter(csvfile, fieldnames=fieldnames)
    matchwriter.writeheader()

  matches = soup.find_all('a', class_='match-item')
  for match in matches:
    try:
      get_map_score(match.get('href'), 'data/matches-'+event.replace('/', '-')+'.csv')
    except:
      print("Failed to get map score for " + match.get('href'))
      print(traceback.format_exc())

  update_match_results(event)
  create_match_data(matchfile)