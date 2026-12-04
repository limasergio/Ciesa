"""
JOGO DA VELHA (Tic-Tac-Toe)
Aluno: Sergio Lima

Interface gráfica feita com Tkinter. Usa somente a biblioteca padrão do Python.
Para jogar:  python jogo_da_velha.py

COMO O ARQUIVO ESTÁ ORGANIZADO
  1. Importações
  2. Constantes e variáveis globais
  3. Regras do jogo
  4. Inteligência da máquina (níveis Normal e Difícil)
  5. Arquivo de histórico (.txt) e validação de nomes
  6. Telas (menu, instruções, histórico e configuração)
  7. Partida (cliques, teclado, desenhos e resultado)
  8. Programa principal

CAMINHO DO PROGRAMA
  main -> mostrar_menu -> mostrar_escolha_modo -> mostrar_dados_dupla
  ou mostrar_dados_maquina -> preparar_jogo -> iniciar_partida
  -> proximo_turno -> clicar/teclar ou jogar_maquina -> marcar
  -> encerrar_partida -> salvar_resultado
"""

# ------------------------------------------------------------------
# 1. IMPORTAÇÕES (todas fazem parte da biblioteca padrão)
# ------------------------------------------------------------------

# "os" trabalha com caminhos, pastas e arquivos do sistema
import os
# "random" faz sorteios (usado nas jogadas da máquina)
import random
# "tkinter" cria a interface gráfica; "tk" é o apelido usado no código
import tkinter as tk
# "datetime" informa a data e a hora atuais (usado no histórico)
from datetime import datetime

# ------------------------------------------------------------------
# 2. CONSTANTES E VARIÁVEIS GLOBAIS
#    Nomes em MAIÚSCULAS indicam valores que não mudam durante o jogo.
# ------------------------------------------------------------------

# Caminho completo do arquivo de histórico, na mesma pasta do programa
ARQUIVO_HISTORICO = os.path.join(
    # abspath acha o caminho deste arquivo e dirname pega só a pasta dele
    os.path.dirname(os.path.abspath(__file__)), "historico.txt"
)

# As 8 formas de vencer. O tabuleiro é uma lista com as posições:
#   0 | 1 | 2
#   3 | 4 | 5
#   6 | 7 | 8
# É uma tupla de tuplas porque essas combinações nunca mudam
LINHAS_VITORIA = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # as 3 linhas horizontais
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # as 3 linhas verticais
    (0, 4, 8), (2, 4, 6),              # as 2 diagonais
)

# Tupla com a ordem dos campos em cada linha do arquivo .txt
CAMPOS = ("data", "modo", "jogador_x", "jogador_o", "resultado")

# Dicionário de cores: a chave é o uso e o valor é o código da cor
CORES = {
    "fundo": "#f4f5fb",      # fundo das telas
    "texto": "#1b1f3b",      # texto comum
    "botao": "#dfe3ff",      # fundo dos botões
    "grade": "#1b1f3b",      # linhas do tabuleiro
    "X": "#e4572e",          # símbolo X (laranja)
    "O": "#1f7ae0",          # símbolo O (azul)
    "vitoria": "#17a860",    # risco e mensagem de vitória (verde)
    "erro": "#b3261e",       # mensagens de aviso (vermelho)
}

# Largura e altura de cada casa do tabuleiro, em pixels
TAMANHO_CASA = 120
# Tempo de espera antes de a máquina jogar, em milissegundos
ESPERA_MAQUINA = 500
# Quantidade máxima de caracteres em um nome
TAMANHO_NOME = 15

# Texto exibido na tela de instruções (aspas triplas permitem várias linhas)
INSTRUCOES = """OBJETIVO
Alinhar 3 símbolos iguais na horizontal,
vertical ou diagonal.

REGRAS
• São 2 participantes: um usa X e o outro O.
• O jogador X faz a primeira jogada.
• Os turnos são alternados.
• Em cada turno, marque apenas 1 casa vazia.
• Não é permitido pular a vez, apagar um
  símbolo ou marcar uma casa ocupada.

FIM DA PARTIDA
• Vitória: quem alinhar 3 símbolos primeiro.
• Empate ("deu velha"): as 9 casas cheias
  sem nenhuma linha formada.

COMO JOGAR
Clique na casa ou use as teclas de 1 a 9
(1 = canto superior esquerdo,
 9 = canto inferior direito).

NÍVEIS DA MÁQUINA
• Normal: comete erros e pode ser vencida.
• Difícil: nunca perde."""

# Dicionário que guarda os cálculos já feitos pelo modo Difícil,
# para a máquina não precisar calcular a mesma posição duas vezes
memoria = {}

# Dicionário que guarda a situação atual: janela, tela, tabuleiro,
# de quem é a vez, nomes, placar etc. As funções leem e alteram este valor
estado = {}


# ------------------------------------------------------------------
# 3. REGRAS DO JOGO
# ------------------------------------------------------------------

# Função que cria o tabuleiro de uma nova partida
def criar_tabuleiro():
    """Cria um tabuleiro vazio: uma lista com 9 casas."""
    # Repete o texto vazio 9 vezes; "" significa casa livre
    return [""] * 9


# Função que descobre qual é o símbolo do outro jogador
def oponente(simbolo):
    """Recebe "X" ou "O" e devolve o símbolo do adversário."""
    # Se o símbolo recebido for X...
    if simbolo == "X":
        # ...o adversário é O
        return "O"
    # Caso contrário, o adversário é X
    return "X"


