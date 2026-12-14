from bs4 import BeautifulSoup
import csv
import json
import requests

def get_map_score(match, file):
  requesturl = "https://www.vlr.gg"+match
  print('---Getting map scores for ' + requesturl + '---')
  request = requests.get(requesturl)
  data = request.text
  soup = BeautifulSoup(data, 'lxml')

  teams = soup.find_all('div', class_='team-name')
  team1 = teams[0].text.strip()
  team2 = teams[1].text.strip()

  team1_scores = []
  team1_kills = []
  team1_deaths = []
  team1_pistols = []
  team1_conversions = []
  team1_bonuses = []
  team2_scores = []
  team2_kills = []
  team2_deaths = []
  team2_pistols = []
  team2_conversions = []
  team2_bonuses = []

  scores = soup.find_all('div', class_='score')
  attacks = soup.find_all(lambda tag: tag.name == 'span' and tag.get('class') == ['mod-t'])
  defenses = soup.find_all(lambda tag: tag.name == 'span' and tag.get('class') == ['mod-ct'])

  maps = soup.find_all('div', class_='vm-stats-game')
  maps.pop(1)
  if len(maps) > 1:
    for map in maps:

      team1kills = 0
      team1pistols = 0
      team1conversions = 0
      team1bonuses = 0
      team2kills = 0
      team2pistols = 0
      team2conversions = 0
      team2bonuses = 0

      kills = map.find_all('span', class_='ovw-kda-stat', attrs={'data-col': 'kills'})
      rounds = map.find_all('div', class_='vlr-rounds-row-col', attrs={'title': True})
      rounds.pop(12)
      half = eval(rounds[11].get('title'))
      secondpistol = eval(rounds[12].get('title'))
      secondconversion = eval(rounds[13].get('title')) if len(rounds) > 13 else secondpistol
      secondbonus = eval(rounds[14].get('title')) if len(rounds) > 14 else secondpistol
      if map.find('div', class_='vlr-rounds-row-col', attrs={'title': '1-0'}):
        team1pistols += 1
        if map.find('div', class_='vlr-rounds-row-col', attrs={'title': '2-0'}):
          team1conversions += 1
        if map.find('div', class_='vlr-rounds-row-col', attrs={'title': '3-0'}):
          team1bonuses += 1
      else:
        team2pistols += 1
        if map.find('div', class_='vlr-rounds-row-col', attrs={'title': '0-2'}):
          team2conversions += 1
        if map.find('div', class_='vlr-rounds-row-col', attrs={'title': '0-3'}):
          team2bonuses += 1
      if half > secondpistol:
        team2pistols += 1
        
        if secondpistol > secondconversion:
          team2conversions += 1
          if secondconversion > secondbonus:
            team2bonuses += 1
      else:
        team1pistols += 1
        if secondpistol < secondconversion:
          team1conversions += 1
          if secondconversion < secondbonus:
            team1bonuses += 1

      index = 0
      for kill in kills:
        if index == 0 or index == 6:
          index+=1
          continue
        if index < 6:
          team1kills += int(kill.find('span', class_='mod-both').string)
        else:
          team2kills += int(kill.find('span', class_='mod-both').string)
        index+=1
      team1deaths = team2kills
      team2deaths = team1kills

      team1_kills.append(team1kills)
      team1_deaths.append(team1deaths)
      team1_pistols.append(team1pistols)
      team1_conversions.append(team1conversions)
      team1_bonuses.append(team1bonuses)
      team2_kills.append(team2kills)
      team2_deaths.append(team2deaths)
      team2_pistols.append(team2pistols)
      team2_conversions.append(team2conversions)
      team2_bonuses.append(team2bonuses)

    index = 0
    for score in scores:
      if index%2==0:
        team1_scores.append(score)
      else:
        team2_scores.append(score)
      index+=1

    with open(file, 'a', encoding='utf-8', newline='') as csvfile:
      fieldnames = ['loser', 'winner', 'total rounds', 'loser rounds', 'winner rounds',
                    'loser kills', 'loser deaths', 'loser pistols', 'loser conversions', 'loser bonuses',
                    'winner kills', 'winner deaths', 'winner pistols', 'winner conversions', 'winner bonuses']
      matchwriter = csv.DictWriter(csvfile, fieldnames=fieldnames)

      for t1rounds, t2rounds, t1kills, t2kills, t1deaths, t2deaths, t1pistols, t2pistols, t1conversions, t2conversions, t1bonuses, t2bonuses in zip(
        team1_scores, team2_scores, team1_kills, team2_kills, team1_deaths, team2_deaths, team1_pistols, team2_pistols, team1_conversions, team2_conversions, team1_bonuses, team2_bonuses):
        if int(t1rounds.string) > int(t2rounds.string):
          matchwriter.writerow({'loser': team2, 'winner': team1, 'total rounds': int(t1rounds.string) + int(t2rounds.string), 'loser rounds': int(t2rounds.string), 'winner rounds': int(t1rounds.string),
                                'loser kills': t2kills, 'loser deaths': t2deaths, 'loser pistols': t2pistols, 'loser conversions': t2conversions, 'loser bonuses': t2bonuses,
                                'winner kills': t1kills, 'winner deaths': t1deaths, 'winner pistols': t1pistols, 'winner conversions': t1conversions, 'winner bonuses': t1bonuses})
        else:
          matchwriter.writerow({'loser': team1, 'winner': team2, 'total rounds': int(t1rounds.string) + int(t2rounds.string), 'loser rounds': int(t1rounds.string), 'winner rounds': int(t2rounds.string),
                                'loser kills': t1kills, 'loser deaths': t1deaths, 'loser pistols': t1pistols, 'loser conversions': t1conversions, 'loser bonuses': t1bonuses,
                                'winner kills': t2kills, 'winner deaths': t2deaths, 'winner pistols': t2pistols, 'winner conversions': t2conversions, 'winner bonuses': t2bonuses})
                  

  else:
    print('---Skipping Show Match---')

