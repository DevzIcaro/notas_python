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
    page.bgcolor = "#101418"
    page.padding = 24

    title_input = ft.TextField(
        label="Titulo",
        width=390,
        border_radius=10,
        filled=True,
        bgcolor="#171D23",
        border_color="#2A333D",
        focused_border_color="#6DD3CE",
        cursor_color="#6DD3CE",
    )
    content_input = ft.TextField(
        label="Conteudo",
        multiline=True,
        min_lines=3,
        max_lines=4,
        width=390,
        border_radius=10,
        filled=True,
        bgcolor="#171D23",
        border_color="#2A333D",
        focused_border_color="#6DD3CE",
        cursor_color="#6DD3CE",
    )
    notes_count = ft.Text("0 notas", size=12, color="#A7B0BA")
    notes_column = ft.Column(
        scroll=ft.ScrollMode.AUTO,
        spacing=12,
        expand=True,
    )
    message_icon = ft.Icon(ft.Icons.INFO, size=18, color="#101418")
    message_text = ft.Text("", size=13, weight=ft.FontWeight.BOLD, color="#101418")
    message_card = ft.Container(
        content=ft.Row(
            [
                message_icon,
                message_text,
            ],
            spacing=8,
        ),
        width=430,
        bgcolor="#6DD3CE",
        border_radius=12,
        padding=ft.Padding.symmetric(horizontal=14, vertical=12),
        visible=False,
    )

    def show_message(message, color="#6DD3CE", icon=ft.Icons.CHECK_CIRCLE):
        message_text.value = message
        message_icon.name = icon
        message_card.bgcolor = color
        message_card.visible = True
        page.update()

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

    def get_note_visual_number(note_id):
        return str(int(str(note_id)[-6:], 16) % 10000).zfill(4)

    def load_notes():
        notes_column.controls.clear()
        notes = normalize_positions()
        notes_count.value = f"{len(notes)} nota" if len(notes) == 1 else f"{len(notes)} notas"

        if not notes:
            notes_column.controls.append(
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Icon(ft.Icons.NOTE_ADD_OUTLINED, size=34, color="#6DD3CE"),
                            ft.Text(
                                "Nenhuma nota encontrada.",
                                size=15,
                                weight=ft.FontWeight.BOLD,
                                color="#E8EEF2",
                            ),
                            ft.Text(
                                "Crie uma nota acima para comecar.",
                                size=12,
                                color="#A7B0BA",
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                    ),
                    alignment=ft.alignment.center,
                    padding=28,
                )
            )
            page.update()
            return

        for index, note in enumerate(notes):
            note_id = str(note["_id"])
            note_number = get_note_visual_number(note["_id"])

            title_field = ft.TextField(
                value=note.get("title", ""),
                width=335,
                label="Titulo",
                dense=True,
                border_radius=8,
                filled=True,
                bgcolor="#11171D",
                border_color="#27313A",
                focused_border_color="#6DD3CE",
            )

            content_field = ft.TextField(
                value=note.get("content", ""),
                width=335,
                label="Conteudo",
                multiline=True,
                min_lines=2,
                max_lines=3,
                dense=True,
                border_radius=8,
                filled=True,
                bgcolor="#11171D",
                border_color="#27313A",
                focused_border_color="#6DD3CE",
            )

            note_card = ft.Card(
                bgcolor="#171D23",
                elevation=0,
                content=ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Container(
                                        content=ft.Row(
                                            [
                                                ft.Icon(
                                                    ft.Icons.TAG,
                                                    size=14,
                                                    color="#101418",
                                                ),
                                                ft.Text(
                                                    f"Anotacao #{note_number}",
                                                    size=12,
                                                    weight=ft.FontWeight.BOLD,
                                                    color="#101418",
                                                ),
                                            ],
                                            spacing=5,
                                        ),
                                        bgcolor="#6DD3CE",
                                        border_radius=999,
                                        padding=ft.Padding.symmetric(
                                            horizontal=10,
                                            vertical=5,
                                        ),
                                        margin=ft.Margin(
                                            left=0,
                                            top=0,
                                            right=0,
                                            bottom=10,
                                        ),
                                    ),
                                    ft.Container(
                                        content=ft.Text(
                                            f"Nota {index + 1} de {len(notes)}",
                                            size=11,
                                            color="#D9FBF8",
                                        ),
                                        bgcolor="#193B3D",
                                        border_radius=999,
                                        padding=ft.Padding.symmetric(
                                            horizontal=10,
                                            vertical=5,
                                        ),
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
                                        icon_color="#6DD3CE",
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
                                        icon_color="#FF8A80",
                                        tooltip="Deletar nota",
                                        on_click=lambda e, nid=note_id: delete_note(nid),
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.KEYBOARD_ARROW_UP,
                                        icon_color="#C9D3DC",
                                        tooltip="Mover para cima",
                                        disabled=index == 0,
                                        on_click=lambda e, nid=note_id: move_note(nid, -1),
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.KEYBOARD_ARROW_DOWN,
                                        icon_color="#C9D3DC",
                                        tooltip="Mover para baixo",
                                        disabled=index == len(notes) - 1,
                                        on_click=lambda e, nid=note_id: move_note(nid, 1),
                                    ),
                                ]
                            ),
                        ]
                    ),
                    padding=14,
                    border=ft.Border.all(1, "#26313B"),
                    border_radius=12,
                )
            )

            notes_column.controls.append(note_card)

        page.update()

    def add_note(e):
        title = title_input.value.strip()
        content = content_input.value.strip()

        if not title and not content:
            show_message(
                "Digite um titulo ou conteudo antes de criar a nota.",
                "#FFD166",
                ft.Icons.WARNING,
            )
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
        show_message("Nota criada com sucesso.", "#6DD3CE", ft.Icons.CHECK_CIRCLE)

    def delete_note(note_id):
        collection.delete_one({"_id": ObjectId(note_id)})
        normalize_positions()
        load_notes()
        show_message("Nota deletada com sucesso.", "#FF8A80", ft.Icons.DELETE)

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
        show_message("Nota editada com sucesso.", "#6DD3CE", ft.Icons.SAVE)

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
                ft.Row(
                    [
                        ft.Container(
                            content=ft.Icon(ft.Icons.EDIT_NOTE, size=30, color="#101418"),
                            bgcolor="#6DD3CE",
                            border_radius=12,
                            padding=8,
                        ),
                        ft.Column(
                            [
                                ft.Text(
                                    "Notas",
                                    size=28,
                                    weight=ft.FontWeight.BOLD,
                                    color="#F4F7FA",
                                ),
                                ft.Text(
                                    "Organize ideias, tarefas e lembretes.",
                                    size=12,
                                    color="#A7B0BA",
                                ),
                            ],
                            spacing=0,
                        ),
                    ],
                    spacing=12,
                ),
                message_card,
                ft.Container(
                    content=ft.Column(
                        [
                            title_input,
                            content_input,
                            ft.ElevatedButton(
                                "Adicionar nota",
                                icon=ft.Icons.ADD,
                                on_click=add_note,
                                bgcolor="#6DD3CE",
                                color="#101418",
                                width=390,
                                height=44,
                            ),
                        ],
                        spacing=12,
                    ),
                    bgcolor="#151B21",
                    border=ft.Border.all(1, "#26313B"),
                    border_radius=16,
                    padding=16,
                ),
                ft.Row(
                    [
                        ft.Text(
                            "Suas notas",
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color="#F4F7FA",
                        ),
                        notes_count,
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    width=430,
                ),
                ft.Container(
                    content=notes_column,
                    height=330,
                    width=430,
                    bgcolor="#12181E",
                    border=ft.Border.all(1, "#26313B"),
                    border_radius=16,
                    padding=10,
                ),
            ],
            expand=True,
            spacing=16,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
    )
    load_notes()


ft.run(main)
