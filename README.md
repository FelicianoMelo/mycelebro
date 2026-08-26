# Desafios de Lógica - Geniol ☕🧩

Um aplicativo de desktop feito em Python (usando **PyQt6**) para jogar e criar quebra-cabeças lógicos em grade — conhecidos como "Problemas de Lógica" (estilo Charada de Einstein). O projeto já vem com o clássico desafio **"Café da Tarde"** (inspirado no site [Geniol](https://www.geniol.com.br/logica/desafios/)) integrado como exemplo principal.

## 🚀 Funcionalidades

- **Grade Interativa**: Uma grade de lógica desenhada dinamicamente (com suporte a qualquer número de categorias de tamanho igual).
- **Ações de Jogo Ágeis**:
  - Clique com o **botão esquerdo** para alternar o estado do quadro: Vazio ➔ **X** (Falso) ➔ **O** (Verdadeiro).
  - Clique com o **botão direito** para marcar **X** rapidamente.
- **Preenchimento Automático**: Ao confirmar uma dedução marcando um círculo verde (**O**), o aplicativo automaticamente preenche o resto da linha e da coluna daquele quadrante com **X** para agilizar a sua resolução.
- **Lista de Dicas (Clues)**: Dicas do desafio interativas. Clique na caixa de seleção para riscar a dica, sinalizando que você já extraiu as informações necessárias dela.
- **Criador de Jogos Embutido**: Inclui um editor JSON integrado no aplicativo. Você pode criar, modificar e salvar os seus próprios quebra-cabeças direto da interface. O estado é salvo num arquivo local (`jogos_logica.json`).

## 🛠️ Requisitos e Instalação

Certifique-se de que você possui o **Python 3** instalado em sua máquina.

1. **Clone o repositório** (ou baixe os arquivos para sua máquina):
   ```bash
   git clone https://github.com/seu-usuario/desafios-logica-pyqt.git
   cd desafios-logica-pyqt
   ```

2. **Instale as dependências**:
   O único requisito externo é a biblioteca `PyQt6` para a interface gráfica.
   ```bash
   pip install PyQt6
   ```

3. **Execute o jogo**:
   ```bash
   python3 logica_geniol.py
   ```

## 🎮 Como Jogar

Na tela inicial, você verá os jogos disponíveis. Clique em **"Jogar"** no "Café da Tarde" ou no seu próprio jogo.
Leia as dicas na lateral direita e comece a cruzar os dados na grade:
- Se a dica diz que _"O cliente que comprou um espresso gastou R$ 10"_, vá até o cruzamento entre "Espresso" e "R$ 10" e marque um **O** (verde). O jogo automaticamente impedirá que outros cafés custem R$ 10 preenchendo as arestas com **X**.
- Se a dica diz que _"Lucas não gastou R$ 20"_, vá até o cruzamento entre "Lucas" e "R$ 20" e marque um **X** (vermelho).

## 📝 Como Criar Novos Jogos

1. Na tela inicial do app, clique em **"Criar Novo Jogo"**.
2. Você será redirecionado para o Editor, contendo um modelo (template) em formato JSON.
3. Modifique as `categories`.
   - **Regra de Ouro**: Você pode ter quantas categorias quiser, mas **todas** as categorias devem conter a **exata mesma quantidade de itens**.
4. Modifique as dicas (`clues`) em formato de lista (textos separados por vírgula).
5. Clique em **Salvar**. Seu jogo aparecerá imediatamente na tela inicial, pronto para ser jogado.

## 📁 Estrutura de Arquivos

* `logica_geniol.py` — Código fonte principal do aplicativo, incluindo a renderização Qt6 e lógica do tabuleiro.
* `jogos_logica.json` — Arquivo de banco de dados local auto-gerado que armazena os jogos criados/editados.

## 🤝 Contribuição

Contribuições são muito bem-vindas! Se você tiver ideias para melhorias ou encontrar bugs (como por exemplo adicionar verificação automática de vitória!), sinta-se à vontade para abrir uma _issue_ ou enviar um _pull request_.

## Licença
Este projeto é distribuído sob a licença MIT. Sinta-se à vontade para modificá-lo e compartilhá-lo!
