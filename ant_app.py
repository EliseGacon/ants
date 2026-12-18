import flet as ft
import random
import math
import threading
import time

class AntColony:
    def __init__(self, distances, n_ants, n_best, n_iterations, decay, alpha=1, beta=2):
        self.distances = distances
        self.n_ants = n_ants
        self.n_best = n_best
        self.n_iterations = n_iterations
        self.decay = decay
        self.alpha = alpha
        self.beta = beta
        self.best_path = None
        self.best_distance = math.inf
        self.pheromones=[[1 for i in range(len(distances))] for j in range(len(distances))]

    def compute_path_distance(self, path):
        d=0
        for i in range(len(path)-1):
            d+=self.distances[path[i]][path[i+1]] # à chaque itération, on ajoute la distance entre les deux villes suivantes du chemin
        debut=path[0]
        fin=path[-1]
        d+=self.distances[fin][debut] # on ajoute la distance entre la première et la dernière ville pour compléter la boucle
        return d

    def generate_all_paths(self):
        all_paths=[]
        nb_villes=len(self.distances)
        for i in range(self.n_ants): # pour chaque fourmi, on génère un chemin et la distance associée
            d=0
            ville_dep= random.randint(0,nb_villes-1) # on choisit au hasard une ville de départ (indexé par un numéro)
            visite=[ville_dep] # on garde en mémoire les villes déjà visitées, qui constituent également le chemin
            prec=ville_dep
            while len(visite)!=nb_villes: # tant que toutes les villes n'ont pas été visitées
                proba = self.compute_move_probabilities(visite) # on génère le tableau de probabilités associé au chemin déjà parcouru
                next_city=self.choose_next_city(proba) # on choisit la prochaine ville visitée
                visite.append(next_city)
                d+=self.distances[prec][next_city] # on ajoute la distance supplémentaire
                prec=next_city
            d+=self.distances[visite[-1]][visite[0]] # on ajoute la distance entre la première et la dernière ville pour compléter la boucle
            all_paths.append((visite,d)) # on ajoute le chemin et la distance trouvés à all_paths
        return all_paths

    def compute_move_probabilities(self, path):
        last_city= path[-1]
        nb_villes=len(self.distances)
        proba=[0 for _ in range(nb_villes)] # on initialise le tableau de probabilités à 0
        total=0 # somme des probas, pour rendre le tableau unitaire à la fin
        for i in range(nb_villes):
            if i in path: # si la ville est déjà visitée, on laisse la proba à 0
                proba[i]=0
            else: # sinon, on calcule la proba grâce à la formule décrite dans le TP
                proba[i]=((self.pheromones[last_city][i])**self.alpha)/((self.distances[last_city][i])**self.beta)
                total+=proba[i] 
        proba2= [p/total for p in proba] # on rend la loi de proba unitaire
        return proba2

    def choose_next_city(self,probabilities):
        nb_villes=len(self.distances)
        liste = [i for i in range(nb_villes)] # liste des villes (indexées par un numéro)
        next_city = random.choices(liste,weights=probabilities)[0] # on choisit aléatoirement une ville, en pondérant le choix par les probabilités calulées avant
        return next_city

    def deposit_pheromones(self, all_paths):
        Q=100
        sorted_paths = sorted(all_paths, key=lambda x: x[1]) # on trie la liste des chemins par ordre croissant de distance
        best_paths= sorted_paths[:self.n_best+1] # on selectionne uniquement les n_best meilleurs chemins
        for (path, d) in best_paths:
            for i in range(len(path)-1): # on ajoute des phéromones sur les meilleurs chemins
                self.pheromones[path[i]][path[i+1]] += Q/d
                self.pheromones[path[i+1]][path[i]] += Q/d
            self.pheromones[path[0]][path[-1]] += Q/d
            self.pheromones[path[-1]][path[0]] += Q/d

    def evaporate_pheromones(self):
        n=len(self.pheromones)
        for i in range(n):
            for j in range(n):
                self.pheromones[i][j]*=self.decay # sur toutes les arrêtes, les phéromones s'évaporent avec un facteur decay

    def run(self, update_callback, stop_event):
        for i in range (self.n_iterations):
            if stop_event.is_set(): # si le set_event est réalisé, on arrête le programme
                break
            all_paths = self.generate_all_paths() 
            for (path, d) in all_paths: # à chaque itération, on regarde si un meilleur chemin a été trouvé, auquel cas on le garde en mémoire
                if d<self.best_distance:
                    self.best_path = path
                    self.best_distance=d
            self.deposit_pheromones(all_paths) # on met à jour la matrice des phéromones
            self.evaporate_pheromones()
            update_callback(i, (self.best_path, self.best_distance), self.pheromones)

