import sys
import json
import os

try:
    from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                                 QHBoxLayout, QPushButton, QLabel, QScrollArea, 
                                 QTextEdit, QCheckBox, QMessageBox, QStackedWidget,
                                 QFrame, QSizePolicy)
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QPainter, QColor, QPen, QFont
except ImportError:
    print("Erro: PyQt6 não está instalado.")
    print("Por favor, instale executando: pip install PyQt6")
    sys.exit(1)

GAMES_FILE = "jogos_logica.json"

DEFAULT_GAMES = [
    {
        "id": "cafe_da_tarde",
        "title": "Café da Tarde",
        "description": "Descubra qual café cada cliente escolheu e quanto cada um gastou.",
        "categories": [
            {
                "name": "Cliente",
                "items": ["Arnaldo", "Everson", "Lucas", "Ronaldo"]
            },
            {
                "name": "Preço",
                "items": ["R$ 10", "R$ 15", "R$ 20", "R$ 25"]
            },
            {
                "name": "Café",
                "items": ["Cappuccino", "Espresso", "Latte", "Mocha"]
            }
        ],
        "clues": [
            "O cliente que gastou R$ 15 comprou um espresso ou é o Arnaldo.",
            "Everson gosta de mocha ou de espresso.",
            "Lucas gastou mais do que o cliente que comprou um espresso.",
            "O cliente que gastou R$ 20 comprou um cappuccino.",
            "O cliente que comprou um espresso gastou R$ 10.",
            "Lucas, quem comprou um mocha e quem gastou R$ 20 são clientes diferentes."
        ]
    }
]

