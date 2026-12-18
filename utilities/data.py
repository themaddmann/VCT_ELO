import csv
import json
from pathlib import Path
import pandas as pd

def create_match_data(filename):
  print('---Creating match data for ' + filename + '---')
  with open(filename, encoding='utf-8', newline='') as csvfile:
    matchreader = csv.DictReader(csvfile)

    winners = []
    losers = []
    margins = []
    wkprs = []
    wdprs = []
    pistols = []
    pconversions = []
    bconversions = []

    for row in matchreader:
      winner = row['winner']
      loser = row['loser']
      margin = int(row['winner rounds']) - int(row['loser rounds'])
      winkpr = int(row['winner kills'])/int(row['total rounds'])
      losekpr = int(row['loser kills'])/int(row['total rounds'])
      pistol = row['winner pistols']
      pconversion = row['winner conversions']
      bconversion = row['winner bonuses']

      winners.append(winner)
      losers.append(loser)
      margins.append(margin)
      wkprs.append(winkpr)
      wdprs.append(losekpr)
      pistols.append(pistol)
      pconversions.append(pconversion)
      bconversions.append(bconversion)

  df = pd.DataFrame(
    {
      "Winner": winners,
      "Loser": losers,
      "Margin": margins,
      "Winner Kills/Round": wkprs,
      "Winner Deaths/Round": wdprs,
      "Pistols": pistols,
      "Pistol Conversions": pconversions,
      "Bonus Conversions": bconversions
    }
  )

  path = Path('data/Valorant Ratings.xlsx')
  mode = 'a' if path.exists() else 'w'

  kwargs = {'mode': mode, 'engine': 'openpyxl'}
  if mode == 'a':
    kwargs['if_sheet_exists'] = 'overlay'

  with pd.ExcelWriter('data/Valorant Ratings.xlsx', **kwargs) as writer:
    if mode == 'a':
      startrow = writer.sheets['match data'].max_row
      df.to_excel(writer, sheet_name='match data', startrow=startrow, header=False, index=False)
    else:
      df.to_excel(writer, sheet_name='match data', index=False)
  print('---Successfully created match data for ' + filename + '---')

def create_team_data(year):
  print('---Creating team data---')
  calculate_strength_of_schedule()
  with open('data/teams.json', encoding='utf-8') as encoded_teams:
    eteams = json.load(encoded_teams)

  teams = []
  regions = []
  maps = []
  winpcts = []
  margins = []
  sos = []
  kprs = []
  dprs = []
  pistolspg = []
  pconversionspg = []
  bconversionspg = []

  for team in eteams:
    winpct = eteams[team]['wins']/eteams[team]['maps']
    rpg = eteams[team]['rounds won']/eteams[team]['maps']
    opprpg = (eteams[team]['total rounds']-eteams[team]['rounds won'])/eteams[team]['maps']
    margin = rpg - opprpg
    kpr = eteams[team]['kills']/eteams[team]['total rounds'] 
    dpr = eteams[team]['deaths']/eteams[team]['total rounds']
    pistolpg = eteams[team]['pistols']/eteams[team]['maps']
    pconvpg = eteams[team]['conversions']/eteams[team]['maps']
    bconvpg = eteams[team]['bonuses']/eteams[team]['maps']

    teams.append(team)
    regions.append(eteams[team]['league'])
    maps.append(eteams[team]['maps'])
    winpcts.append(winpct)
    margins.append(margin)
    sos.append(eteams[team]['strength of schedule'])
    kprs.append(kpr)
    dprs.append(dpr)
    pistolspg.append(pistolpg)
    pconversionspg.append(pconvpg)
    bconversionspg.append(bconvpg)

  df = pd.DataFrame(
    {
      'Team': teams,
      'Region': regions,
      'Maps': maps,
      'Win %': winpcts,
      'Avg. MoV': margins,
      'SoS': sos,
      'Kills/Round': kprs,
      'Deaths/Round': dprs,
      'Pistols/Game': pistolspg,
      'Pistol Conversions/Game': pconversionspg,
      'Bonus Conversions/Game': bconversionspg
    }
  )

  path = Path('data/Valorant Ratings.xlsx')
  mode = 'a' if path.exists() else 'w'

  kwargs = {'mode': mode, 'engine': 'openpyxl'}
  if mode == 'a':
    kwargs['if_sheet_exists'] = 'replace'

  with pd.ExcelWriter('data/Valorant Ratings.xlsx', **kwargs) as writer:
      df.to_excel(writer, sheet_name='team data - ' + year, index=False)
  print('---Successfully created team data---')

def calculate_strength_of_schedule():
  print('---Starting strength of schedule calculation---')
  with open('data/teams.json', encoding='utf-8') as encoded_teams:
    teams = json.load(encoded_teams)

  for team in teams:
    teams[team]['strength of schedule'] = 0
    oppmov = 0
    for opponent in teams[team]["opponents"]:
      oppmov += teams[opponent]["rounds won"]/teams[opponent]["maps"] - (teams[opponent]["total rounds"] - teams[opponent]["rounds won"])/teams[opponent]["maps"]
    sos = oppmov/teams[team]["maps"]
    teams[team]['strength of schedule'] = sos
  
  with open('data/teams.json', 'w') as outfile:
    json.dump(teams, outfile, indent=2)
  print('---Ending Strength of Schedule Calculation---')