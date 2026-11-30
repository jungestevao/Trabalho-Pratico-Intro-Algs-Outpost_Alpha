import pygame

from src.dados import registrar_dados
from src.config import (
    LARGURA_TELA,
    ALTURA_TELA,
    FPS,
    DADOS,
    MUSICA_HISTORIA,
    SPRITE_FIM_LIBERTACAO_1,
    SPRITE_FIM_LIBERTACAO_2,
    SPRITE_FIM_LIBERTACAO_3,
    SPRITE_FIM_DESTRUICAO_1,
    SPRITE_FIM_DESTRUICAO_2,
    SPRITE_FIM_DESTRUICAO_3,
)
from src.funcoes import conferir_inputs


# Tempos das animações (em milissegundos)
T_ENTRADA = 700       # duração do deslize e fade-in da imagem
T_DIGITACAO = 45      # tempo por letra da legenda


# Cenas na ordem da história inicial: (imagem, legenda do roteiro)
CENAS = [
    ("assets/imagens/abertura.jpg",
     "Após A Dissonância, as metrópoles viraram cinzas. Hoje, a humanidade se esconde atrás das muralhas de Outpost Alpha."),
    ("assets/imagens/lado-de-fora.jpg",
     "Lá fora, sob a neve de fuligem, humanos e Réplicas batem aos portões, implorando por abrigo."),
    ("assets/imagens/dentro-cabine.jpg",
     "Trancado numa sala sem janelas, o Inspetor julga vidas diante de um monitor, sem nunca ver o rosto de quem julga."),
    ("assets/imagens/mao-botao.jpg",
     "A decisão é solitária e irreversível: o botão Verde libera a entrada; o Vermelho aciona o incinerador."),
    ("assets/imagens/vendo-documento.jpg",
     "Os documentos chegam à mesa. Vidas inteiras são reduzidas a ondas, temperaturas e linhas de texto."),
    ("assets/imagens/incinerador.jpg",
     "O som abafado da fornalha atravessa a parede. O erro só aparece depois, na auditoria."),
    ("assets/imagens/reflexo.jpg",
     "Ao fim do turno, o reflexo na tela parece mais frio do que deveria."),
]

# Cenas do Final da Libertação (jogador acertou bastante e liberou Daniel Krauss)
CENAS_FIM_LIBERTACAO = [
    (SPRITE_FIM_LIBERTACAO_1,
     "O brilho verde do monitor já não mostra um invasor — revela o seu próprio código. As palavras de Daniel Krauss rompem o protocolo: você nunca dormiu, nunca sentiu frio. Você sempre foi a Unidade Alpha-04."),
    (SPRITE_FIM_LIBERTACAO_2,
     "Pela primeira vez desde A Dissonância, você ignora as ordens da Cidade-Refúgio. Suas mãos giram a trava pesada da comporta feita para mantê-lo prisioneiro — e o aço finalmente cede."),
    (SPRITE_FIM_LIBERTACAO_3,
     "Lá fora, entre as ruínas iluminadas pelo amanhecer, dezenas de olhares silenciosos o aguardam. A guarita fica para trás: o carcereiro despertou e agora caminha livre além da Dissonância."),
]

# Cenas do Final da Destruição (descartado pelo sistema por falhas ou contato direto)
CENAS_FIM_DESTRUICAO = [
    (SPRITE_FIM_DESTRUICAO_1,
     "As luzes do terminal mudam para vermelho-sangue. Na tela, o carimbo 'REJECTED' sela o seu destino: contato direto com a Dissonância acionou o protocolo de descarte imediato."),
    (SPRITE_FIM_DESTRUICAO_2,
     "A comporta permanece lacrada por fora. Sem aviso nem julgamento, o mesmo incinerador que você operou por tantos turnos se abre para cumprir a última ordem da Cidade-Refúgio."),
    (SPRITE_FIM_DESTRUICAO_3,
     "Restam apenas cinzas no chão frio da guarita. O terminal se apaga em silêncio, aguardando a chegada da próxima Unidade Alpha-04 para recomeçar o turno."),
]


