import flet as ft
import random
import math
import threading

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
            d+=self.distances[i][i+1]
        debut=path[0]
        fin=path[-1]
        d+=self.distances[debut][fin]
        return d

    def generate_all_paths(self):
        all_paths=[]
        nb_villes=len(self.distances)
        for i in range(self.n_ants):
            d=0
            ville_dep= random.randint(0,nb_villes-1)
            visite=[ville_dep]
            prec=ville_dep
            while len(visite)!=nb_villes:
                proba = self.compute_move_probabilities(visite)
                next_city=self.choose_next_city(proba)
                visite.append(next_city)
                d+=self.distances[prec][next_city]
                prec=next_city
            all_paths.append((visite,d))

    def compute_move_probabilities(self, path):
        last_city= path[-1]
        nb_villes=len(self.distances)
        proba=[0 for _ in range(nb_villes)]
        total=0
        for i in range(nb_villes):
            if i in path:
                proba[i]=0
            else:
                proba[i]=((self.pheromones[last_city][i])**self.alpha)/((self.distances[last_city][i])**self.beta)
                total+=proba[i]
        proba2= [p/total for p in proba]
        return proba2

    def choose_next_city(self,probabilities):
        nb_villes=len(self.distances)
        liste = [i for i in range(nb_villes)]
        next_city = random.choices(liste,weights=probabilities)[0]
        return next_city

    def deposit_pheromones(self, all_paths):
        n=len(all_paths)
        Q=100
        for k in range (n):
            d_min=math.inf
            i_min=None
            for i in range(k, n):
                if all_paths[i][0]<d_min:
                    d_min = all_paths[i][0]
                    i_min=i
            all_paths[k], all_paths[i_min] = all_paths[i_min], all_paths[k]
        best_paths= all_paths[:,self.n_bests+1]
        for (path, d) in best_paths:
            for i in range(len(path)-1):
                self.pheromones[path[i]][path[i+1]] += Q/d
                self.pheromones[path[i+1]][path[i]] += Q/d
            self.pheromones[path[0]][path[-1]] += Q/d
            self.pheromones[path[-1]][path[0]] += Q/d

    def evaporate_pheromones(self):
        n=len(self.pheromones)
        for i in range(n):
            for j in range(n):
                self.pheromones[i][j]*=self.decay
    def run(self, update_callback, stop_event):
        while stop_event:
            all_paths = self.generate_all_paths()
            if all_paths is not None: 
                for (path, d) in all_paths:
                    if d<self.best_distance:
                        self.best_path = path
            self.deposit_pheromones(all_paths)
            self.evaporate_pheromones()
            update_callback

if __name__ == "__main__":
    distances = [
        [0, 2, 9, 10],
        [1, 0, 6, 4],
        [15, 7, 0, 8],
        [6, 3, 12, 0]
    ]

    colony = AntColony(distances, n_ants=3, n_best=5, n_iterations=100, decay=0.95, alpha=1, beta=2)
    def update_callback(iteration, best, pheromones):
        path, distance = best
        if iteration % 10 == 0:
            print(f"Iteration {iteration}: best path {path} with distance {distance}")
            print("Pheromone matrix:")
            for row in pheromones:
                print(row)
    # Create a stop event
    stop_event = threading.Event()
    # Run the algorithm in the main thread for this example
    colony.run(update_callback, stop_event)
    # Best path found
    print(f"Best path found: {colony.best_path} with a distance of {colony.best_distance}")





        

            







def main(page: ft.Page):
    page.title = "Algorithm parameters"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20

    nodes = [] 

    nodes_field = ft.TextField(label="Number of nodes", value="20", width=150)
    ants_field = ft.TextField(label="Number of ants", value="15", width=150)
    iterations_field = ft.TextField(label="Iterations", value="100", width=150)

    graph_container = ft.Container(
        width=600,
        height=500,
        bgcolor="white",
        border=ft.Border.all(2, "black")
    )

    text = ft.Text("Ready to start", size=16, color="green")

    def generate_nodes():
        nonlocal nodes
        try:
            num_nodes = int(nodes_field.value)
        except ValueError:
            num_nodes = 20

        nodes = []
        for _ in range(num_nodes):
            x = random.uniform(50, 550)  # 50px margins
            y = random.uniform(50, 450)
            nodes.append((x, y))

        print(f"{len(nodes)} nodes generated")
        mat = compute_distances()
        print("Distance entre les noeuds 0 et 1 :", mat[0][1])
        draw_graph()

    def draw_graph():
        shapes = []
        for i in range (len(nodes)):
            x,y=nodes[i]
            circle = ft.Container(
                width=20,
                height=20,
                bgcolor="green",
                border_radius=10,
                left=x - 10,
                top=y - 10,
                content=ft.Text(str(i), size=10, color="white"),
                alignment=ft.alignment.Alignment(0, 0)
            )
            shapes.append(circle)

        graph_container.content = ft.Stack(
            controls=shapes,
            width=600,
            height=500
        )
        page.update()

    graph_button = ft.Button(
        "Generate Graph",
        on_click=lambda e: generate_nodes()
    )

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


    page.add(
        ft.Column([
            ft.Text("Algorithm parameters", size=20),
            ft.Row([nodes_field, ants_field, iterations_field]),
            graph_button,
            ft.Divider(),
            text,
            graph_container
        ])
    )
    generate_nodes()

if __name__ == "__main__":
    ft.run(main)