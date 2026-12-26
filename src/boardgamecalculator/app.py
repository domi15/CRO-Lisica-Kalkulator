import json
from pathlib import Path

import toga
from toga.style import Pack
from toga.style.pack import COLUMN, ROW

from .scoring import score_round


PLAYERS = 4
SUITS = ["Nema", "Herc ♥", "Karo ♦", "Tref ♣", "Pik ♠"]


class BoardGameCalculator(toga.App):
    def startup(self):
        self.players = ["P1", "P2", "P3", "P4"]
        self.rounds = []
        self.editing_round = None
        self.confirming_delete = False
        self._load_game()

        self.main_window = toga.MainWindow(title=self.formal_name)
        self.show_home()
        self.main_window.show()

    @property
    def save_path(self):
        return Path(self.paths.data) / "game.json"

    def _load_game(self):
        try:
            if self.save_path.exists():
                data = json.loads(self.save_path.read_text(encoding="utf-8"))
                players = data.get("players", self.players)
                rounds = data.get("rounds", [])
                if len(players) == 4:
                    self.players = [str(x)[:5] for x in players]
                self.rounds = rounds if isinstance(rounds, list) else []
        except (OSError, ValueError, TypeError):
            self.players = ["P1", "P2", "P3", "P4"]
            self.rounds = []

    def _save_game(self):
        self.save_path.parent.mkdir(parents=True, exist_ok=True)
        data = {"players": self.players, "rounds": self.rounds}
        self.save_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _totals(self):
        totals = [0, 0, 0, 0]
        for round_data in self.rounds:
            for i, points in enumerate(round_data["scores"]):
                totals[i] += points
        return totals

    def _label(self, text, **style):
        return toga.Label(text, style=Pack(**style))

    def _button(self, text, handler, **style):
        return toga.Button(text, on_press=handler, style=Pack(**style))

    def show_home(self):
        root = toga.Box(style=Pack(direction=COLUMN, margin=10, flex=1))
        root.add(self._label("CRO Lisica Kalkulator",
                             font_size=20, font_weight="bold", margin_bottom=8))

        totals = self._totals()
        player_header = toga.Box(style=Pack(direction=ROW, margin_bottom=10))
        for i in range(PLAYERS):
            player_box = toga.Box(style=Pack(direction=COLUMN, flex=1, margin=3))
            name_input = toga.TextInput(
                value=self.players[i],
                placeholder=f"Player {i+1}",
                style=Pack(flex=1, font_size=12),
            )
            name_input.on_change = lambda widget, idx=i: self._change_name(idx, widget.value)
            player_box.add(name_input)
            player_box.add(self._label(
                str(totals[i]),
                font_size=19,
                font_weight="bold",
                text_align="center",
                margin_top=4,
            ))
            player_header.add(player_box)
        root.add(player_header)

        # Round history: one horizontal row per round, with one cell per player.
        history = toga.Box(style=Pack(direction=COLUMN, flex=1))
        heading = toga.Box(style=Pack(direction=ROW, margin_bottom=4))
        heading.add(self._label("#", width=24, font_size=10, color="#666666"))
        for i in range(PLAYERS):
            heading.add(self._label(
                self.players[i] or f"P{i+1}",
                flex=1, font_size=10, text_align="center",
                font_weight="bold",
            ))
        history.add(heading)

        if not self.rounds:
            history.add(self._label(
                "Još nema unosa. Odaberite „Novi unos” za početak.",
                color="#777777", margin_top=12, margin_bottom=12,
                text_align="center",
            ))
        else:
            for idx, round_data in enumerate(self.rounds):
                row = toga.Box(style=Pack(direction=ROW, margin_top=4, margin_bottom=4))
                row.add(self._label(str(idx + 1), width=24, font_size=11))
                for points in round_data["scores"]:
                    row.add(self._label(
                        str(points), flex=1, text_align="center", font_size=12
                    ))
                row.add(self._button("Uredi", lambda w, n=idx: self.show_round_editor(n),
                                     font_size=9, margin=2))
                row.add(self._button("×", lambda w, n=idx: self.delete_round(n),
                                     font_size=10, margin=2))
                history.add(row)
                if round_data.get("adut", "Nema") != "Nema":
                    history.add(self._label(
                        f"Adut: {round_data['adut']}",
                        color="#777777", font_size=9, margin_left=26,
                    ))

        scroll = toga.ScrollContainer(content=history, style=Pack(flex=1))
        root.add(scroll)

        if self.confirming_delete:
            confirm_box = toga.Box(style=Pack(direction=COLUMN, margin=8))
            confirm_box.add(self._label(
                "Izbriši cijelu partiju i sve rundе?",
                font_weight="bold", margin_bottom=5,
            ))
            buttons = toga.Box(style=Pack(direction=ROW))
            buttons.add(self._button("Odustani", self.cancel_delete, flex=1, margin=5))
            buttons.add(self._button("Izbriši sve", self.confirm_delete,
                                     flex=1, margin=5))
            confirm_box.add(buttons)
            root.add(confirm_box)

        bottom = toga.Box(style=Pack(direction=ROW, margin_top=8))
        bottom.add(self._button("Obriši igru", self.ask_delete_game,
                                flex=1, margin=8))
        bottom.add(self._button("Novi unos", self.new_round,
                                flex=1, margin=8))
        root.add(bottom)
        self.main_window.content = root

    def _change_name(self, index, value):
        self.players[index] = (value or "")[:5]
        self._save_game()

    def new_round(self, widget):
        self.show_round_editor(None)

    def show_round_editor(self, round_index=None):
        self.editing_round = round_index
        existing = self.rounds[round_index] if round_index is not None else None

        root = toga.Box(style=Pack(direction=COLUMN, margin=10, flex=1))
        title = "Edit round" if existing else "Novi unos"
        root.add(self._label(title, font_size=20, font_weight="bold",
                             margin_bottom=4))
        root.add(self._label(
            "Unesite predviđanje i stvarne bodove za svakog igrača (0–8).",
            color="#666666", margin_bottom=8,
        ))

        self.entry_inputs = []
        grid = toga.Box(style=Pack(direction=ROW, margin_bottom=8))
        for i in range(PLAYERS):
            column = toga.Box(style=Pack(direction=COLUMN, flex=1, margin=3))
            column.add(self._label(self.players[i] or f"P{i+1}",
                                   font_weight="bold", text_align="center",
                                   margin_bottom=4))
            prediction = toga.TextInput(
                value=str(existing["predictions"][i]) if existing else "",
                placeholder="0-8",
                style=Pack(font_size=12, margin_bottom=4),
            )
            actual = toga.TextInput(
                value=str(existing["actuals"][i]) if existing else "",
                placeholder="0-8",
                style=Pack(font_size=12),
            )
            column.add(self._label("Tražio", font_size=10))
            column.add(prediction)
            column.add(self._label("Dobio", font_size=10, margin_top=4))
            column.add(actual)
            grid.add(column)
            self.entry_inputs.append((prediction, actual))
        root.add(grid)

        root.add(self._label("Adut", font_weight="bold", margin_top=4))
        self.adut_select = toga.Selection(
            items=SUITS,
            value=existing.get("adut", "Nema") if existing else "Nema",
            style=Pack(margin_bottom=8),
        )
        root.add(self.adut_select)

        message = self._label("", color="#B00020", margin_bottom=5)
        self.editor_message = message
        root.add(message)

        actions = toga.Box(style=Pack(direction=ROW, margin_top=8))
        actions.add(self._button("Odustani", self.cancel_editor, flex=1, margin=8))
        actions.add(self._button("Spremi unos", self.save_round, flex=1, margin=8))
        root.add(actions)
        self.main_window.content = root

    def _read_entry_values(self):
        predictions, actuals = [], []
        for prediction_input, actual_input in self.entry_inputs:
            for label, widget, target in (
                ("Tražio", prediction_input, predictions),
                ("Dobio", actual_input, actuals),
            ):
                raw = (widget.value or "").strip()
                try:
                    value = int(raw)
                except (TypeError, ValueError):
                    raise ValueError(f"Enter a whole number for {label.lower()} points.")
                if not 0 <= value <= 8:
                    raise ValueError(f"{label} points must be between 0 and 8.")
                target.append(value)
        return predictions, actuals

    def save_round(self, widget):
        try:
            predictions, actuals = self._read_entry_values()
            scores = score_round(predictions, actuals)
        except ValueError as error:
            self.editor_message.text = str(error)
            return

        round_data = {
            "predictions": predictions,
            "actuals": actuals,
            "scores": scores,
            "adut": self.adut_select.value or "Nema",
        }

        if self.editing_round is None:
            self.rounds.append(round_data)
        else:
            self.rounds[self.editing_round] = round_data

        self._save_game()
        self.confirming_delete = False
        self.show_home()

    def cancel_editor(self, widget):
        self.show_home()

    def delete_round(self, round_index):
        self.rounds.pop(round_index)
        self._save_game()
        self.show_home()

    def ask_delete_game(self, widget):
        self.confirming_delete = True
        self.show_home()

    def cancel_delete(self, widget):
        self.confirming_delete = False
        self.show_home()

    def confirm_delete(self, widget):
        self.players = ["P1", "P2", "P3", "P4"]
        self.rounds = []
        self.confirming_delete = False
        try:
            if self.save_path.exists():
                self.save_path.unlink()
        except OSError:
            self._save_game()
        self.show_home()
