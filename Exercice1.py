import random


SIZE = 10
START = (0, 0)
EXIT = (9, 9)
PATH_LENGTH = 40
POPULATION_SIZE = 100
MAX_GENERATIONS = 300
CROSSOVER_RATE = 0.8
MUTATION_RATE = 0.1
TOURNAMENT_SIZE = 3

MAZE = [
    [0, 1, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 1, 1, 1, 1, 1, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 1, 0],
    [1, 1, 1, 1, 1, 1, 1, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 1, 1, 1, 1, 0, 1, 1, 1, 0],
    [0, 0, 0, 0, 1, 0, 0, 0, 1, 0],
    [1, 1, 1, 0, 1, 1, 1, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 1, 0],
    [0, 1, 1, 1, 1, 1, 1, 0, 0, 0],
]

MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def simulate(individual):
    position = START
    visited = {START}
    steps = 0

    for gene in individual:
        dx, dy = MOVES[gene]
        next_position = (position[0] + dx, position[1] + dy)
        row, column = next_position

        if not (0 <= row < SIZE and 0 <= column < SIZE):
            break
        if MAZE[row][column] == 1 or next_position in visited:
            break

        position = next_position
        visited.add(position)
        steps += 1
        if position == EXIT:
            break

    return position, steps


def fitness(individual):
    position, steps = simulate(individual)
    if position == EXIT:
        return 100 + (PATH_LENGTH - steps)

    distance = abs(EXIT[0] - position[0]) + abs(EXIT[1] - position[1])
    return (2 * (SIZE - 1) - distance) + 0.1 * steps


def create_individual(rng):
    return [rng.randrange(len(MOVES)) for _ in range(PATH_LENGTH)]


def select_parent(population, rng):
    candidates = rng.sample(population, TOURNAMENT_SIZE)
    return max(candidates, key=fitness)


def crossover(parent_a, parent_b, rng):
    if rng.random() >= CROSSOVER_RATE:
        return parent_a[:], parent_b[:]

    child_a = []
    child_b = []
    for gene_a, gene_b in zip(parent_a, parent_b):
        if rng.random() < 0.5:
            child_a.append(gene_a)
            child_b.append(gene_b)
        else:
            child_a.append(gene_b)
            child_b.append(gene_a)
    return child_a, child_b


def mutate(individual, rng):
    for index, direction in enumerate(individual):
        if rng.random() < MUTATION_RATE:
            alternatives = [move for move in range(len(MOVES)) if move != direction]
            individual[index] = rng.choice(alternatives)
    return individual


def evolve(seed=None):
    rng = random.Random(seed)
    population = [create_individual(rng) for _ in range(POPULATION_SIZE)]

    for generation in range(MAX_GENERATIONS):
        population.sort(key=fitness, reverse=True)
        best = population[0]
        if simulate(best)[0] == EXIT:
            return best, generation

        next_population = [best[:]]
        while len(next_population) < POPULATION_SIZE:
            parent_a = select_parent(population, rng)
            parent_b = select_parent(population, rng)
            child_a, child_b = crossover(parent_a, parent_b, rng)
            next_population.append(mutate(child_a, rng))
            if len(next_population) < POPULATION_SIZE:
                next_population.append(mutate(child_b, rng))
        population = next_population

    population.sort(key=fitness, reverse=True)
    return population[0], MAX_GENERATIONS


def main():
    solution, generation = evolve(seed=42)
    position, steps = simulate(solution)
    print("Best position:", (position[0] + 1, position[1] + 1))
    print("Valid steps:", steps)
    print("Fitness:", fitness(solution))
    print("Generations:", generation)


if __name__ == "__main__":
    main()
