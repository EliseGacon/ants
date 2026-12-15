import flet as ft

def main(page: ft.Page):
    page.title = "Ant Colony Algorithm"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20

    # Add a title and a button
    title = ft.Text("Algorithm Visualization", size=24)
    test_button = ft.Button("Click me", on_click=lambda e: print("Button clicked!"))

    page.add(
        ft.Column([
            title,
            test_button
        ])
    )

if __name__ == "__main__":
    ft.run(main)