import flet as ft
from bson.objectid import ObjectId
from pymongo import MongoClient


client = MongoClient("mongodb://localhost:27017/")
db = client["notas_db"]
collection = db["notas"]


def main(page: ft.Page):
    page.title = "App de Notas"
    page.window_width = 500
    page.window_height = 700
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 20

    title_input = ft.TextField(label="Titulo", width=400)
    content_input = ft.TextField(label="Conteudo", multiline=True, width=400)
    notes_count = ft.Text("0 notas", size=12, color=ft.Colors.GREY_400)
    notes_column = ft.Column(
        scroll=ft.ScrollMode.AUTO,
        spacing=12,
        expand=True,
    )

    def get_ordered_notes():
        notes = list(collection.find())
        notes.sort(
            key=lambda note: (
                note.get("position", 999999),
                note["_id"].generation_time,
                str(note["_id"]),
            )
        )
        return notes

    def normalize_positions():
        notes = get_ordered_notes()

        for index, note in enumerate(notes):
            if note.get("position") != index:
                collection.update_one(
                    {"_id": note["_id"]},
                    {"$set": {"position": index}},
                )

        return get_ordered_notes()

    def load_notes():
        notes_column.controls.clear()
        notes = normalize_positions()
        notes_count.value = f"{len(notes)} nota" if len(notes) == 1 else f"{len(notes)} notas"

        if not notes:
            notes_column.controls.append(
                ft.Container(
                    content=ft.Text(
                        "Nenhuma nota encontrada. Crie uma nota acima para comecar.",
                        color=ft.Colors.GREY_400,
                    ),
                    padding=10,
                )
            )
            page.update()
            return

        for index, note in enumerate(notes):
            note_id = str(note["_id"])

            title_field = ft.TextField(
                value=note.get("title", ""),
                width=300,
                label="Titulo",
            )

            content_field = ft.TextField(
                value=note.get("content", ""),
                width=300,
                label="Conteudo",
            )

            note_card = ft.Card(
                content=ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(
                                        f"Nota {index + 1} de {len(notes)}",
                                        size=12,
                                        color=ft.Colors.GREY_400,
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            ),
                            title_field,
                            content_field,
                            ft.Row(
                                controls=[
                                    ft.IconButton(
                                        icon=ft.Icons.SAVE,
                                        tooltip="Salvar alteracoes",
                                        on_click=lambda e,
                                        nid=note_id,
                                        t=title_field,
                                        c=content_field: update_note(
                                            nid,
                                            t.value,
                                            c.value,
                                        ),
                                    ),   
                                    ft.IconButton(
                                        icon=ft.Icons.DELETE,
                                        tooltip="Deletar nota",
                                        on_click=lambda e, nid=note_id: delete_note(nid),
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.KEYBOARD_ARROW_UP,
                                        tooltip="Mover para cima",
                                        disabled=index == 0,
                                        on_click=lambda e, nid=note_id: move_note(nid, -1),
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.KEYBOARD_ARROW_DOWN,
                                        tooltip="Mover para baixo",
                                        disabled=index == len(notes) - 1,
                                        on_click=lambda e, nid=note_id: move_note(nid, 1),
                                    ),
                                ]
                            ),
                        ]
                    ),
                    padding=10,
                )
            )

            notes_column.controls.append(note_card)

        page.update()

    def add_note(e):
        title = title_input.value.strip()
        content = content_input.value.strip()

        if not title and not content:
            return

        collection.insert_one(
            {
                "title": title or "Sem titulo",
                "content": content,
                "position": collection.count_documents({}),
            }
        )
        title_input.value = ""
        content_input.value = ""
        load_notes()

    def delete_note(note_id):
        collection.delete_one({"_id": ObjectId(note_id)})
        normalize_positions()
        load_notes()

    def update_note(note_id, title, content):
        collection.update_one(
            {"_id": ObjectId(note_id)},
            {
                "$set": {
                    "title": title,
                    "content": content,
                }
            },
        )
        load_notes()

    def move_note(note_id, direction):
        notes = normalize_positions()
        current_index = next(
            (
                index
                for index, note in enumerate(notes)
                if str(note["_id"]) == note_id
            ),
            None,
        )

        if current_index is None:
            load_notes()
            return

        target_index = current_index + direction
        if target_index < 0 or target_index >= len(notes):
            return

        current_note = notes[current_index]
        target_note = notes[target_index]

        collection.update_one(
            {"_id": current_note["_id"]},
            {"$set": {"position": target_index}},
        )
        collection.update_one(
            {"_id": target_note["_id"]},
            {"$set": {"position": current_index}},
        )
        load_notes()

    page.add(
        ft.Column(
            [
                ft.Text("Notas", size=24, weight="bold"),
                title_input,
                content_input,
                ft.Button("Adicione Nota", on_click=add_note),
                ft.Divider(),
                ft.Row(
                    [
                        ft.Text("Suas notas", size=14, weight=ft.FontWeight.BOLD),
                        notes_count,
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    width=400,
                ),
                ft.Container(
                    content=notes_column,
                    height=360,
                    width=430,
                    border=ft.Border.all(1, ft.Colors.GREY_800),
                    border_radius=8,
                    padding=8,
                ),
            ],
            expand=True,
        )
    )
    load_notes()


ft.run(main)
