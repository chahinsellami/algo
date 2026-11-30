import random
import numpy as np

# Matrice des distances entre les villes
distance_matrix = [
    [0, 2, 2, 7, 15, 2, 5, 7, 6, 5],
    [2, 0, 10, 4, 7, 3, 7, 15, 8, 2],
    [2, 10, 0, 1, 4, 3, 3, 4, 2, 3],
    [7, 4, 1, 0, 2, 15, 7, 7, 5, 4],
    [7, 10, 4, 2, 0, 7, 3, 2, 2, 7],
    [2, 3, 3, 7, 7, 0, 1, 7, 2, 10],
    [5, 7, 3, 7, 3, 1, 0, 2, 1, float('inf')],
    [7, 7, 4, 7, 2, 7, 2, 0, 1, 10],
    [6, 8, 2, 5, 2, 2, 1, 1, 0, 15],
    [5, 2, 3, 4, 7, 10, float('inf'), 10, 15, 0]
]

# Matrice des phéromones sur les arêtes entre les villes
pheromone_matrix = np.ones_like(distance_matrix) / 10  # Initialisation des niveaux de phéromones

# Paramètres de l'algorithme ACO (Ant Colony Optimization)
num_ants = 20
taux_evaporation = 0.5
depot_pheromones = 1.0
alpha = 1.0
beta = 2.0

# Fonction pour calculer la distance totale d'un chemin
def calculer_distance_totale(chemin):
    distance = 0
    for i in range(len(chemin) - 1):
        distance += distance_matrix[chemin[i]][chemin[i + 1]]
    distance += distance_matrix[chemin[-1]][chemin[0]]  # Ajout de la distance de la dernière ville à la première ville
    return distance

# Fonction pour effectuer le tour d'une fourmi
def tour_de_fourmi():
    ville_depart = random.randint(0, len(distance_matrix) - 1)
    visite = set([ville_depart])
    chemin = [ville_depart]

    while len(visite) < len(distance_matrix):
        ville_actuelle = chemin[-1]
        probabilites = calculer_probabilites(ville_actuelle, visite)
        prochaine_ville = choisir_prochaine_ville(probabilites)
        visite.add(prochaine_ville)
        chemin.append(prochaine_ville)

    return chemin

# Fonction pour calculer les probabilités de déplacement depuis une ville
def calculer_probabilites(ville_actuelle, visite):
    valeurs_pheromones = pheromone_matrix[ville_actuelle]
    probabilites = []

    for ville in range(len(distance_matrix)):
        if ville not in visite:
            distance = distance_matrix[ville_actuelle][ville]
            pheromone = valeurs_pheromones[ville]
            probabilite = (pheromone ** alpha) * ((1 / distance) ** beta)
            probabilites.append((ville, probabilite))

    total_prob = sum(prob for _, prob in probabilites)
    probabilites = [(ville, prob / total_prob) for ville, prob in probabilites]

    return probabilites

# Fonction pour choisir la prochaine ville en fonction des probabilités
def choisir_prochaine_ville(probabilites):
    rand = random.random()
    prob_cumulative = 0

    for ville, prob in probabilites:
        prob_cumulative += prob
        if rand <= prob_cumulative:
            return ville

# Fonction pour mettre à jour les niveaux de phéromones sur les arêtes
def mettre_a_jour_pheromones(chemins):
    for i in range(len(pheromone_matrix)):
        for j in range(len(pheromone_matrix[i])):
            pheromone_matrix[i][j] *= taux_evaporation

    for chemin in chemins:
        distance = calculer_distance_totale(chemin)
        for i in range(len(chemin) - 1):
            pheromone_matrix[chemin[i]][chemin[i + 1]] += depot_pheromones / distance
        pheromone_matrix[chemin[-1]][chemin[0]] += depot_pheromones / distance

# Fonction principale de l'ACO pour trouver le meilleur chemin
def colonie_de_fourmis(nb_fourmis, nb_iterations):
    global pheromone_matrix
    meilleur_chemin = None
    meilleure_distance = float('inf')

    for iteration in range(nb_iterations):
        chemins_fourmis = [tour_de_fourmi() for _ in range(nb_fourmis)]
        mettre_a_jour_pheromones(chemins_fourmis)

        meilleur_chemin_actuel = min(chemins_fourmis, key=lambda chemin: calculer_distance_totale(chemin))
        meilleure_distance_actuelle = calculer_distance_totale(meilleur_chemin_actuel)

        if meilleure_distance_actuelle < meilleure_distance:
            meilleur_chemin = meilleur_chemin_actuel
            meilleure_distance = meilleure_distance_actuelle

    return meilleur_chemin

# Paramètres de l'ACO
nb_iterations_aco = 100

# Appliquer l'Algorithme de Colonie de Fourmis (ACO)
chemin_final = colonie_de_fourmis(num_ants, nb_iterations_aco)

# Afficher les résultats
print("Meilleur Chemin:", chemin_final)
print("Distance Totale:", calculer_distance_totale(chemin_final))
