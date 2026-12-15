import flet as ft
import random
import math

def main(page: ft.Page):
    page.title = "Algorithm parameters"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20

    nodes = [] 

    nodes_field = ft.TextField(label="Number of nodes", value="20", width=150)
    ants_field = ft.TextField(label="Number of ants", value="15", width=150)
    iterations_field = ft.TextField(label="Iterations", value="100", width=150)

    # Graph area
    graph_container = ft.Container(
        width=600,
        height=500,
        bgcolor="white",
        border=ft.Border.all(2, "black")
    )

    status_text = ft.Text("Ready", size=16, color="green")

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
        draw_graph()

    def draw_graph():
        """Draw the nodes on the graph"""
        shapes = []

        # Draw each node as a green circle
        for i, (x, y) in enumerate(nodes):
            circle = ft.Container(
                width=20,
                height=20,
                bgcolor="green",
                border_radius=10,
                left=x - 10,  # Center the circle
                top=y - 10,
                content=ft.Text(str(i), size=10, color="white"),
                alignment=ft.alignment.Alignment(0, 0)
            )
            shapes.append(circle)

        # Update the container with a Stack (layered controls)
        graph_container.content = ft.Stack(
            controls=shapes,
            width=600,
            height=500
        )
        page.update()

    # Button to generate the graph
    generate_btn = ft.Button(
        "Generate Graph",
        on_click=lambda e: generate_nodes()
    )

    page.add(
        ft.Column([
            ft.Text("Algorithm parameters", size=20),
            ft.Row([nodes_field, ants_field, iterations_field]),
            generate_btn,
            ft.Divider(),
            status_text,
            graph_container
        ])
    )

    # Generate an initial graph
    generate_nodes()

if __name__ == "__main__":
    ft.run(main)