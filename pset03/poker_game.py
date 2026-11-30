from cards import deal, poker_classification

MIN_PLAYERS = 2
MAX_PLAYERS = 10


def get_number_of_players(response):
    # Returns a valid player count, or None after printing an error
    try:
        players = int(response)
    except ValueError:
        print("Please enter a whole number.")
        return None
    if not MIN_PLAYERS <= players <= MAX_PLAYERS:
        print(f"Number of players must be between "
              f"{MIN_PLAYERS} and {MAX_PLAYERS}.")
        return None
    return players


def play_round(players):
    for hand in deal(players, 5):
        cards = " ".join(str(card) for card in hand)
        print(f"{cards} is a {poker_classification(hand)}")
    print()


while True:
    response = input(
        f"Enter the number of players({MIN_PLAYERS}-{MAX_PLAYERS}): ")
    response = response.strip().lower()
    if response in ("bye", "exit"):
        break
    players = get_number_of_players(response)
    if players is not None:
        play_round(players)
