import math
import random


# math.inf marks a route between two cities as unavailable.
DISTANCES = [
    [0, 2, 2, 7, 15, 2, 5, 7, 6, 5],
    [2, 0, 10, 4, 7, 3, 7, 15, 8, 2],
    [2, 10, 0, 1, 4, 3, 3, 4, 2, 3],
    [7, 4, 1, 0, 2, 15, 7, 7, 5, 4],
    [7, 10, 4, 2, 0, 7, 3, 2, 2, 7],
    [2, 3, 3, 7, 7, 0, 1, 7, 2, 10],
    [5, 7, 3, 7, 3, 1, 0, 2, 1, math.inf],
    [7, 7, 4, 7, 2, 7, 2, 0, 1, 10],
    [6, 8, 2, 5, 2, 2, 1, 1, 0, 15],
    [5, 2, 3, 4, 7, 10, math.inf, 10, 15, 0],
]


def validate_distances(distances):
    size = len(distances)
    if size < 2 or any(len(row) != size for row in distances):
        raise ValueError("The distance matrix must be square and contain at least two cities.")

    for row_index, row in enumerate(distances):
        for column_index, distance in enumerate(row):
            if row_index == column_index:
                if distance != 0:
                    raise ValueError("The distance matrix diagonal must be zero.")
            elif math.isnan(distance) or distance <= 0:
                raise ValueError("Off-diagonal distances must be positive or infinity.")


def tour_length(tour, distances):
    # The tour returns to its starting city after visiting every city.
    total = sum(
        distances[source][destination]
        for source, destination in zip(tour, tour[1:])
    )
    return total + distances[tour[-1]][tour[0]]


def build_tour(distances, pheromones, alpha, beta, rng):
    city_count = len(distances)
    start = rng.randrange(city_count)
    tour = [start]
    unvisited = set(range(city_count))
    unvisited.remove(start)

    while unvisited:
        current = tour[-1]
        options = []
        log_weights = []

        for city in sorted(unvisited):
            distance = distances[current][city]
            if not math.isfinite(distance):
                continue
            # The final choice must also allow the tour to return to its start.
            if len(unvisited) == 1 and not math.isfinite(distances[city][start]):
                continue

            # Stronger pheromones and shorter distances make a city more likely to be chosen.
            pheromone = max(pheromones[current][city], 1e-300)
            options.append(city)
            log_weights.append(alpha * math.log(pheromone) - beta * math.log(distance))

        if not options:
            # No complete tour can be built from the current city.
            return None

        # Subtracting the maximum prevents overflow when calculating the weights.
        largest_log_weight = max(log_weights)
        weights = [math.exp(value - largest_log_weight) for value in log_weights]
        next_city = rng.choices(options, weights=weights, k=1)[0]
        tour.append(next_city)
        unvisited.remove(next_city)

    return tour


def ant_colony_search(
    distances,
    ant_count=20,
    iterations=100,
    evaporation_rate=0.5,
    alpha=1.0,
    beta=2.0,
    seed=None,
):
    validate_distances(distances)
    if ant_count < 1 or iterations < 1:
        raise ValueError("ant_count and iterations must be positive.")
    if not math.isfinite(evaporation_rate) or not 0 <= evaporation_rate <= 1:
        raise ValueError("evaporation_rate must be finite and between 0 and 1.")
    if not math.isfinite(alpha) or not math.isfinite(beta) or alpha < 0 or beta < 0:
        raise ValueError("alpha and beta must be finite and non-negative.")

    # A local generator makes runs reproducible without changing global random state.
    rng = random.Random(seed)
    city_count = len(distances)
    pheromones = [[0.1] * city_count for _ in range(city_count)]
    best_tour = None
    best_length = math.inf

    for _ in range(iterations):
        tours = []
        attempts = 0
        max_attempts = ant_count * 100

        while len(tours) < ant_count and attempts < max_attempts:
            attempts += 1
            tour = build_tour(distances, pheromones, alpha, beta, rng)
            if tour is None:
                continue
            length = tour_length(tour, distances)
            if math.isfinite(length):
                tours.append((tour, length))

        if not tours:
            raise RuntimeError("Could not construct a complete tour from the distance matrix.")

        iteration_best, iteration_length = min(tours, key=lambda item: item[1])
        if iteration_length < best_length:
            best_tour = iteration_best[:]
            best_length = iteration_length

        # Evaporation reduces the influence of older trails.
        for row in pheromones:
            for city in range(city_count):
                row[city] *= evaporation_rate

        for tour, length in tours:
            # Shorter tours deposit more pheromone.
            deposit = 1.0 / length
            cycle = tour + [tour[0]]
            for source, destination in zip(cycle, cycle[1:]):
                pheromones[source][destination] += deposit

    return best_tour, best_length


def main():
    best_tour, best_length = ant_colony_search(DISTANCES, seed=42)
    print("Best tour:", best_tour)
    print("Total distance:", best_length)


if __name__ == "__main__":
    # Run the search only when this file is executed directly.
    main()
