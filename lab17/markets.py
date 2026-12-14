import csv
import matplotlib.pyplot as plt
from collections import Counter

with open('farmers_markets.csv', 'r') as file:
    markets = [row for row in csv.DictReader(file)]

# The columns that say whether a market sells a product ('Y' or 'N')
PRODUCTS = [
    'Tofu', 'Bakedgoods', 'Cheese', 'Crafts', 'Flowers', 'Eggs', 'Seafood',
    'Herbs', 'Vegetables', 'Honey', 'Jams', 'Maple', 'Meat', 'Nursery',
    'Nuts', 'Plants', 'Poultry', 'Prepared', 'Soap', 'Trees', 'Wine',
    'Coffee', 'Beans', 'Fruits', 'Grains', 'Juices', 'Mushrooms', 'PetFood',
    'WildHarvested']


def market_counts_by_state():
    return dict(Counter(m['State'] for m in markets))


def cities_with_multiple_markets():
    """Return a dictionary mapping (city, state) to its number of markets,
    for every city with more than one market. The state is part of the key
    because different states have cities with the same name. City names in
    the data have stray spaces and inconsistent capitalization, so they are
    compared ignoring both."""
    counts = Counter()
    names = {}
    for m in markets:
        city = m['city'].strip()
        if not city:
            continue
        key = (city.lower(), m['State'])
        counts[key] += 1
        names.setdefault(key, (city, m['State']))
    return {names[key]: count for key, count in counts.items() if count > 1}


def state_with_most_markets():
    """Return the state with the most markets and its number of markets."""
    return Counter(m['State'] for m in markets).most_common(1)[0]


def average_markets_per_state():
    """Return the average number of markets per state, counting every
    state that appears in the data (this includes District of Columbia,
    Puerto Rico, and the Virgin Islands)."""
    counts = market_counts_by_state()
    return sum(counts.values()) / len(counts)


def state_with_highest_snap_percentage():
    """Return the state with the highest percentage of markets accepting
    SNAP, and that percentage."""
    totals = Counter(m['State'] for m in markets)
    snap = Counter(m['State'] for m in markets if m['SNAP'] == 'Y')
    percentages = {state: 100 * snap[state] / totals[state]
                   for state in totals}
    best = max(percentages, key=percentages.get)
    return best, percentages[best]


def products_in_most_markets():
    """Return the products sold at the most markets, and how many markets
    sell them. More than one product is returned only if they tie."""
    counts = Counter(product for m in markets for product in PRODUCTS
                     if m[product] == 'Y')
    highest = max(counts.values())
    products = [product for product, count in counts.items()
                if count == highest]
    return products, highest


def plot_market_histogram():
    state_counts = market_counts_by_state()
    plt.bar(state_counts.keys(), state_counts.values())
    plt.xticks(rotation=90)
    plt.xlabel('State')
    plt.ylabel('Number of Farmers Markets')
    plt.title('Farmers Markets by State')
    plt.tight_layout()
    plt.show()


multi_market_cities = cities_with_multiple_markets()
top_state, top_state_count = state_with_most_markets()
snap_state, snap_percent = state_with_highest_snap_percentage()
top_products, top_product_count = products_in_most_markets()

print(f'Cities with multiple markets: {len(multi_market_cities)}')
print(f'State with the most markets: {top_state} ({top_state_count})')
print(f'Average markets per state: {average_markets_per_state():.1f}')
print(f'Highest SNAP percentage: {snap_state} ({snap_percent:.1f}%)')
print(f'Products in the most markets: {", ".join(top_products)} '
      f'({top_product_count})')
print(plot_market_histogram())
