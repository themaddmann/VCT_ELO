from utilities.data import create_team_data
from utilities.event import create_matches_file

if __name__ == '__main__':

  generate_gif = False

  # 2023
  create_matches_file('1188/champions-tour-2023-lock-in-s-o-paulo')
  create_matches_file('1191/champions-tour-2023-pacific-league')
  create_matches_file('1190/champions-tour-2023-emea-league')
  create_matches_file('1189/champions-tour-2023-americas-league')
  create_matches_file('1494/champions-tour-2023-masters-tokyo')
  create_matches_file('1664/champions-tour-2023-champions-china-qualifier')
  create_matches_file('1660/champions-tour-2023-pacific-last-chance-qualifier')
  create_matches_file('1659/champions-tour-2023-emea-last-chance-qualifier')
  create_matches_file('1658/champions-tour-2023-americas-last-chance-qualifier')
  create_matches_file('1657/valorant-champions-2023')

  create_team_data('2023')