# Função que lista as casas onde ainda é possível jogar
def casas_vazias(tabuleiro):
    """Devolve a lista das posições (0 a 8) que ainda estão livres."""
    # Começa com uma lista vazia
    livres = []
    # Percorre as 9 posições do tabuleiro
    for posicao in range(9):
        # Verifica se a casa está sem símbolo
        if tabuleiro[posicao] == "":
            # Guarda o número da casa livre na lista
            livres.append(posicao)
    # Entrega a lista pronta para quem chamou a função
    return livres


# Função que confere se alguém completou uma linha
def verificar_vencedor(tabuleiro):
    """Devolve (símbolo, linha) se alguém venceu, ou (None, None)."""
    # Testa cada uma das 8 formas de vencer
    for linha in LINHAS_VITORIA:
        # Separa os 3 números da linha em três variáveis
        a, b, c = linha
        # A primeira casa não pode estar vazia e as três devem ser iguais
        if tabuleiro[a] != "" and tabuleiro[a] == tabuleiro[b] == tabuleiro[c]:
            # Devolve o símbolo vencedor e a linha que ele completou
            return tabuleiro[a], linha
    # Nenhuma linha completa: não há vencedor
    return None, None


# ------------------------------------------------------------------
# 4. INTELIGÊNCIA DA MÁQUINA
# ------------------------------------------------------------------

# Função que procura uma jogada que vence imediatamente
def encontrar_jogada_vencedora(tabuleiro, simbolo):
    """Devolve a posição que completa uma linha para o símbolo, ou None."""
    # Experimenta cada casa livre
    for posicao in casas_vazias(tabuleiro):
        # Faz uma cópia para não alterar o tabuleiro verdadeiro
        copia = tabuleiro[:]
        # Coloca o símbolo na cópia, como se fosse uma jogada
        copia[posicao] = simbolo
        # [0] pega só o símbolo vencedor devolvido pela verificação
        if verificar_vencedor(copia)[0] == simbolo:
            # Essa casa dá a vitória
            return posicao
    # Não existe jogada que vença agora
    return None


# Função que escolhe a jogada no nível Normal
def jogada_normal(tabuleiro, simbolo):
    """Nível Normal: vence se puder, às vezes bloqueia, senão sorteia."""
    # Procura uma casa em que a própria máquina vence
    vitoria = encontrar_jogada_vencedora(tabuleiro, simbolo)
    # Se encontrou (a posição 0 é válida, por isso a comparação com None)
    if vitoria is not None:
        # Joga nela e vence
        return vitoria

    # Procura uma casa em que o adversário venceria
    bloqueio = encontrar_jogada_vencedora(tabuleiro, oponente(simbolo))
    # random() sorteia um número de 0 a 1: há 50% de chance de bloquear
    if bloqueio is not None and random.random() < 0.5:
        # Joga na casa do adversário para impedir a vitória dele
        return bloqueio

    # Nos demais casos, escolhe uma casa livre ao acaso
    return random.choice(casas_vazias(tabuleiro))


# Função que dá uma nota para uma posição (usada pelo nível Difícil)
def avaliar(tabuleiro, vez, maquina):
    """
    Algoritmo Minimax: analisa todas as continuações possíveis.

    É uma função recursiva: ela chama a si mesma para imaginar a próxima
    jogada, até a partida imaginada terminar.

    Parâmetros:
      tabuleiro: lista com as 9 casas
      vez:       símbolo de quem vai jogar agora
      maquina:   símbolo usado pela máquina

    Devolve uma tupla (nota, chance):
      nota   > 0: a máquina consegue forçar a vitória
      nota  == 0: o melhor resultado garantido é o empate
      nota   < 0: a máquina perderia
      chance: chance de a máquina vencer se o adversário jogar ao acaso.
              Serve para escolher, entre jogadas seguras, a que mais
              dá oportunidade de o adversário errar.
    """
    # Cria a chave da memória (a lista vira tupla para poder ser chave)
    chave = (tuple(tabuleiro), vez, maquina)
    # Se essa situação já foi calculada antes...
    if chave in memoria:
        # ...devolve a resposta guardada, sem calcular de novo
        return memoria[chave]

    # Descobre se alguém já venceu nesta posição
    vencedor = verificar_vencedor(tabuleiro)[0]
    # Lista as casas que ainda estão livres
    livres = casas_vazias(tabuleiro)

    # Caso 1: a máquina venceu
    if vencedor == maquina:
        # Quanto mais casas sobram, mais rápida foi a vitória (nota maior)
        resultado = (1 + len(livres), 1.0)
    # Caso 2: existe um vencedor e não é a máquina
    elif vencedor is not None:
        # Nota negativa: derrota (quanto mais tarde, menos ruim)
        resultado = (-(1 + len(livres)), 0.0)
    # Caso 3: não há vencedor nem casa livre
    elif not livres:
        # Empate: nota zero e nenhuma chance de vitória
        resultado = (0, 0.0)
    # Caso 4: a partida continua
    else:
        # Lista que receberá a avaliação de cada jogada possível
        opcoes = []
        # Testa todas as casas livres
        for posicao in livres:
            # Faz a jogada de teste
            tabuleiro[posicao] = vez
            # Avalia o que acontece depois, passando a vez ao outro
            opcoes.append(avaliar(tabuleiro, oponente(vez), maquina))
            # Desfaz a jogada para o tabuleiro voltar ao que era
            tabuleiro[posicao] = ""

        # Se quem joga agora é a máquina...
        if vez == maquina:
            # ...ela escolhe a maior tupla: primeiro a nota, depois a chance
            resultado = max(opcoes)
        # Se quem joga agora é o adversário...
        else:
            # ...supõe que ele escolhe a pior nota para a máquina
            pior_nota = min(opcoes)[0]
            # Acumulador para calcular a média das chances
            soma = 0
            # Percorre as avaliações
            for opcao in opcoes:
                # [1] é a chance de vitória daquela opção
                soma += opcao[1]
            # A chance é a média; round evita diferenças mínimas de cálculo
            resultado = (pior_nota, round(soma / len(opcoes), 9))

    # Guarda o resultado na memória para reaproveitar
    memoria[chave] = resultado
    # Devolve a tupla (nota, chance)
    return resultado