class GridWidget(QWidget):
    def __init__(self, game):
        super().__init__()
        self.game = game
        self.cells = {}
        self.ui_cells = {}
        self.init_grid()
        
    def init_grid(self):
        cats = self.game["categories"]
        self.N = len(cats)
        if self.N < 2: return
        self.K = len(cats[0]["items"])
        
        self.CELL_SIZE = 35
        self.ROW_HEADER_W = 150
        self.COL_HEADER_H = 150
        
        width = self.ROW_HEADER_W + (self.N - 1) * self.K * self.CELL_SIZE + 50
        height = self.COL_HEADER_H + (self.N - 1) * self.K * self.CELL_SIZE + 50
        self.setMinimumSize(width, height)
        
        # Iniciar estados vazios
        for r in range(self.N - 1):
            for c in range(self.N - 1):
                if r + c < self.N - 1:
                    row_cat_idx = r
                    col_cat_idx = self.N - 1 - c
                    for i in range(self.K):
                        for j in range(self.K):
                            self.cells[(row_cat_idx, i, col_cat_idx, j)] = 0
                            
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        cats = self.game["categories"]
        if self.N < 2: return
        
        font = QFont("Arial", 10)
        bold_font = QFont("Arial", 11, QFont.Weight.Bold)
        
        # Desenhar Cabeçalhos das Colunas
        for c in range(self.N - 1):
            cat_idx = self.N - 1 - c
            cat = cats[cat_idx]
            x_start = self.ROW_HEADER_W + c * self.K * self.CELL_SIZE
            
            painter.setFont(bold_font)
            painter.drawText(int(x_start), 10, int(self.K * self.CELL_SIZE), 30, 
                             Qt.AlignmentFlag.AlignCenter, cat["name"])
            
            painter.setFont(font)
            for i, item in enumerate(cat["items"]):
                x = x_start + i * self.CELL_SIZE + self.CELL_SIZE / 2
                y = self.COL_HEADER_H - 10
                
                painter.save()
                painter.translate(x, y)
                painter.rotate(-90)
                # Eixo X agora aponta para CIMA. Eixo Y aponta para a DIREITA.
                painter.drawText(0, -10, 100, 20, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, item)
                painter.restore()

        # Desenhar Cabeçalhos das Linhas
        for r in range(self.N - 1):
            cat_idx = r
            cat = cats[cat_idx]
            y_start = self.COL_HEADER_H + r * self.K * self.CELL_SIZE
            
            painter.setFont(bold_font)
            painter.save()
            center_y = y_start + (self.K * self.CELL_SIZE) / 2
            painter.translate(30, center_y)
            painter.rotate(-90)
            painter.drawText(-100, -20, 200, 40, Qt.AlignmentFlag.AlignCenter, cat["name"])
            painter.restore()
            
            painter.setFont(font)
            for i, item in enumerate(cat["items"]):
                x = self.ROW_HEADER_W - 10
                y = y_start + i * self.CELL_SIZE
                painter.drawText(0, int(y), int(x), int(self.CELL_SIZE), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, item)
                
        # Desenhar Blocos e Células
        pen_normal = QPen(QColor("#ccc"), 1)
        pen_thick = QPen(QColor("black"), 2)
        
        self.ui_cells.clear()
        
        for r in range(self.N - 1):
            for c in range(self.N - 1):
                if r + c < self.N - 1:
                    row_cat_idx = r
                    col_cat_idx = self.N - 1 - c
                    x_start = self.ROW_HEADER_W + c * self.K * self.CELL_SIZE
                    y_start = self.COL_HEADER_H + r * self.K * self.CELL_SIZE
                    
                    for i in range(self.K):
                        for j in range(self.K):
                            x1 = int(x_start + j * self.CELL_SIZE)
                            y1 = int(y_start + i * self.CELL_SIZE)
                            w = int(self.CELL_SIZE)
                            
                            painter.setPen(pen_normal)
                            painter.setBrush(QColor("white"))
                            painter.drawRect(x1, y1, w, w)
                            
                            key = (row_cat_idx, i, col_cat_idx, j)
                            self.ui_cells[(x1, y1, w, w)] = key
                            
                            state = self.cells[key]
                            if state == 1:
                                pen_x = QPen(QColor("red"), 3)
                                painter.setPen(pen_x)
                                painter.drawLine(x1+8, y1+8, x1+w-8, y1+w-8)
                                painter.drawLine(x1+w-8, y1+8, x1+8, y1+w-8)
                            elif state == 2:
                                pen_o = QPen(QColor("green"), 3)
                                painter.setPen(pen_o)
                                painter.drawEllipse(x1+6, y1+6, w-12, w-12)
                                
                    painter.setPen(pen_thick)
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawRect(int(x_start), int(y_start), int(self.K*self.CELL_SIZE), int(self.K*self.CELL_SIZE))

    def mousePressEvent(self, event):
        x = event.position().x()
        y = event.position().y()
        
        advance = 0
        set_to = None
        if event.button() == Qt.MouseButton.LeftButton:
            advance = 1
        elif event.button() == Qt.MouseButton.RightButton:
            set_to = 1
            
        for (rect_x, rect_y, w, h), key in self.ui_cells.items():
            if rect_x <= x <= rect_x + w and rect_y <= y <= rect_y + h:
                if set_to is not None:
                    new_state = set_to if self.cells[key] != set_to else 0
                else:
                    new_state = (self.cells[key] + advance) % 3
                    
                self.cells[key] = new_state
                
                # Preenchimento automático de X ao marcar um O
                if new_state == 2:
                    row_cat_idx, row_item_idx, col_cat_idx, col_item_idx = key
                    for i in range(self.K):
                        if i != col_item_idx:
                            other_key = (row_cat_idx, row_item_idx, col_cat_idx, i)
                            if self.cells[other_key] != 2:
                                self.cells[other_key] = 1
                    for i in range(self.K):
                        if i != row_item_idx:
                            other_key = (row_cat_idx, i, col_cat_idx, col_item_idx)
                            if self.cells[other_key] != 2:
                                self.cells[other_key] = 1
                
                self.update()
                break
                
    def clear_grid(self):
        for key in self.cells:
            self.cells[key] = 0
        self.update()


class LogicPuzzleApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Desafios de Lógica")
        self.resize(1100, 800)
        
        self.games = self.load_games()
        self.current_edit_game = None
        
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        
        self.home_widget = QWidget()
        self.edit_widget = QWidget()
        self.play_widget = QWidget()
        
        self.stacked_widget.addWidget(self.home_widget)
        self.stacked_widget.addWidget(self.edit_widget)
        self.stacked_widget.addWidget(self.play_widget)
        
        self.init_home()
        self.init_edit()
        self.init_play()
        
        self.stacked_widget.setCurrentWidget(self.home_widget)

    def load_games(self):
        if os.path.exists(GAMES_FILE):
            try:
                with open(GAMES_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"Erro ao carregar {GAMES_FILE}: {e}")
                return DEFAULT_GAMES.copy()
        else:
            with open(GAMES_FILE, "w", encoding="utf-8") as f:
                json.dump(DEFAULT_GAMES, f, ensure_ascii=False, indent=4)
            return DEFAULT_GAMES.copy()

    def save_games(self):
        with open(GAMES_FILE, "w", encoding="utf-8") as f:
            json.dump(self.games, f, ensure_ascii=False, indent=4)

    def init_home(self):
        layout = QVBoxLayout(self.home_widget)
        
        title = QLabel("Desafios de Lógica")
        title.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        self.games_layout = QVBoxLayout()
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        container.setLayout(self.games_layout)
        scroll.setWidget(container)
        
        layout.addWidget(scroll)
        
        btn_new = QPushButton("Criar Novo Jogo")
        btn_new.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        btn_new.setMinimumHeight(50)
        btn_new.clicked.connect(self.new_game)
        layout.addWidget(btn_new)
        
        self.refresh_home()
        
    def refresh_home(self):
        # Limpar layout de jogos
        for i in reversed(range(self.games_layout.count())): 
            widget = self.games_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
                
        for game in self.games:
            frame = QFrame()
            frame.setFrameShape(QFrame.Shape.StyledPanel)
            flayout = QHBoxLayout(frame)
            
            lbl = QLabel(game["title"])
            lbl.setFont(QFont("Arial", 16, QFont.Weight.Bold))
            flayout.addWidget(lbl)
            
            flayout.addStretch()
            
            btn_play = QPushButton("Jogar")
            btn_play.setFont(QFont("Arial", 12))
            btn_play.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px;")
            btn_play.clicked.connect(lambda checked, g=game: self.show_play(g))
            flayout.addWidget(btn_play)
            
            btn_edit = QPushButton("Editar")
            btn_edit.setFont(QFont("Arial", 12))
            btn_edit.setStyleSheet("padding: 10px;")
            btn_edit.clicked.connect(lambda checked, g=game: self.show_edit(g))
            flayout.addWidget(btn_edit)
            
            self.games_layout.addWidget(frame)
            
        self.games_layout.addStretch()

    def init_edit(self):
        layout = QVBoxLayout(self.edit_widget)
        
        self.edit_title = QLabel("Editando Jogo")
        self.edit_title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        layout.addWidget(self.edit_title)
        
        lbl_info = QLabel("Modifique o JSON abaixo. Certifique-se de que todas as categorias possuam a mesma quantidade de itens.")
        layout.addWidget(lbl_info)
        
        self.text_edit = QTextEdit()
        self.text_edit.setFont(QFont("Courier", 13))
        layout.addWidget(self.text_edit)
        
        btn_layout = QHBoxLayout()
        
        btn_save = QPushButton("Salvar")
        btn_save.setStyleSheet("background-color: #2196F3; color: white; padding: 10px; font-weight: bold;")
        btn_save.clicked.connect(self.save_edit)
        btn_layout.addWidget(btn_save)
        
        self.btn_delete = QPushButton("Excluir Jogo")
        self.btn_delete.setStyleSheet("color: red; padding: 10px;")
        self.btn_delete.clicked.connect(self.delete_current_game)
        btn_layout.addWidget(self.btn_delete)
        
        btn_layout.addStretch()
        
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.setStyleSheet("padding: 10px;")
        btn_cancel.clicked.connect(lambda: self.stacked_widget.setCurrentWidget(self.home_widget))
        btn_layout.addWidget(btn_cancel)
        
        layout.addLayout(btn_layout)

    def init_play(self):
        self.play_layout = QVBoxLayout(self.play_widget)
        
        header_layout = QHBoxLayout()
        
        btn_back = QPushButton("< Voltar")
        btn_back.clicked.connect(lambda: self.stacked_widget.setCurrentWidget(self.home_widget))
        header_layout.addWidget(btn_back)
        
        btn_clear = QPushButton("Limpar Grade")
        btn_clear.clicked.connect(self.clear_grid_action)
        header_layout.addWidget(btn_clear)
        
        header_layout.addStretch()
        self.play_title = QLabel("")
        self.play_title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        header_layout.addWidget(self.play_title)
        header_layout.addStretch()
        
        self.play_layout.addLayout(header_layout)
        
        self.play_desc = QLabel("")
        self.play_desc.setWordWrap(True)
        self.play_layout.addWidget(self.play_desc)
        
        self.body_layout = QHBoxLayout()
        self.play_layout.addLayout(self.body_layout)
        
        # Grid Scroll Area
        self.grid_scroll = QScrollArea()
        self.grid_scroll.setWidgetResizable(True)
        self.body_layout.addWidget(self.grid_scroll, stretch=3)
        
        # Clues Scroll Area
        clues_container = QWidget()
        self.clues_layout = QVBoxLayout(clues_container)
        
        self.clues_scroll = QScrollArea()
        self.clues_scroll.setWidgetResizable(True)
        self.clues_scroll.setWidget(clues_container)
        self.body_layout.addWidget(self.clues_scroll, stretch=1)

    def show_edit(self, game):
        self.current_edit_game = game
        self.text_edit.setPlainText(json.dumps(game, ensure_ascii=False, indent=4))
        self.stacked_widget.setCurrentWidget(self.edit_widget)

    def save_edit(self):
        try:
            updated_game = json.loads(self.text_edit.toPlainText())
            
            if "categories" not in updated_game or len(updated_game["categories"]) < 2:
                raise ValueError("O jogo precisa de pelo menos 2 categorias.")
            
            k_items = len(updated_game["categories"][0]["items"])
            for cat in updated_game["categories"]:
                if len(cat["items"]) != k_items:
                    raise ValueError("Todas as categorias devem ter o exato mesmo número de itens.")
            
            for i, g in enumerate(self.games):
                if g["id"] == self.current_edit_game["id"]:
                    self.games[i] = updated_game
                    break
            self.save_games()
            QMessageBox.information(self, "Sucesso", "Jogo salvo com sucesso!")
            self.refresh_home()
            self.stacked_widget.setCurrentWidget(self.home_widget)
        except json.JSONDecodeError as e:
            QMessageBox.critical(self, "Erro de Formato JSON", f"JSON inválido:\n{e}")
        except Exception as e:
            QMessageBox.critical(self, "Erro de Validação", str(e))

    def delete_current_game(self):
        resp = QMessageBox.question(self, "Confirmar Exclusão", 
                                    f"Deseja realmente excluir '{self.current_edit_game['title']}'?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if resp == QMessageBox.StandardButton.Yes:
            self.games = [g for g in self.games if g["id"] != self.current_edit_game["id"]]
            self.save_games()
            self.refresh_home()
            self.stacked_widget.setCurrentWidget(self.home_widget)

    def new_game(self):
        new_game = {
            "id": f"game_{len(self.games)+1}",
            "title": "Novo Jogo",
            "description": "Descrição do jogo. Edite as categorias (elas precisam ter o mesmo número de itens) e as dicas abaixo.",
            "categories": [
                {"name": "Categoria 1", "items": ["A", "B", "C"]},
                {"name": "Categoria 2", "items": ["1", "2", "3"]},
                {"name": "Categoria 3", "items": ["X", "Y", "Z"]}
            ],
            "clues": [
                "A é 1.",
                "B não é X."
            ]
        }
        self.games.append(new_game)
        self.save_games()
        self.refresh_home()
        self.show_edit(new_game)

    def show_play(self, game):
        self.play_title.setText(game["title"])
        self.play_desc.setText(game["description"])
        
        self.grid_widget = GridWidget(game)
        self.grid_scroll.setWidget(self.grid_widget)
        
        # Limpar dicas antigas
        for i in reversed(range(self.clues_layout.count())): 
            w = self.clues_layout.itemAt(i).widget()
            if w: w.setParent(None)
            
        lbl_dicas = QLabel("Dicas")
        lbl_dicas.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        self.clues_layout.addWidget(lbl_dicas)
        
        for clue in game.get("clues", []):
            clue_widget = QWidget()
            clue_layout = QHBoxLayout(clue_widget)
            clue_layout.setContentsMargins(0, 5, 0, 5)
            
            cbox = QCheckBox()
            cbox.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            
            lbl = QLabel(clue)
            lbl.setFont(QFont("Arial", 11))
            lbl.setWordWrap(True)
            
            clue_layout.addWidget(cbox)
            clue_layout.addWidget(lbl)
            
            def make_toggle(l=lbl):
                return lambda state: self.toggle_clue_font(l, state)
                
            cbox.stateChanged.connect(make_toggle())
            
            self.clues_layout.addWidget(clue_widget)
            
        self.clues_layout.addStretch()
        self.stacked_widget.setCurrentWidget(self.play_widget)

    def toggle_clue_font(self, lbl, state):
        font = lbl.font()
        is_checked = (state == Qt.CheckState.Checked.value)
        font.setStrikeOut(is_checked)
        lbl.setFont(font)
        lbl.setStyleSheet("color: gray;" if is_checked else "color: black;")
        
    def clear_grid_action(self):
        if hasattr(self, 'grid_widget'):
            resp = QMessageBox.question(self, "Confirmar", "Deseja limpar todas as marcações da grade?",
                                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if resp == QMessageBox.StandardButton.Yes:
                self.grid_widget.clear_grid()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LogicPuzzleApp()
    window.show()
    sys.exit(app.exec())