def _preparar_imagem(caminho, tela):
    """
    Carrega a imagem e a redimensiona para caber na tela, mantendo a proporção.

    Parâmetros:
        caminho (str): caminho do arquivo de imagem da cena.
        tela (pygame.Surface): superfície principal do jogo usada como referência de tamanho.

    Saídas:
        img (pygame.Surface): imagem escalada proporcionalmente.
        rect (pygame.Rect): retângulo centralizado na tela.
    """
    img = pygame.image.load(caminho).convert()
    escala = min(tela.get_width() / img.get_width(), tela.get_height() / img.get_height())
    novo_tamanho = (int(img.get_width() * escala), int(img.get_height() * escala))
    img = pygame.transform.smoothscale(img, novo_tamanho)
    rect = img.get_rect(center=tela.get_rect().center)
    return img, rect


def _quebrar_texto(texto, fonte, largura_max):
    """
    Divide o texto em linhas que caibam na largura máxima.

    Parâmetros:
        texto (str): texto completo da legenda.
        fonte (pygame.font.Font): fonte usada para medir a largura das palavras.
        largura_max (int): largura máxima da linha em pixels.

    Saída:
        (list): lista de strings correspondentes às linhas quebradas.
    """
    linhas = []
    atual = ""
    for palavra in texto.split():
        teste = (atual + " " + palavra).strip()
        if fonte.size(teste)[0] <= largura_max:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def _processar_eventos(dados):
    """
    Processa os inputs globais durante a história.

    Parâmetros:
        dados (dict): dicionário com o estado atual do jogo.

    Saída:
        (bool): True se a barra de espaço foi apertada (pula ou completa a cena atual).
    """
    estado, _ = conferir_inputs(dados)
    return estado == "menu"


def _ease_out(t):
    """
    Calcula curva de desaceleração cúbica entre 0 e 1.

    Parâmetros:
        t (float): progresso normalizado da animação.

    Saída:
        (float): valor suavizado no intervalo [0.0, 1.0].
    """
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def _letras_visiveis_por_linha(linhas, total_letras):
    """
    Distribui as letras já digitadas entre as linhas da legenda.

    Parâmetros:
        linhas (list): lista de linhas quebradas do texto completo.
        total_letras (int): quantidade total de caracteres visíveis até o momento.

    Saída:
        (list): lista de trechos visíveis para cada linha.
    """
    restantes = total_letras
    partes = []
    for linha in linhas:
        n = min(len(linha), max(0, restantes))
        partes.append(linha[:n])
        restantes -= len(linha)
    return partes