# Função que escolhe a jogada no nível Difícil
def jogada_dificil(tabuleiro, simbolo):
    """Nível Difícil: nunca perde e vence sempre que for possível."""
    # Trabalha em uma cópia para não mexer no tabuleiro verdadeiro
    copia = tabuleiro[:]
    # Dicionário no formato: posição -> (nota, chance)
    notas = {}
    # Avalia cada casa livre
    for posicao in casas_vazias(copia):
        # Simula a jogada da máquina
        copia[posicao] = simbolo
        # Calcula o valor dessa jogada, com o adversário jogando em seguida
        notas[posicao] = avaliar(copia, oponente(simbolo), simbolo)
        # Desfaz a simulação
        copia[posicao] = ""

    # Encontra a melhor avaliação entre todas
    melhor = max(notas.values())
    # Lista todas as posições que têm essa melhor avaliação
    melhores = [posicao for posicao in notas if notas[posicao] == melhor]
    # Sorteia entre as melhores, para o jogo não ser sempre igual
    return random.choice(melhores)


# ------------------------------------------------------------------
# 5. ARQUIVO DE HISTÓRICO (.txt) E VALIDAÇÃO
#    Cada partida é uma linha com os campos separados por ";"
# ------------------------------------------------------------------

# Função que grava uma partida no arquivo
def salvar_resultado(registro):
    """
    Acrescenta uma partida ao arquivo.

    Recebe um dicionário com as chaves de CAMPOS.
    Devolve True se gravou e False se der erro.
    """
    # Lista que terá os valores na ordem correta
    valores = []
    # Percorre os nomes dos campos
    for campo in CAMPOS:
        # Pega no dicionário o valor daquele campo
        valores.append(registro[campo])
    # "try" tenta executar; se houver erro de arquivo, o jogo não fecha
    try:
        # Texto colocado antes da nova linha (normalmente nada)
        inicio = ""
        # Se o arquivo existe e não está vazio...
        if (os.path.exists(ARQUIVO_HISTORICO)
                and os.path.getsize(ARQUIVO_HISTORICO) > 0):
            # ...abre para leitura em bytes ("rb")
            with open(ARQUIVO_HISTORICO, "rb") as arquivo:
                # Vai até o último byte do arquivo
                arquivo.seek(-1, os.SEEK_END)
                # Confere se o arquivo NÃO termina com quebra de linha
                if arquivo.read(1) != b"\n":
                    # Então a nova partida precisa começar em outra linha
                    inicio = "\n"
        # Abre no modo "a" (acrescentar), que não apaga o conteúdo anterior;
        # "with" fecha o arquivo sozinho ao terminar
        with open(ARQUIVO_HISTORICO, "a", encoding="utf-8") as arquivo:
            # join une os valores com ";" e "\n" encerra a linha
            arquivo.write(inicio + ";".join(valores) + "\n")
        # Gravação bem-sucedida
        return True
    # OSError cobre falta de permissão, pasta inexistente, disco cheio etc.
    except OSError:
        # Avisa quem chamou que não foi possível gravar
        return False


# Função que lê todas as partidas salvas
def ler_historico():
    """Lê o arquivo e devolve uma lista de dicionários (uma por partida)."""
    # Lista que receberá as partidas
    partidas = []
    # Tenta ler o arquivo
    try:
        # Modo "r" (leitura); utf-8 mantém os acentos
        with open(ARQUIVO_HISTORICO, "r", encoding="utf-8",
                  # "replace" troca caracteres ilegíveis em vez de dar erro
                  errors="replace") as arquivo:
            # Lê a primeira linha
            linha = arquivo.readline()
            # Repete enquanto houver linha; "" significa fim do arquivo.
            # while é usado porque não se sabe quantas linhas existem
            while linha != "":
                # strip remove o "Enter" e split separa os campos pelo ";"
                valores = linha.strip().split(";")
                # Só aceita linhas completas e com resultado X, O ou E
                if len(valores) == len(CAMPOS) and valores[4] in ("X", "O", "E"):
                    # zip junta nomes e valores; dict cria o dicionário
                    partidas.append(dict(zip(CAMPOS, valores)))
                # Lê a próxima linha (sem isso o laço nunca terminaria)
                linha = arquivo.readline()
    # Acontece, por exemplo, quando o arquivo ainda não existe
    except OSError:
        # "pass" não faz nada: a lista continua como está
        pass
    # Devolve as partidas lidas
    return partidas


# Função que monta o placar geral
def calcular_pontuacao(partidas):
    """Soma vitórias, empates e derrotas de cada jogador."""
    # Dicionário no formato: nome -> dicionário de pontos
    placar = {}
    # Analisa partida por partida
    for partida in partidas:
        # Repete para o jogador X e depois para o jogador O
        for simbolo, campo in (("X", "jogador_x"), ("O", "jogador_o")):
            # Nome do jogador que usou esse símbolo
            nome = partida[campo]
            # Se é a primeira vez que o nome aparece...
            if nome not in placar:
                # ...cria os contadores dele zerados
                placar[nome] = {"vitorias": 0, "empates": 0, "derrotas": 0}

            # "E" indica empate
            if partida["resultado"] == "E":
                # Soma um empate
                placar[nome]["empates"] += 1
            # O resultado é igual ao símbolo dele: ele venceu
            elif partida["resultado"] == simbolo:
                # Soma uma vitória
                placar[nome]["vitorias"] += 1
            # Qualquer outro caso: o adversário venceu
            else:
                # Soma uma derrota
                placar[nome]["derrotas"] += 1
    # Devolve o placar completo
    return placar