# Le code de définition de la classe AntColony fonctionne (il tourne et renvoit la bonne réponse sur l'exemple proposé dans le TP)



def main(page: ft.Page):
    page.title = "Algorithm parameters"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20

    nodes = []
    distances = []
    pheromones = []
    best_path = []
    iteration = 0
    running = False
    stop_event = threading.Event() 

    nodes_field = ft.TextField(label="Number of nodes", value="20", width=150)
    ants_field = ft.TextField(label="Number of ants", value="15", width=150)
    iterations_field = ft.TextField(label="Iterations", value="100", width=150)
    best_field = ft.TextField(label="Best ants", value="3", width=150)
    decay_field = ft.TextField(label="Evaporation", value="0.95", width=150)
    alpha_field = ft.TextField(label="Alpha", value="1", width=150)
    beta_field = ft.TextField(label="Beta", value="2", width=150)

    graph_container = ft.Container(
        width=600,
        height=500,
        bgcolor="white",
        border=ft.Border.all(2, "black")
    )

    text = ft.Text("Ready to start", size=16, color="green")
    iteration_text = ft.Text("Iteration: 0", size=16)
    pheromone_text = ft.Text("Average pheromones: ", size=14)
    path_text = ft.Text("Best path: ", size=14)

    def generate_nodes():
        """Generate random positions for the nodes"""
        nonlocal nodes, distances, pheromones

        try:
            num_nodes = int(nodes_field.value)
        except ValueError:
            num_nodes = 20

        nodes = []
        for _ in range(num_nodes):
            x = random.uniform(50, 550)
            y = random.uniform(50, 450)
            nodes.append((x, y))

        def compute_distances():
            n=len(nodes)
            L=[[0 for i in range(n)] for j in range (n)]
            for i in range(n):
                for j in range(n):
                    if i!=j:
                        x1,y1=nodes[i]
                        x2,y2=nodes[j]
                        d=math.sqrt((x2-x1)**2+(y2-y1)**2)
                        L[i][j]=d
            return L

        print(f"{len(nodes)} nodes generated")
        distances = compute_distances()
        print(distances)
        print("Distance entre les noeuds 0 et 1 :", distances[0][1])
        pheromones = [[1.0 for i in range(len(nodes))] for j in range(len(nodes))]

        draw_graph()

    def create_line(x1, y1, x2, y2, color, thickness):
        dx = x2 - x1
        dy = y2 - y1
        length = math.sqrt(dx*dx + dy*dy)
        angle = math.atan2(dy, dx)

        return ft.Container(
            width=length,
            height=thickness,
            bgcolor=color,
            left=x1,
            top=y1 - thickness / 2,
            rotate=ft.Rotate(
                angle=angle,
                alignment=ft.Alignment.CENTER_LEFT
            )
        )
    

    def draw_graph():
        """
        Draw the graph of cities with:
        - the edges weighted by the pheromones
        - the current best path in red
        - the numbered nodes (cities)
        """

        # List of shapes to display in the Stack
        shapes = []

        # ==========================
        # Draw the edges (pheromones)
        # ==========================
        if pheromones and len(pheromones) > 0:
            # Maximum pheromone value (for normalization)
            max_pheromone = max(max(row) for row in pheromones) if pheromones else 1

            # Loop over all pairs of nodes
            for i in range(len(nodes)):
                for j in range(i + 1, len(nodes)):
                    # Minimum threshold to avoid visual clutter
                    if pheromones[i][j] > 0.1:
                        # Opacity proportional to the amount of pheromone
                        opacity = min(1, pheromones[i][j] / max_pheromone)

                        # Thickness proportional to the pheromones
                        thickness = max(1, (pheromones[i][j] / max_pheromone) * 3)

                        # Create the line between the two nodes
                        line = create_line(
                            nodes[i][0], nodes[i][1],
                            nodes[j][0], nodes[j][1],
                            ft.Colors.with_opacity(opacity, ft.Colors.BLUE),
                            thickness
                        )
                        shapes.append(line)

        # ==========================
        # Draw the current best path
        # ==========================
        if best_path:
            n = len(best_path)
            for i in range(n):
                start_idx = best_path[i]
                end_idx = best_path[(i + 1) % n]

                # Safety check
                if start_idx < len(nodes) and end_idx < len(nodes):
                    line = create_line(
                        nodes[start_idx][0], nodes[start_idx][1],
                        nodes[end_idx][0], nodes[end_idx][1],
                        "red",   # Color of the best path
                        3        # Thicker line
                    )
                    shapes.append(line)

        # ==========================
        # Draw the nodes (cities)
        # ==========================
        for i, (x, y) in enumerate(nodes):
            shapes.append(
                ft.Container(
                    width=20,
                    height=20,
                    bgcolor="green",
                    border_radius=10,   # Circle
                    left=x - 10,
                    top=y - 10,
                    content=ft.Text(str(i), size=10, color="white"),
                    alignment=ft.alignment.Alignment(0, 0)
                )
            )

        # Update the graph container
        graph_container.content = ft.Stack(controls=shapes, width=600, height=500)
        page.update()


    graph_button = ft.Button(
        "Generate Graph",
        on_click=lambda e: generate_nodes()
    )

    
    def update_callback(iter_num, current_best_path, current_pheromones):
        nonlocal iteration, best_path, pheromones

        # Update the global variables
        iteration = iter_num
        best_path = current_best_path[0] if current_best_path else []
        pheromones = current_pheromones

        async def update_ui():
            # Display the iteration number
            iteration_text.value = f"Iteration: {iteration}"

            # Display the best path and its length
            if current_best_path:
                path_text.value = (
                    f"Best path: {best_path} "
                    f"(length: {current_best_path[1]:.2f})"
                )

            # Compute the average pheromone level
            avg = sum(sum(row) for row in pheromones) / (len(nodes) ** 2)
            pheromone_text.value = f"Average pheromones: {avg:.4f}"

            # Redraw the graph
            draw_graph()

        # Run asynchronously so the UI is not blocked
        page.run_task(update_ui)

    def start_algorithm(e):
        nonlocal running
        if running: # si l'algorithme est déjà en train de tourner, pas besoin de réaliser ce code pour démarrer l'algorithme
            return
        running = True
        stop_event.clear() # baisse le drapeau lié au stop_event
        start_btn.disabled = True
        stop_btn.disabled = False
        text.value = "Running..." # modifie le texte indiquant le statut de l'algorithme ainsi que sa couleur
        text.color = "orange"
        page.update() # on update la page pour afficher les modifications sur le status_text
        def run_ants():
            try: # on crée une colonie de fourmis à partir de la classe définie avant
                colony = AntColony( 
                    distances,
                    int(ants_field.value),
                    int(best_field.value),
                    int(iterations_field.value),
                    float(decay_field.value),
                    float(alpha_field.value),
                    float(beta_field.value),
                )
            except ValueError:
                colony = AntColony(distances, 15, 3, 100, 0.95, 1, 2) # valeurs par défaut des différents paramètres
            colony.run(update_callback, stop_event) # on run l'algorithme de la colonie
            async def finalize():
                nonlocal running
                running = False
                start_btn.disabled = False
                stop_btn.disabled = True
                # Keep "Stopped" or "Ready" if the run was interrupted
                if not stop_event.is_set(): # on met à jour le texte de statut
                    text.value = "Done"
                    text.color = "green"
                page.update()
            page.run_task(finalize)
        threading.Thread(target=run_ants, daemon=True).start()

    def stop_algorithm(e):
        stop_event.set() # on lève le drapeau correspondant au stop_event
        start_btn.disabled = False
        stop_btn.disabled = True
        text.value = "Stopped" # on met à jour le texte de statut
        text.color = "red"
        page.update()


    def restart_graph(e):
        nonlocal iteration, best_path, running
        running = False # on arrête de faire tourner l'algorithme
        stop_event.set()
        # on remet toutes les variables et tous les textes à leur valeur initiale
        iteration = 0
        best_path = []
        iteration_text.value = "Iteration: 0"
        path_text.value = "Best path: "
        pheromone_text.value = "Average pheromones: "
        text.value = "Ready to start"
        text.color = "green"
        start_btn.disabled = False
        stop_btn.disabled = True
        generate_nodes()


    start_btn = ft.Button("Start", on_click=start_algorithm)
    stop_btn = ft.Button("Stop", on_click=stop_algorithm,disabled=True)
    restart_btn = ft.Button("Restart", on_click=restart_graph)



    page.add(
        ft.Column([
            ft.Text("Algorithm parameters", size=20),
            ft.Row([nodes_field, ants_field, iterations_field]),
            ft.Row([best_field, decay_field, alpha_field, beta_field]),
            ft.Row([graph_button, start_btn, stop_btn, restart_btn]),
            ft.Divider(),
            text,
            iteration_text,
            path_text,
            pheromone_text,
            graph_container
        ],scroll=ft.ScrollMode.AUTO, expand=True)
    )
    
    generate_nodes()

if __name__ == "__main__":
    ft.run(main)