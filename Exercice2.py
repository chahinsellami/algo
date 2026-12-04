import random


GRID_SIZE = 5
TOKEN_COUNT = 10
POPULATION_SIZE = 100
MAX_GENERATIONS = 1000
CROSSOVER_RATE = 0.8
MUTATION_RATE = 0.15
TOURNAMENT_SIZE = 3


def create_individual(rng):
    occupied = set(rng.sample(range(GRID_SIZE * GRID_SIZE), TOKEN_COUNT))
    return [int(index in occupied) for index in range(GRID_SIZE * GRID_SIZE)]


def repair_token_count(individual, rng):
    repaired = individual[:]
    occupied = [index for index, value in enumerate(repaired) if value]
    empty = [index for index, value in enumerate(repaired) if not value]

    while len(occupied) > TOKEN_COUNT:
        index = rng.choice(occupied)
        repaired[index] = 0
        occupied.remove(index)
        empty.append(index)

    while len(occupied) < TOKEN_COUNT:
        index = rng.choice(empty)
        repaired[index] = 1
        empty.remove(index)
        occupied.append(index)

    return repaired


def parity_errors(individual):
    errors = 0
    for row in range(GRID_SIZE):
        start = row * GRID_SIZE
        if sum(individual[start:start + GRID_SIZE]) % 2:
            errors += 1

    for column in range(GRID_SIZE):
        if sum(individual[row * GRID_SIZE + column] for row in range(GRID_SIZE)) % 2:
            errors += 1

    return errors


def select_parent(population, rng):
    candidates = rng.sample(population, TOURNAMENT_SIZE)
    return min(candidates, key=parity_errors)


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

    return (
        repair_token_count(child_a, rng),
        repair_token_count(child_b, rng),
    )


def mutate(individual, rng):
    mutated = individual[:]
    if rng.random() < MUTATION_RATE:
        occupied = [index for index, value in enumerate(mutated) if value]
        empty = [index for index, value in enumerate(mutated) if not value]
        remove_index = rng.choice(occupied)
        add_index = rng.choice(empty)
        mutated[remove_index] = 0
        mutated[add_index] = 1
    return mutated


def search(seed=None):
    rng = random.Random(seed)
    population = [create_individual(rng) for _ in range(POPULATION_SIZE)]

    for generation in range(MAX_GENERATIONS):
        population.sort(key=parity_errors)
        best = population[0]
        if parity_errors(best) == 0:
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

    population.sort(key=parity_errors)
    return population[0], MAX_GENERATIONS


def print_grid(individual):
    for row in range(GRID_SIZE):
        start = row * GRID_SIZE
        print(*individual[start:start + GRID_SIZE])


def main():
    solution, generation = search(seed=42)
    print("Parity errors:", parity_errors(solution))
    print("Generation:", generation)
    print_grid(solution)


if __name__ == "__main__":
    main()