# Função que confere se o nome digitado é aceitável
def validar_nome(nome):
    """Devolve a mensagem de erro do nome, ou "" se o nome for válido."""
    # Nome em branco
    if nome == "":
        # Pede o preenchimento
        return "Digite o nome do jogador."
    # len conta os caracteres do nome
    if len(nome) > TAMANHO_NOME:
        # f-string: o valor entre chaves é inserido no texto
        return f"O nome deve ter no máximo {TAMANHO_NOME} letras."
    # ";" separa os campos do arquivo; isprintable recusa caracteres invisíveis
    if ";" in nome or not nome.isprintable():
        # Explica o problema
        return "O nome não pode ter ';' nem caracteres especiais."
    # lower converte para minúsculas antes de comparar o começo do nome
    if nome.lower().startswith(("máquina", "maquina")):
        # Evita confundir uma pessoa com o computador no placar
        return "Esse nome é reservado para o computador."
    # Texto vazio significa que não há erro
    return ""


# ------------------------------------------------------------------
# 6. TELAS (interface gráfica)
#    Há uma única janela: a cada tela, o conteúdo anterior é apagado.
# ------------------------------------------------------------------

# Função usada no início de toda tela
def limpar_tela():
    """Apaga a tela atual e cria um quadro novo para a próxima."""
    # Recupera a janela principal guardada no estado
    janela = estado["janela"]
    # Se há uma jogada da máquina agendada (get não dá erro se faltar a chave)
    if estado.get("agendamento") is not None:
        # Cancela o agendamento, para ela não jogar em outra tela
        janela.after_cancel(estado["agendamento"])
        # Registra que não há mais nada agendado
        estado["agendamento"] = None
    # Desliga o teclado do jogo; só a tela da partida usa as teclas
    janela.unbind("<Key>")
    # Se já existe um quadro de uma tela anterior...
    if estado.get("quadro") is not None:
        # ...destrói o quadro e tudo que está dentro dele
        estado["quadro"].destroy()
    # Cria um novo quadro (Frame), que é um recipiente de componentes
    estado["quadro"] = tk.Frame(janela, bg=CORES["fundo"])
    # pack posiciona o quadro, ocupando o espaço, com margens de 20 e 15
    estado["quadro"].pack(expand=True, fill="both", padx=20, pady=15)
    # Devolve o quadro para a tela colocar seus componentes
    return estado["quadro"]


# Função auxiliar para não repetir o código de criação de textos
def criar_texto(quadro, texto, tamanho=12, cor="texto", espaco=5):
    """
    Cria e posiciona um texto na tela.

    tamanho, cor e espaco têm valores padrão e podem ser omitidos.
    """
    # Label é um texto fixo; bg é a cor do fundo e fg a cor da letra
    rotulo = tk.Label(quadro, text=texto, bg=CORES["fundo"], fg=CORES[cor],
                      # Fonte e tamanho; wraplength quebra a linha em 400 pixels
                      font=("Segoe UI", tamanho), wraplength=400)
    # Coloca o texto abaixo do anterior; pady é o espaço vertical
    rotulo.pack(pady=espaco)
    # Devolve o componente para o texto poder ser alterado depois
    return rotulo


# Função auxiliar para criar botões com o mesmo visual
def criar_botao(quadro, texto, comando):
    """Cria e posiciona um botão que executa "comando" quando clicado."""
    # command recebe a função sem parênteses; width é a largura em caracteres
    botao = tk.Button(quadro, text=texto, command=comando, width=22,
                      # Cores do fundo e da letra
                      bg=CORES["botao"], fg=CORES["texto"],
                      # Letra em negrito e cursor em forma de mão
                      font=("Segoe UI", 12, "bold"), cursor="hand2")
    # pady é o espaço externo; ipady aumenta a altura interna
    botao.pack(pady=6, ipady=3)
    # Devolve o botão criado
    return botao


# Função que desenha o menu inicial
def mostrar_menu():
    """Menu inicial: iniciar, instruções, histórico e sair."""
    # Apaga a tela anterior e recebe um quadro novo
    quadro = limpar_tela()
    # Título do jogo em letra grande
    criar_texto(quadro, "JOGO DA VELHA", 28, espaco=30)
    # Enfeite com símbolos, usando a cor definida para o "O"
    criar_texto(quadro, "X  O  X", 22, "O", espaco=10)
    # Tupla de pares (texto do botão, função que ele chama)
    opcoes = (
        ("Iniciar jogo", mostrar_escolha_modo),
        ("Instruções", mostrar_instrucoes),
        ("Histórico e placar", mostrar_historico),
        # destroy fecha a janela e encerra o programa
        ("Sair", estado["janela"].destroy),
    )
    # Percorre os pares
    for texto, comando in opcoes:
        # Cria um botão para cada opção
        criar_botao(quadro, texto, comando)
    # Assinatura no rodapé
    criar_texto(quadro, "Desenvolvido por Sergio Lima", 10, espaco=25)