def update_match_results(event):
  print('---Updating results from ' + event + '---')

  with open('data/teams.json', encoding='utf-8') as encoded_teams:
    teams = json.load(encoded_teams)

  filename = 'data/matches-' + event.replace('/', '-') + '.csv'
  with open(filename, encoding='utf-8', newline='') as csvfile:
    matchreader = csv.DictReader(csvfile)
    for row in matchreader:
      winner = row['winner']
      loser = row['loser']
      totalrounds = row['total rounds']
      loserrounds = row['loser rounds']
      winnerrounds = row['winner rounds']
      # print('---' + winner + ' (' + winnerrounds + ') vs ' + loser + ' (' + loserrounds + ')---')
      loserkills = row['loser kills']
      loserdeaths = row['loser deaths']
      loserpistols = row['loser pistols']
      loserconversions = row['loser conversions']
      loserbonuses = row['loser bonuses']
      winnerkills = row['winner kills']
      winnerdeaths = row['winner deaths']
      winnerpistols = row['winner pistols']
      winnerconversions = row['winner conversions']
      winnerbonuses = row['winner bonuses']

      if winner not in teams:
        team = {
          "bonuses": 0,
          "conversions": 0,
          "deaths": 0,
          "kills": 0,
          "league": "Unspecified",
          "losses": 0,
          "maps": 0,
          "opponents": [],
          "pistols": 0,
          "rounds won": 0,
          "strength of schedule": 0,
          "total rounds": 0,
          "wins": 0
        }
        teams[winner] = team
        if any(q in event for q in ['korea', 'japan', 'sea', 'asia-pacific', 'east-asia', 'pacific', 'indonesia', 'thailand', 'malaysia', 'singapore', 'philippines', 'hong-kong', 'vietnam']):
          teams[winner]['league'] = 'Pacific'
        elif any(q in event for q in ['turkey', 'europe', 'emea', 'cis']):
          teams[winner]['league'] = 'EMEA'
        elif any(q in event for q in ['north-america', 'latam', 'brazil', 'latin-america', 'americas']):
          teams[winner]['league'] = 'Americas'
        elif any(q in event for q in ['china']):
          teams[winner]['league'] = 'China'

      if loser not in teams:
        team = {
          "bonuses": 0,
          "conversions": 0,
          "deaths": 0,
          "kills": 0,
          "league": "Unspecified",
          "losses": 0,
          "maps": 0,
          "opponents": [],
          "pistols": 0,
          "rounds won": 0,
          "strength of schedule": 0,
          "total rounds": 0,
          "wins": 0
        }
        teams[loser] = team
        if any(q in event for q in ['korea', 'japan', 'sea', 'asia-pacific', 'east-asia', 'pacific', 'indonesia', 'thailand', 'malaysia', 'singapore', 'philippines', 'hong-kong', 'vietnam']):
          teams[loser]['league'] = 'Pacific'
        elif any(q in event for q in ['turkey', 'europe', 'emea', 'cis']):
          teams[loser]['league'] = 'EMEA'
        elif any(q in event for q in ['north-america', 'latam', 'brazil', 'latin-america', 'americas']):
          teams[loser]['league'] = 'Americas'
        elif any(q in event for q in ['china']):
          teams[loser]['league'] = 'China'

      teams[winner]['wins'] += 1
      teams[loser]['losses'] += 1
      teams[winner]['maps'] += 1
      teams[loser]['maps'] += 1
      teams[winner]['kills'] += int(winnerkills)
      teams[winner]['deaths'] += int(winnerdeaths)
      teams[loser]['kills'] += int(loserkills)
      teams[loser]['deaths'] += int(loserdeaths)
      teams[winner]['rounds won'] += int(winnerrounds)
      teams[loser]['rounds won'] += int(loserrounds)
      teams[winner]['total rounds'] += int(totalrounds)
      teams[loser]['total rounds'] += int(totalrounds)
      teams[winner]['opponents'].append(loser)
      teams[loser]['opponents'].append(winner)
      teams[winner]['pistols'] += int(winnerpistols)
      teams[loser]['pistols'] += int(loserpistols)
      teams[winner]['conversions'] += int(winnerconversions)
      teams[loser]['conversions'] += int(loserconversions)
      teams[winner]['bonuses'] += int(winnerbonuses)
      teams[loser]['bonuses'] += int(loserbonuses)

  with open('data/teams.json', 'w') as outfile:
    json.dump(teams, outfile, indent=2)