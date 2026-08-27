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

# Arquivo local onde o estado dos jogos criados ou editados será persistido
GAMES_FILE = "jogos_logica.json"

# Estrutura de dados padrão contendo o jogo base "Café da Tarde".
# Cada jogo é representado por um dicionário JSON contendo metadados, categorias e dicas.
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
    """
    Widget customizado responsável por renderizar a grade interativa do jogo.
    Utiliza o QPainter para desenhar a matriz lógica clássica (em formato de "escada") 
    e mapeia os eventos de clique do mouse nas células virtuais.
    """
    def __init__(self, game):
        super().__init__()
        self.game = game
        
        # Dicionário que mapeia a tupla de coordenadas lógicas (row_cat, row_item, col_cat, col_item) para o estado.
        # Estados: 0 = Vazio, 1 = X (Vermelho/Falso), 2 = O (Verde/Verdadeiro)
        self.cells = {}
        
        # Mapeamento do retângulo físico da UI (x, y, largura, altura) para a chave lógica da célula correspondente.
        # Fundamental para detectar onde exatamente o usuário clicou.
        self.ui_cells = {}
        
        self.init_grid()
        
    def init_grid(self):
        cats = self.game["categories"]
        self.N = len(cats) # Quantidade total de categorias
        if self.N < 2: return
        self.K = len(cats[0]["items"]) # Quantidade de itens por categoria (deve ser simétrica)
        
        # Constantes de dimensionamento da interface geométrica
        self.CELL_SIZE = 35
        self.ROW_HEADER_W = 150
        self.COL_HEADER_H = 150
        
        # Cálculo da dimensão mínima do widget para que o QScrollArea pai consiga gerar as barras de rolagem
        width = self.ROW_HEADER_W + (self.N - 1) * self.K * self.CELL_SIZE + 50
        height = self.COL_HEADER_H + (self.N - 1) * self.K * self.CELL_SIZE + 50
        self.setMinimumSize(width, height)
        
        # Inicialização do estado de todas as células necessárias
        # A malha de categorias (blocos KxK) só é desenhada quando a linha for menor que a coluna (r + c < N - 1)
        # Isso gera o clássico layout estrutural em formato de 'escada' encostado na margem superior esquerda.
        for r in range(self.N - 1):
            for c in range(self.N - 1):
                if r + c < self.N - 1:
                    row_cat_idx = r
                    col_cat_idx = self.N - 1 - c
                    for i in range(self.K):
                        for j in range(self.K):
                            self.cells[(row_cat_idx, i, col_cat_idx, j)] = 0
                            
    def paintEvent(self, event):
        """
        Sobrescrita do evento de pintura nativo do Qt (Render Loop).
        É disparado automaticamente pelo framework sempre que a tela precisa ser redesenhada (ex: repaint(), update()).
        """
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing) # Ativa o antialiasing para suavizar as bordas de textos e linhas (X e O)
        
        cats = self.game["categories"]
        if self.N < 2: return
        
        font = QFont("Arial", 10)
        bold_font = QFont("Arial", 11, QFont.Weight.Bold)
        
        # --- Desenhar Cabeçalhos das Colunas ---
        # São desenhados sequencialmente da esquerda para a direita.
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
                
                # Para rotacionar o texto em -90 graus, usamos operações matriciais de contexto.
                painter.save() # Salva a matriz de transformação atual
                painter.translate(x, y) # Move a origem (0,0) para a posição do texto
                painter.rotate(-90)
                # O referencial mudou: O Eixo X agora aponta para "cima" e o Eixo Y aponta para a "direita".
                # Coordenadas (0, -10) desenham a string perfeitamente centralizada em relação à largura da coluna.
                painter.drawText(0, -10, 100, 20, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, item)
                painter.restore() # Restaura o plano cartesiano original para os próximos elementos

        # --- Desenhar Cabeçalhos das Linhas ---
        # Desenhados de cima para baixo.
        for r in range(self.N - 1):
            cat_idx = r
            cat = cats[cat_idx]
            y_start = self.COL_HEADER_H + r * self.K * self.CELL_SIZE
            
            painter.setFont(bold_font)
            painter.save()
            center_y = y_start + (self.K * self.CELL_SIZE) / 2
            painter.translate(30, center_y)
            painter.rotate(-90)
            # Como a origem foi centralizada na altura, passamos offsets negativos para centralizar o boundingRect do texto.
            painter.drawText(-100, -20, 200, 40, Qt.AlignmentFlag.AlignCenter, cat["name"])
            painter.restore()
            
            painter.setFont(font)
            for i, item in enumerate(cat["items"]):
                x = self.ROW_HEADER_W - 10
                y = y_start + i * self.CELL_SIZE
                painter.drawText(0, int(y), int(x), int(self.CELL_SIZE), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, item)
                
        # --- Desenhar Matriz, Células e Símbolos Lógicos ---
        pen_normal = QPen(QColor("#ccc"), 1)
        pen_thick = QPen(QColor("black"), 2)
        
        self.ui_cells.clear() # Limpa o mapa de zonas clicáveis para recálculo a cada frame (útil se as dimensões forem redimensionadas)
        
        for r in range(self.N - 1):
            for c in range(self.N - 1):
                # O tabuleiro de um problema lógico desenha blocos (grid KxK) interligando diferentes categorias, mas sem redudâncias.
                if r + c < self.N - 1:
                    row_cat_idx = r
                    col_cat_idx = self.N - 1 - c
                    x_start = self.ROW_HEADER_W + c * self.K * self.CELL_SIZE
                    y_start = self.COL_HEADER_H + r * self.K * self.CELL_SIZE
                    
                    # Iteração pelas células iterativas individuais (i = row, j = col) da submatriz em questão
                    for i in range(self.K):
                        for j in range(self.K):
                            x1 = int(x_start + j * self.CELL_SIZE)
                            y1 = int(y_start + i * self.CELL_SIZE)
                            w = int(self.CELL_SIZE)
                            
                            painter.setPen(pen_normal)
                            painter.setBrush(QColor("white"))
                            painter.drawRect(x1, y1, w, w)
                            
                            # Registra as bounds físicas da célula para conseguir interceptar os cliques do mouse posteriormente
                            key = (row_cat_idx, i, col_cat_idx, j)
                            self.ui_cells[(x1, y1, w, w)] = key
                            
                            state = self.cells[key]
                            if state == 1:
                                # Renderização condicional: 'X' indicando impossibilidade/incompatibilidade
                                pen_x = QPen(QColor("red"), 3)
                                painter.setPen(pen_x)
                                painter.drawLine(x1+8, y1+8, x1+w-8, y1+w-8)
                                painter.drawLine(x1+w-8, y1+8, x1+8, y1+w-8)
                            elif state == 2:
                                # Renderização condicional: 'O' indicando correlação confirmada entre os elementos
                                pen_o = QPen(QColor("green"), 3)
                                painter.setPen(pen_o)
                                painter.drawEllipse(x1+6, y1+6, w-12, w-12)
                                
                    # Desenha o traço grosso delimitador demaracando o limite visual do cruzamento das duas categorias
                    painter.setPen(pen_thick)
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawRect(int(x_start), int(y_start), int(self.K*self.CELL_SIZE), int(self.K*self.CELL_SIZE))

    def mousePressEvent(self, event):
        """
        Action Event Listener: Captura os cliques do mouse propagados sobre o Widget de matriz.
        Filtra as colisões das coordenadas de entrada verificando intersection contra o ui_cells map.
        """
        x = event.position().x()
        y = event.position().y()
        
        advance = 0
        set_to = None
        
        # O botão esquerdo altera incrementalmente o estado cíclico: Vazio (0) -> Falso/X (1) -> Verdadeiro/O (2)
        if event.button() == Qt.MouseButton.LeftButton:
            advance = 1
        # O botão direito atua como um atalho de UI/UX, injetando o 'X' diretamente pois ele é a ação dominante (alta frequência) no jogo
        elif event.button() == Qt.MouseButton.RightButton:
            set_to = 1
            
        for (rect_x, rect_y, w, h), key in self.ui_cells.items():
            if rect_x <= x <= rect_x + w and rect_y <= y <= rect_y + h:
                if set_to is not None:
                    # Alternância rápida para o click direito: Se clicou com o direito e já era X, volta para Vazio (toggle). Senão, crava como X.
                    new_state = set_to if self.cells[key] != set_to else 0
                else:
                    # Algoritmo de rotação modular (base 3)
                    new_state = (self.cells[key] + advance) % 3
                    
                self.cells[key] = new_state
                
                # RECURSO DE INFERÊNCIA AUTOMÁTICA (Propagação Dedutiva Limitada):
                # Devido à natureza biunívoca (relação 1-para-1 mútua) do problema, confirmar um elo (Green O)
                # descarta todos os demais itens daquela linha e coluna do sub-bloco sendo analisado, gerando exclusão mútua ("X").
                if new_state == 2:
                    row_cat_idx, row_item_idx, col_cat_idx, col_item_idx = key
                    # Assinala colaterais da linha como falsos
                    for i in range(self.K):
                        if i != col_item_idx:
                            other_key = (row_cat_idx, row_item_idx, col_cat_idx, i)
                            if self.cells[other_key] != 2: # Somente sobscreve se ainda não for um match validado (evita colapsar conflitos estritos)
                                self.cells[other_key] = 1
                    # Assinala colaterais da coluna como falsos
                    for i in range(self.K):
                        if i != row_item_idx:
                            other_key = (row_cat_idx, i, col_cat_idx, col_item_idx)
                            if self.cells[other_key] != 2:
                                self.cells[other_key] = 1
                
                # Emite instrução de invalidação de renderização para o framework. 
                # A tela invocará implicitamente o paintEvent() no próximo ciclo.
                self.update()
                break
                
    def clear_grid(self):
        """Redefine globalmente a malha de estados da instância persistente."""
        for key in self.cells:
            self.cells[key] = 0
        self.update()