# Função que mostra as regras
def mostrar_instrucoes():
    """Tela com as regras do jogo."""
    # Prepara a tela
    quadro = limpar_tela()
    # Título
    criar_texto(quadro, "Instruções", 20)
    # Text é uma caixa de várias linhas: width em caracteres, height em linhas;
    # wrap="word" quebra o texto sem cortar palavras
    caixa = tk.Text(quadro, width=46, height=29, wrap="word",
                    # Fonte, cor da letra e fundo branco
                    font=("Segoe UI", 10), fg=CORES["texto"], bg="white")
    # Insere as instruções a partir da linha 1, coluna 0
    caixa.insert("1.0", INSTRUCOES)
    # Desativa a edição: o jogador só pode ler
    caixa.config(state="disabled")
    # Posiciona a caixa na tela
    caixa.pack(pady=5)
    # Botão de retorno
    criar_botao(quadro, "Voltar ao menu", mostrar_menu)


# Função que mostra o placar e as partidas salvas
def mostrar_historico():
    """Mostra o placar geral e as partidas salvas no arquivo."""
    # Prepara a tela
    quadro = limpar_tela()
    # Título
    criar_texto(quadro, "Histórico e placar", 20)

    # Lê as partidas gravadas no arquivo
    partidas = ler_historico()
    # Lista com os textos que serão exibidos
    linhas = []
    # Lista vazia: ainda não há partidas
    if not partidas:
        # Mensagem informativa
        linhas.append("Nenhuma partida registrada ainda.")
    # Há pelo menos uma partida
    else:
        # Título do placar
        linhas.append("PLACAR GERAL")
        # Legenda das letras
        linhas.append("(V = vitórias, E = empates, D = derrotas)")
        # items entrega cada nome junto com seus pontos
        for nome, pontos in calcular_pontuacao(partidas).items():
            # Monta a linha do placar daquele jogador
            linhas.append(f"{nome}:  V {pontos['vitorias']}   "
                          f"E {pontos['empates']}   D {pontos['derrotas']}")
        # Linha em branco para separar
        linhas.append("")
        # Título da lista de partidas
        linhas.append("PARTIDAS (mais recentes primeiro)")
        # reversed percorre da última partida para a primeira
        for partida in reversed(partidas):
            # Partida empatada
            if partida["resultado"] == "E":
                # Texto do resultado
                final = "Empate"
            # Quem usava X venceu
            elif partida["resultado"] == "X":
                # Mostra o nome do jogador X
                final = f"Venceu {partida['jogador_x']}"
            # Quem usava O venceu
            else:
                # Mostra o nome do jogador O
                final = f"Venceu {partida['jogador_o']}"
            # Primeira linha: data e modo de jogo
            linhas.append(f"{partida['data']}  -  {partida['modo']}")
            # Segunda linha: quem jogou
            linhas.append(f"   {partida['jogador_x']} (X) x "
                          f"{partida['jogador_o']} (O)")
            # Terceira linha: quem venceu
            linhas.append(f"   Resultado: {final}")

    # Quadro interno para colocar a lista ao lado da barra de rolagem
    area = tk.Frame(quadro, bg=CORES["fundo"])
    # Posiciona o quadro interno
    area.pack(pady=5)
    # Cria a barra de rolagem
    barra = tk.Scrollbar(area)
    # Encosta a barra à direita, preenchendo a altura
    barra.pack(side="right", fill="y")
    # Listbox é uma lista de linhas: 52 caracteres de largura e 20 linhas
    lista = tk.Listbox(area, width=52, height=20, font=("Segoe UI", 10),
                       # A lista informa à barra a posição da rolagem
                       yscrollcommand=barra.set)
    # Percorre os textos preparados
    for linha in linhas:
        # "end" acrescenta no final da lista
        lista.insert("end", linha)
    # Coloca a lista à esquerda da barra
    lista.pack(side="left")
    # Mover a barra faz a lista rolar
    barra.config(command=lista.yview)
    # Botão de retorno
    criar_botao(quadro, "Voltar ao menu", mostrar_menu)


# Função da pergunta sobre o adversário
def mostrar_escolha_modo():
    """Pergunta se o jogador quer enfrentar outra pessoa ou a máquina."""
    # Prepara a tela
    quadro = limpar_tela()
    # Pergunta principal
    criar_texto(quadro, "Contra quem você quer jogar?", 18, espaco=40)
    # Leva à tela dos dois nomes
    criar_botao(quadro, "Outro jogador", mostrar_dados_dupla)
    # Leva à tela de configuração contra o computador
    criar_botao(quadro, "A máquina", mostrar_dados_maquina)
    # Retorna ao início
    criar_botao(quadro, "Voltar ao menu", mostrar_menu)


# Função auxiliar para os campos de nome
def criar_campo_nome(quadro, titulo, valor_inicial):
    """Cria um título e uma caixa para digitar o nome."""
    # Texto acima do campo
    criar_texto(quadro, titulo, 12)
    # Entry é uma caixa de texto de uma linha, com o texto centralizado
    campo = tk.Entry(quadro, font=("Segoe UI", 13), width=22, justify="center")
    # Preenche com um nome sugerido, a partir da posição 0
    campo.insert(0, valor_inicial)
    # Posiciona o campo
    campo.pack(pady=3)
    # Devolve o campo para o nome ser lido depois
    return campo