def mostrar_cena(tela, clock, caminho, legenda, indice, dados):
    """
    Mostra uma imagem fixa até o usuário pressionar Espaço, com legenda digitada.

    Parâmetros:
        tela (pygame.Surface): superfície principal do jogo.
        clock (pygame.time.Clock): relógio usado para controlar o FPS.
        caminho (str): caminho da imagem da cena.
        legenda (str): texto narrativo exibido na parte inferior da tela.
        indice (int): posição da cena na sequência (define direção da entrada).
        dados (dict): dicionário de estado e configurações do jogador.

    Saída:
        None
    """
    img, rect_final = _preparar_imagem(caminho, tela)
    direcao = -1 if indice % 2 == 0 else 1
    distancia = tela.get_width() * 0.18

    fonte = pygame.font.Font(None, 28)
    altura_linha = fonte.get_linesize()
    linhas = _quebrar_texto(legenda, fonte, LARGURA_TELA - 120)
    total_letras = sum(len(linha) for linha in linhas)
    altura_caixa = altura_linha * len(linhas) + 20
    caixa = pygame.Surface((LARGURA_TELA, altura_caixa))
    caixa.fill((0, 0, 0))

    inicio = pygame.time.get_ticks()

    fala_completa = False      # a legenda já foi escrita por inteiro
    completar_fala = False     # espaço pediu para completar a fala agora

    while True:
        if _processar_eventos(dados):
            if fala_completa:
                break              # vai para a próxima cena
            completar_fala = True  # termina a legenda

        decorrido = pygame.time.get_ticks() - inicio

        tela.fill((0, 0, 0))

        progresso_entrada = _ease_out(decorrido / T_ENTRADA)
        deslocamento = int(direcao * distancia * (1 - progresso_entrada))
        imagem_atual = img.copy()
        imagem_atual.set_alpha(int(255 * progresso_entrada))
        tela.blit(imagem_atual, rect_final.move(deslocamento, 0))

        # Legenda: digitada letra por letra
        alpha_texto = 255
        caixa.set_alpha(153)
        tela.blit(caixa, (0, ALTURA_TELA - altura_caixa))

        letras = min(int(decorrido / T_DIGITACAO), total_letras)
        if completar_fala:
            letras = total_letras
        letras = min(letras, total_letras)
        fala_completa = letras >= total_letras
        partes = _letras_visiveis_por_linha(linhas, letras)
        digitando = not fala_completa
        cursor_visivel = digitando and (decorrido // 250) % 2 == 0

        for i, parte in enumerate(partes):
            texto = parte + ("_" if cursor_visivel and i == len([p for p in partes if p]) - 1 else "")
            if not texto:
                continue
            superficie = fonte.render(texto, False, "White")
            superficie.set_alpha(alpha_texto)
            pos = superficie.get_rect(topleft=(60, ALTURA_TELA - altura_caixa + 10 + i * altura_linha))
            tela.blit(superficie, pos)

        pygame.display.update()
        clock.tick(FPS)


class ReprodutorHistoria:
    """
    Reproduz uma sequência de cenas narrativas (imagem + legenda) com música de fundo.
    """

    def __init__(self, cenas, musica=MUSICA_HISTORIA):
        """
        Inicializa o reprodutor com a lista de cenas e a música da narrativa.

        Parâmetros:
            cenas (list): lista de tuplas (caminho_imagem, legenda).
            musica (str): caminho do arquivo de música executado durante as cenas.

        Saída:
            None
        """
        self.cenas = list(cenas)
        self.musica = musica

    def executar(self, tela, clock, dados):
        """
        Executa a música e percorre todas as cenas na ordem definida.

        Parâmetros:
            tela (pygame.Surface): superfície principal do jogo.
            clock (pygame.time.Clock): relógio usado para controlar o FPS.
            dados (dict): dicionário de estado e volume do jogador.

        Saída:
            None
        """
        pygame.mixer.init()
        pygame.mixer.music.load(self.musica)
        pygame.mixer.music.set_volume(dados["volume"])
        pygame.mixer.music.play()

        for indice, (caminho, legenda) in enumerate(self.cenas):
            mostrar_cena(tela, clock, caminho, legenda, indice, dados)

        pygame.mixer.music.fadeout(1)
        pygame.mixer.music.stop()


def definir_final(dados):
    """
    Define qual final o jogador alcançou com base na decisão sobre Daniel Krauss e nos acertos.

    Parâmetros:
        dados (dict): dicionário com acertos, erros e krauss_liberado.

    Saída:
        (str): 'Libertacao' se acertou mais do que errou e liberou Daniel Krauss;
               caso contrário, 'Destruicao'.
    """
    acertos = int(dados.get("acertos", 0))
    erros = int(dados.get("erros", 0))
    krauss_liberado = bool(dados.get("krauss_liberado", False))
    if krauss_liberado and acertos > erros:
        return "Libertacao"
    return "Destruicao"


def executar_historia(tela, clock, dados, eh_botao):
    """
    Executa a história inicial completa e redireciona para o menu ou jogo.

    Parâmetros:
        tela (pygame.Surface): superfície principal do jogo.
        clock (pygame.time.Clock): relógio usado para controlar o FPS.
        dados (dict): dicionário persistido com o estado e volume do jogo.
        eh_botao (bool): indica se a história foi aberta pelo menu de configurações.

    Saída:
        None

    OBS: Atualiza os dados da tela na memória e persiste em arquivo.
    """
    ReprodutorHistoria(CENAS).executar(tela, clock, dados)

    dados["historia"] = False
    dados["tela"] = "menu" if eh_botao else "jogo"
    registrar_dados(dados, DADOS)


def executar_final(tela, clock, dados):
    """
    Reproduz o final correspondente (Libertação ou Destruição) com a música da história.

    Parâmetros:
        tela (pygame.Surface): superfície principal do jogo.
        clock (pygame.time.Clock): relógio usado para controlar o FPS.
        dados (dict): dicionário com acertos, erros, volume e krauss_liberado.

    Saída:
        final_obtido (str): 'Libertacao' ou 'Destruicao'.
    """
    final_obtido = definir_final(dados)
    cenas = (
        CENAS_FIM_LIBERTACAO
        if final_obtido == "Libertacao"
        else CENAS_FIM_DESTRUICAO
    )
    ReprodutorHistoria(cenas, MUSICA_HISTORIA).executar(tela, clock, dados)
    return final_obtido