class LogicPuzzleApp(QMainWindow):
    """
    Controlador (Controller/View) principal que gerencia o ciclo de vida e roteamento da aplicação.
    Herda de QMainWindow para suportar implementações de alto nível.
    Gerencia a lógica de roteamento visual entre as diversas telas utilizando o contêiner QStackedWidget.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Desafios de Lógica")
        self.resize(1100, 800)
        
        self.games = self.load_games()
        self.current_edit_game = None
        
        # Controlador de pilha que possibilita transações de instâncias UI sem o peso de destruição e reconstrução de sub-elementos (View Router)
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        
        # Constrói preventivamente as três áreas lógicas da arquitetura: Root Dashboard, Form Editor e Game Session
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
        """Parser de desserialização (Disk-read IO). Constrói o state map primário partindo da base local, ou fallback caso inexistente."""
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
        """Rotina de commit de serialização (Disk-write IO). Atualiza o repositório lógico no host file system."""
        with open(GAMES_FILE, "w", encoding="utf-8") as f:
            json.dump(self.games, f, ensure_ascii=False, indent=4)

    def init_home(self):
        """Componentização da hierarquia DOM em PyQt para o Menu Principal."""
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
        """
        Ciclo de reconciliação de UI. Destrói layouts desatualizados iterando em ordem reversa 
        e reconstrói os botões mapeando a lista corrente instanciada em self.games.
        """
        for i in reversed(range(self.games_layout.count())): 
            widget = self.games_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
                
        # Montagem dinâmica dos painéis (Cards) de jogo disponíveis no estado da aplicação
        for game in self.games:
            frame = QFrame()
            frame.setFrameShape(QFrame.Shape.StyledPanel)
            flayout = QHBoxLayout(frame)
            
            lbl = QLabel(game["title"])
            lbl.setFont(QFont("Arial", 16, QFont.Weight.Bold))
            flayout.addWidget(lbl)
            
            flayout.addStretch()
            
            # Action: Lança a Activity (View) de Session Game com o payload selecionado
            btn_play = QPushButton("Jogar")
            btn_play.setFont(QFont("Arial", 12))
            btn_play.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px;")
            # Utiliza injeção semântica Lambda limitando o escopo com default args (g=game) prevenindo Late-Binding Closure issues em loops de Python.
            btn_play.clicked.connect(lambda checked, g=game: self.show_play(g))
            flayout.addWidget(btn_play)
            
            # Action: Rotação de contexto para a View de configuração RAW JSON
            btn_edit = QPushButton("Editar")
            btn_edit.setFont(QFont("Arial", 12))
            btn_edit.setStyleSheet("padding: 10px;")
            btn_edit.clicked.connect(lambda checked, g=game: self.show_edit(g))
            flayout.addWidget(btn_edit)
            
            self.games_layout.addWidget(frame)
            
        self.games_layout.addStretch()

    def init_edit(self):
        """Inicializa as instâncias alocadas para a sessão de debug/edição orientada a document store."""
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
        """Arquitetura layoutizada base da sessão do Grid: Master Layout vertical com divisão em Header e Container Horizontal (Grid + Sidebar)."""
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
        
        # Container wrapper para lidar com overflow no canvas matricial (Matrizes densas em displays restritos)
        self.grid_scroll = QScrollArea()
        self.grid_scroll.setWidgetResizable(True)
        self.body_layout.addWidget(self.grid_scroll, stretch=3)
        
        # Container responsável pela renderização da listagem mutável de dicas (pistas do desafio)
        clues_container = QWidget()
        self.clues_layout = QVBoxLayout(clues_container)
        
        self.clues_scroll = QScrollArea()
        self.clues_scroll.setWidgetResizable(True)
        self.clues_scroll.setWidget(clues_container)
        self.body_layout.addWidget(self.clues_scroll, stretch=1)

    def show_edit(self, game):
        """Ativa o Viewport Editor, desserializando o dict do modelo para uma string JSON legível estruturada (Indent=4)."""
        self.current_edit_game = game
        self.text_edit.setPlainText(json.dumps(game, ensure_ascii=False, indent=4))
        self.stacked_widget.setCurrentWidget(self.edit_widget)

    def save_edit(self):
        """Camada de transação (middleware) para validar invariantes matemáticas da grade antes de persistir uma edição customizada."""
        try:
            updated_game = json.loads(self.text_edit.toPlainText())
            
            # Validador de Estrutura Lexical
            if "categories" not in updated_game or len(updated_game["categories"]) < 2:
                raise ValueError("O jogo precisa de pelo menos 2 categorias.")
            
            # Validador de Restrição Geométrica (Checa a premissa fundamental: A grade tem que ser simétrica, logo todos os sub-itens precisam ter cardinality == K)
            k_items = len(updated_game["categories"][0]["items"])
            for cat in updated_game["categories"]:
                if len(cat["items"]) != k_items:
                    raise ValueError("Todas as categorias devem ter o exato mesmo número de itens.")
            
            # Atualiza o estado da memória Heap caso as validações passem, simulando um Update em BD relacional
            for i, g in enumerate(self.games):
                if g["id"] == self.current_edit_game["id"]:
                    self.games[i] = updated_game
                    break
            self.save_games()
            QMessageBox.information(self, "Sucesso", "Jogo salvo com sucesso!")
            self.refresh_home() # Trigger para forçar reconciliation visual na dashboard
            self.stacked_widget.setCurrentWidget(self.home_widget)
        except json.JSONDecodeError as e:
            QMessageBox.critical(self, "Erro de Formato JSON", f"JSON inválido:\n{e}")
        except Exception as e:
            QMessageBox.critical(self, "Erro de Validação", str(e))

    def delete_current_game(self):
        """Action handler via UI prompt para filtragem restritiva do State Map gerando exclusão de registro."""
        resp = QMessageBox.question(self, "Confirmar Exclusão", 
                                    f"Deseja realmente excluir '{self.current_edit_game['title']}'?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if resp == QMessageBox.StandardButton.Yes:
            self.games = [g for g in self.games if g["id"] != self.current_edit_game["id"]]
            self.save_games()
            self.refresh_home()
            self.stacked_widget.setCurrentWidget(self.home_widget)

    def new_game(self):
        """Gera scaffolding automatizado para um novo Puzzle (Design de Template predefinido) e roteia para View de edição."""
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
        self.show_edit(new_game) # Pipeline automático em fluxo contínuo

    def show_play(self, game):
        """Constrói uma sessão runtime vinculada ao payload JSON do respectivo Game model requisitado."""
        self.play_title.setText(game["title"])
        self.play_desc.setText(game["description"])
        
        # Injeção de dependência do modelo instanciando a Custom Widget nativa e atrelando ao Layout Box
        self.grid_widget = GridWidget(game)
        self.grid_scroll.setWidget(self.grid_widget)
        
        # Garbage Collector preventivo: desmonta widgets filhos instanciados em rodadas passadas
        for i in reversed(range(self.clues_layout.count())): 
            w = self.clues_layout.itemAt(i).widget()
            if w: w.setParent(None)
            
        lbl_dicas = QLabel("Dicas")
        lbl_dicas.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        self.clues_layout.addWidget(lbl_dicas)
        
        # Algoritmo de mapeamento das Dicas (Clues). Constrói um Row Layout estático para cada instrução.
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
            
            # Factor function embutida isolando a variável 'lbl' em seu próprio contexto semântico.
            def make_toggle(l=lbl):
                return lambda state: self.toggle_clue_font(l, state)
                
            cbox.stateChanged.connect(make_toggle()) # Vincula Slot no Signal correspondente no Qt Engine
            
            self.clues_layout.addWidget(clue_widget)
            
        self.clues_layout.addStretch()
        self.stacked_widget.setCurrentWidget(self.play_widget)

    def toggle_clue_font(self, lbl, state):
        """Listener paramétrico (Slot) que atualiza o Style Object (CSS Qt format) e Typography adicionando marcação visual Strikeout."""
        font = lbl.font()
        is_checked = (state == Qt.CheckState.Checked.value)
        font.setStrikeOut(is_checked)
        lbl.setFont(font)
        lbl.setStyleSheet("color: gray;" if is_checked else "color: black;")
        
    def clear_grid_action(self):
        """Encapsulamento seguro para acionar o clearing da matriz gráfica. Protege contra exceptions se grid_widget for nulo."""
        if hasattr(self, 'grid_widget'):
            resp = QMessageBox.question(self, "Confirmar", "Deseja limpar todas as marcações da grade?",
                                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if resp == QMessageBox.StandardButton.Yes:
                self.grid_widget.clear_grid()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LogicPuzzleApp()
    window.show() # Inicia o Event Loop
    sys.exit(app.exec())