# Função da tela para duas pessoas
def mostrar_dados_dupla():
    """Pede os nomes dos dois jogadores."""
    # Prepara a tela
    quadro = limpar_tela()
    # Título
    criar_texto(quadro, "Dois jogadores", 20, espaco=25)
    # Campo do jogador X, que sempre começa
    campo_x = criar_campo_nome(quadro, "Jogador X (começa):", "Jogador 1")
    # Campo do jogador O
    campo_o = criar_campo_nome(quadro, "Jogador O:", "Jogador 2")
    # Texto vazio, reservado para mensagens de erro em vermelho
    aviso = criar_texto(quadro, "", 11, "erro")

    # Função interna: tem acesso aos campos criados acima
    def confirmar():
        """Valida os dois nomes e começa o jogo."""
        # get lê o texto digitado e strip tira espaços das pontas
        nome_x = campo_x.get().strip()
        # O mesmo para o jogador O
        nome_o = campo_o.get().strip()
        # "or" fica com o primeiro erro encontrado (texto não vazio)
        erro = validar_nome(nome_x) or validar_nome(nome_o)
        # Sem erro até aqui, confere se os nomes são iguais
        if not erro and nome_x.lower() == nome_o.lower():
            # Define a mensagem de nomes repetidos
            erro = "Os jogadores precisam ter nomes diferentes."
        # Se existe alguma mensagem de erro...
        if erro:
            # ...mostra na tela e não começa
            aviso.config(text=erro)
        # Tudo certo
        else:
            # Os dois None indicam: sem máquina e sem nível
            preparar_jogo({"X": nome_x, "O": nome_o}, "2 jogadores", None, None)

    # Botão que chama a validação
    criar_botao(quadro, "Começar", confirmar)
    # Botão para voltar à pergunta anterior
    criar_botao(quadro, "Voltar", mostrar_escolha_modo)


# Função auxiliar para opções em que só uma pode ser marcada
def criar_opcoes(quadro, titulo, variavel, opcoes):
    """Cria um grupo de botões de escolha única."""
    # Título do grupo
    criar_texto(quadro, titulo, 12)
    # Cada opção é um par (texto mostrado, valor guardado)
    for texto, valor in opcoes:
        # Radiobuttons com a mesma variável formam um grupo
        tk.Radiobutton(quadro, text=texto, value=valor, variable=variavel,
                       # Cores do fundo e da letra
                       bg=CORES["fundo"], fg=CORES["texto"],
                       # Fonte; pack posiciona o botão logo em seguida
                       font=("Segoe UI", 11)).pack()


# Função da tela de configuração contra o computador
def mostrar_dados_maquina():
    """Pede nome, nível e símbolo para jogar contra a máquina."""
    # Prepara a tela
    quadro = limpar_tela()
    # Título
    criar_texto(quadro, "Contra a máquina", 20, espaco=15)
    # Campo do nome da pessoa
    campo = criar_campo_nome(quadro, "Seu nome:", "Jogador 1")

    # StringVar guarda o texto da opção marcada (começa em Normal)
    nivel = tk.StringVar(value="Normal")
    # Grupo de escolha do nível
    criar_opcoes(quadro, "Nível:", nivel,
                 (("Normal", "Normal"), ("Difícil", "Difícil")))
    # Símbolo da pessoa (começa em X)
    simbolo = tk.StringVar(value="X")
    # Grupo de escolha do símbolo
    criar_opcoes(quadro, "Seu símbolo:", simbolo,
                 (("X  (você começa)", "X"), ("O  (a máquina começa)", "O")))
    # Espaço para a mensagem de erro
    aviso = criar_texto(quadro, "", 11, "erro")

    # Função interna chamada pelo botão "Começar"
    def confirmar():
        """Valida o nome, define quem é quem e começa o jogo."""
        # Lê o nome sem espaços nas pontas
        nome = campo.get().strip()
        # Valida o nome
        erro = validar_nome(nome)
        # Se há erro...
        if erro:
            # ...mostra a mensagem
            aviso.config(text=erro)
            # "return" encerra a função sem começar o jogo
            return
        # A máquina fica com o símbolo que a pessoa não escolheu
        maquina = oponente(simbolo.get())
        # Dicionário no formato: símbolo -> nome
        nomes = {simbolo.get(): nome, maquina: f"Máquina ({nivel.get()})"}
        # Inicia com o modo, o símbolo da máquina e o nível escolhidos
        preparar_jogo(nomes, f"Máquina {nivel.get()}", maquina, nivel.get())

    # Botão para começar
    criar_botao(quadro, "Começar", confirmar)
    # Botão para voltar
    criar_botao(quadro, "Voltar", mostrar_escolha_modo)


# Função que registra as escolhas feitas
def preparar_jogo(nomes, modo, maquina, nivel):
    """Guarda a configuração escolhida e inicia a primeira partida."""
    # Nomes de quem usa X e O
    estado["nomes"] = nomes
    # Descrição do modo de jogo
    estado["modo"] = modo
    # Símbolo da máquina: "X", "O" ou None (duas pessoas)
    estado["maquina"] = maquina
    # Nível: "Normal", "Difícil" ou None
    estado["nivel"] = nivel
    # Zera o placar desta disputa: vitórias de X, de O e empates (E)
    estado["placar"] = {"X": 0, "O": 0, "E": 0}
    # Monta o tabuleiro
    iniciar_partida()


# ------------------------------------------------------------------
# 7. PARTIDA
# ------------------------------------------------------------------

# Função que começa (ou recomeça) uma partida
def iniciar_partida():
    """Monta o tabuleiro e começa uma nova partida."""
    # Prepara a tela
    quadro = limpar_tela()
    # Tabuleiro novo, com as 9 casas vazias
    estado["tabuleiro"] = criar_tabuleiro()
    # Pela regra, o X sempre começa
    estado["vez"] = "X"
    # Indica que a partida está em andamento
    estado["encerrada"] = False

    # Mostra o modo de jogo no topo
    criar_texto(quadro, estado["modo"], 11)
    # Texto que informa a vez ou o resultado
    estado["status"] = criar_texto(quadro, "", 16)

    # Lado total do tabuleiro: 3 casas
    lado = TAMANHO_CASA * 3
    # Canvas é uma área de desenho
    tela = tk.Canvas(quadro, width=lado, height=lado, bg="white",
                     # Sem borda de destaque e com cursor em forma de mão
                     highlightthickness=0, cursor="hand2")
    # Posiciona a área de desenho
    tela.pack(pady=5)
    # Desenha a grade: 2 linhas verticais e 2 horizontais
    for i in (1, 2):
        # Distância da linha até a borda
        p = i * TAMANHO_CASA
        # Linha vertical: os números são x inicial, y inicial, x final, y final
        tela.create_line(p, 10, p, lado - 10, width=5, fill=CORES["grade"])
        # Linha horizontal
        tela.create_line(10, p, lado - 10, p, width=5, fill=CORES["grade"])
    # Liga o botão esquerdo do mouse à função clicar
    tela.bind("<Button-1>", clicar)
    # Guarda a área de desenho para usar em outras funções
    estado["tela"] = tela
    # Liga as teclas do teclado à função teclar
    estado["janela"].bind("<Key>", teclar)

    # Espaço para avisos de jogada inválida
    estado["aviso"] = criar_texto(quadro, "", 11, "erro", espaco=2)
    # Espaço para o placar
    estado["rotulo_placar"] = criar_texto(quadro, "", 11, espaco=2)
    # Escreve o placar atual
    atualizar_placar()
    # Recomeça mantendo os mesmos jogadores
    criar_botao(quadro, "Jogar novamente", iniciar_partida)
    # Abandona a disputa e volta ao início
    criar_botao(quadro, "Voltar ao menu", mostrar_menu)

    # Inicia o primeiro turno
    proximo_turno()


# Função que atualiza o texto do placar
def atualizar_placar():
    """Mostra o placar da disputa atual."""
    # Atalho para os nomes
    nomes = estado["nomes"]
    # Atalho para o placar
    placar = estado["placar"]
    # config altera um componente já criado
    estado["rotulo_placar"].config(
        # As três f-strings são unidas em um único texto
        text=f"{nomes['X']} (X): {placar['X']}    "
             f"Empates: {placar['E']}    "
             f"{nomes['O']} (O): {placar['O']}")


# Função que controla a alternância dos turnos
def proximo_turno():
    """Informa de quem é a vez e chama a máquina quando for a vez dela."""
    # Símbolo de quem joga agora
    vez = estado["vez"]
    # Atualiza a mensagem no topo
    estado["status"].config(
        # Nome e símbolo do jogador, na cor do símbolo
        text=f"Vez de {estado['nomes'][vez]} ({vez})", fg=CORES[vez])
    # Se for a vez do computador...
    if vez == estado["maquina"]:
        # ...after agenda a jogada sem travar a janela
        estado["agendamento"] = estado["janela"].after(
            # Tempo de espera e função a ser chamada
            ESPERA_MAQUINA, jogar_maquina)


# Função chamada quando o jogador clica no tabuleiro
def clicar(evento):
    """Converte o clique do mouse em uma posição de 0 a 8."""
    # "//" é divisão inteira: x do clique dividido pelo tamanho da casa
    coluna = evento.x // TAMANHO_CASA
    # O mesmo para a posição vertical
    linha = evento.y // TAMANHO_CASA
    # Aceita apenas cliques dentro da grade (índices 0, 1 e 2)
    if 0 <= coluna <= 2 and 0 <= linha <= 2:
        # Converte linha e coluna no índice da lista
        tentar_jogada(linha * 3 + coluna)


# Função chamada quando uma tecla é pressionada
def teclar(evento):
    """Permite jogar com as teclas de 1 a 9."""
    # Teclas sem caractere (Shift, Ctrl, setas) vêm com texto vazio
    if evento.char == "":
        # São ignoradas
        return
    # Verifica se é um dígito de 1 a 9
    if evento.char in tuple("123456789"):
        # Subtrai 1 porque a lista começa na posição 0
        tentar_jogada(int(evento.char) - 1)
    # Qualquer outra tecla
    else:
        # Mostra o aviso, sem interromper o jogo
        estado["aviso"].config(text="Tecla inválida. Use os números de 1 a 9.")


# Função que protege as regras antes de aceitar uma jogada
def tentar_jogada(posicao):
    """Valida a jogada de uma pessoa antes de marcar."""
    # Regra 1: não se joga depois do fim
    if estado["encerrada"]:
        # Orienta o jogador
        estado["aviso"].config(
            text='A partida terminou. Clique em "Jogar novamente".')
    # Regra 2: a pessoa não pode jogar na vez da máquina
    elif estado["vez"] == estado["maquina"]:
        # Pede para aguardar
        estado["aviso"].config(text="Aguarde: é a vez da máquina.")
    # Regra 3: não se pode marcar uma casa ocupada
    elif estado["tabuleiro"][posicao] != "":
        # A vez continua com o mesmo jogador
        estado["aviso"].config(text="Casa ocupada! Escolha uma casa vazia.")
    # Jogada válida
    else:
        # Faz a marcação
        marcar(posicao)


# Função que executa a vez do computador
def jogar_maquina():
    """A máquina escolhe a jogada de acordo com o nível."""
    # O agendamento já foi executado
    estado["agendamento"] = None
    # Nível Difícil
    if estado["nivel"] == "Difícil":
        # Usa o algoritmo Minimax
        posicao = jogada_dificil(estado["tabuleiro"], estado["maquina"])
    # Nível Normal
    else:
        # Usa a estratégia simples, que comete erros
        posicao = jogada_normal(estado["tabuleiro"], estado["maquina"])
    # Marca a casa escolhida
    marcar(posicao)


# Função que desenha a jogada
def desenhar_simbolo(posicao, simbolo):
    """Desenha o X ou o O dentro da casa."""
    # divmod devolve o quociente (linha) e o resto (coluna) da divisão por 3
    linha, coluna = divmod(posicao, 3)
    # Distância entre o desenho e as bordas da casa
    margem = 28
    # x do lado esquerdo do desenho
    x1 = coluna * TAMANHO_CASA + margem
    # y do topo do desenho
    y1 = linha * TAMANHO_CASA + margem
    # x do lado direito do desenho
    x2 = (coluna + 1) * TAMANHO_CASA - margem
    # y da base do desenho
    y2 = (linha + 1) * TAMANHO_CASA - margem
    # Área de desenho do tabuleiro
    tela = estado["tela"]
    # O X é formado por duas diagonais
    if simbolo == "X":
        # Diagonal que desce da esquerda para a direita
        tela.create_line(x1, y1, x2, y2, width=10, fill=CORES["X"],
                         # Pontas arredondadas
                         capstyle="round")
        # Diagonal que sobe da esquerda para a direita
        tela.create_line(x1, y2, x2, y1, width=10, fill=CORES["X"],
                         # Pontas arredondadas
                         capstyle="round")
    # Caso o símbolo seja O
    else:
        # create_oval desenha um círculo dentro do quadrado informado
        tela.create_oval(x1, y1, x2, y2, width=10, outline=CORES["O"])


# Função que destaca a linha vencedora
def riscar_vitoria(linha_vencedora):
    """Traça um risco sobre os 3 símbolos vencedores."""
    # Lista de coordenadas do risco
    pontos = []
    # Usa apenas a primeira e a última casa da linha
    for posicao in (linha_vencedora[0], linha_vencedora[2]):
        # Converte a posição em linha e coluna
        linha, coluna = divmod(posicao, 3)
        # x do centro da casa
        pontos.append(coluna * TAMANHO_CASA + TAMANHO_CASA // 2)
        # y do centro da casa
        pontos.append(linha * TAMANHO_CASA + TAMANHO_CASA // 2)
    # "*" separa a lista em 4 argumentos: x1, y1, x2, y2
    estado["tela"].create_line(*pontos, width=12, fill=CORES["vitoria"],
                               # Pontas arredondadas
                               capstyle="round")


# Função que aplica uma jogada (de pessoa ou da máquina)
def marcar(posicao):
    """Marca a casa, verifica o fim da partida e passa a vez."""
    # Símbolo de quem está jogando
    simbolo = estado["vez"]
    # Registra a jogada na lista do tabuleiro
    estado["tabuleiro"][posicao] = simbolo
    # Apaga avisos anteriores
    estado["aviso"].config(text="")
    # Desenha o símbolo na tela
    desenhar_simbolo(posicao, simbolo)

    # Confere se essa jogada formou uma linha
    vencedor, linha = verificar_vencedor(estado["tabuleiro"])
    # Há um vencedor
    if vencedor is not None:
        # Risca a linha vencedora
        riscar_vitoria(linha)
        # Encerra com a vitória dele
        encerrar_partida(vencedor)
    # Sem vencedor e sem casas livres
    elif not casas_vazias(estado["tabuleiro"]):
        # "E" representa empate
        encerrar_partida("E")
    # A partida continua
    else:
        # Passa a vez para o adversário
        estado["vez"] = oponente(simbolo)
        # Inicia o próximo turno
        proximo_turno()


# Função que finaliza a partida
def encerrar_partida(resultado):
    """
    Mostra o resultado, atualiza o placar e grava no arquivo.

    resultado pode ser "X", "O" ou "E" (empate).
    """
    # Impede novas jogadas
    estado["encerrada"] = True
    # Soma 1 no contador do resultado
    estado["placar"][resultado] += 1
    # Mostra o placar atualizado
    atualizar_placar()

    # Se deu empate
    if resultado == "E":
        # Mensagem de "deu velha"
        estado["status"].config(text="Empate: deu velha!", fg=CORES["texto"])
    # Se alguém venceu
    else:
        # Altera a mensagem do topo
        estado["status"].config(
            # Nome do vencedor em verde
            text=f"{estado['nomes'][resultado]} venceu!", fg=CORES["vitoria"])

    # Dicionário com os dados que serão salvos
    registro = {
        # strftime formata como dia/mês/ano hora:minuto
        "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
        # Modo de jogo
        "modo": estado["modo"],
        # Nome de quem usou X
        "jogador_x": estado["nomes"]["X"],
        # Nome de quem usou O
        "jogador_o": estado["nomes"]["O"],
        # "X", "O" ou "E"
        "resultado": resultado,
    }
    # Tenta gravar; a função devolve False se falhar
    if not salvar_resultado(registro):
        # Informa o problema sem fechar o jogo
        estado["aviso"].config(text="Não foi possível salvar o histórico.")


# ------------------------------------------------------------------
# 8. PROGRAMA PRINCIPAL
# ------------------------------------------------------------------

# Função de entrada do programa
def main():
    """Cria a janela e abre o menu inicial."""
    # Cria a janela principal do Tkinter
    janela = tk.Tk()
    # Texto da barra de título
    janela.title("Jogo da Velha - Sergio Lima")
    # Cor de fundo da janela
    janela.configure(bg=CORES["fundo"])
    # Tamanho mínimo: 460 pixels de largura por 680 de altura
    janela.minsize(460, 680)
    # Guarda a janela para as outras funções usarem
    estado["janela"] = janela
    # Abre o menu inicial
    mostrar_menu()
    # Mantém a janela aberta, esperando cliques e teclas
    janela.mainloop()


# Só executa main se este arquivo for aberto diretamente;
# se ele for importado por outro arquivo, o jogo não inicia sozinho
if __name__ == "__main__":
    # Inicia o jogo
    main()
