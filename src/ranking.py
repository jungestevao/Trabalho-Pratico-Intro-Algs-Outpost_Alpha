import pygame
from src.config import (
    LARGURA_TELA,
    ALTURA_TELA,
    FPS,
    BRANCO,
    PRETO,
    CINZA,
    FONTE_TITULO,
    FONTE_CARTAO,
    SPRITE_FUNDO_MENU,
    DADOS,
    RANKING,
)
from src.dados import (
    formatar_tempo,
    ler_ranking,
    registrar_dados,
    salvar_ranking,
)
from src.funcoes import (
    Botao,
    atualizar_flocos,
    configurar_sprite_botao,
    fechar_jogo,
    gerar_flocos,
)

VERDE_CRT = (60, 235, 110)
VERDE_CRT_ESCURO = (20, 75, 35)


class TelaCadastroRanking:
    """
    Tela exibida ao final da campanha para o jogador registrar seu nome no ranking.
    """

    def __init__(self, final_obtido, dados):
        """
        Inicializa a tela de cadastro com os dados da campanha concluída.

        Parâmetros:
            final_obtido (str): nome do final ('Libertacao' ou 'Destruicao').
            dados (dict): dicionário com tempo_jogado, acertos e erros.

        Saída:
            None
        """
        self.final_obtido = final_obtido
        self.dados = dados
        self.nome = ""
        self.fonte_titulo = pygame.font.Font(FONTE_TITULO[0], 34)
        self.fonte_texto = pygame.font.Font(FONTE_CARTAO[0], 20)
        self.fonte_input = pygame.font.Font(FONTE_CARTAO[0], 26)
        btn_n, btn_h, fonte_btn = configurar_sprite_botao()
        self.btn_salvar = Botao(
            btn_n, btn_h, "SALVAR", fonte_btn, (LARGURA_TELA // 2, 485)
        )

    def _desenhar(self, tela, tempo_ms):
        """
        Desenha o painel CRT de cadastro do nome e o resumo final da partida.

        Parâmetros:
            tela (pygame.Surface): superfície principal do jogo.
            tempo_ms (int): tempo atual em ms para piscar o cursor.

        Saída:
            None
        """
        tela.fill(PRETO)
        painel = pygame.Rect(65, 50, LARGURA_TELA - 130, ALTURA_TELA - 100)
        pygame.draw.rect(tela, (8, 22, 12), painel, border_radius=8)
        pygame.draw.rect(tela, VERDE_CRT, painel, 2, border_radius=8)

        titulo = self.fonte_titulo.render("REGISTRO DE CAMPANHA", True, VERDE_CRT)
        tela.blit(titulo, titulo.get_rect(center=(LARGURA_TELA // 2, 105)))

        tempo_txt = formatar_tempo(self.dados.get("tempo_jogado", 0))
        acertos = int(self.dados.get("acertos", 0))
        erros = int(self.dados.get("erros", 0))
        resumo = [
            f"FINAL ALCANCADO: {self.final_obtido.upper()}",
            f"TEMPO JOGADO: {tempo_txt}",
            f"ACERTOS / ERROS: {acertos} / {erros}",
        ]
        y = 165
        for linha in resumo:
            surf = self.fonte_texto.render(linha, True, BRANCO)
            tela.blit(surf, surf.get_rect(center=(LARGURA_TELA // 2, y)))
            y += 38

        label = self.fonte_texto.render("DIGITE SEU NOME E PRESSIONE ENTER:", True, VERDE_CRT)
        tela.blit(label, label.get_rect(center=(LARGURA_TELA // 2, 315)))

        caixa = pygame.Rect(LARGURA_TELA // 2 - 200, 345, 400, 56)
        pygame.draw.rect(tela, (4, 14, 8), caixa, border_radius=6)
        pygame.draw.rect(tela, VERDE_CRT, caixa, 2, border_radius=6)

        cursor = "_" if (tempo_ms // 350) % 2 == 0 else ""
        surf_nome = self.fonte_input.render(self.nome + cursor, True, BRANCO)
        tela.blit(surf_nome, surf_nome.get_rect(center=caixa.center))

        self.btn_salvar.desenhar(tela)

    def executar(self, tela, clock, arquivo=RANKING):
        """
        Executa o loop de digitação do nome e salva o registro no ranking.

        Parâmetros:
            tela (pygame.Surface): superfície principal do jogo.
            clock (pygame.time.Clock): relógio de controle de FPS.
            arquivo (str): caminho do arquivo de ranking.

        Saída:
            (str): nome salvo no ranking.
        """
        while True:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    fechar_jogo(self.dados)
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_F11:
                        pygame.display.toggle_fullscreen()
                    elif evento.key == pygame.K_RETURN:
                        salvar_ranking(
                            self.nome,
                            self.dados.get("tempo_jogado", 0),
                            self.final_obtido,
                            self.dados.get("acertos", 0),
                            self.dados.get("erros", 0),
                            arquivo=arquivo,
                        )
                        return self.nome.strip() or "Anonimo"
                    elif evento.key == pygame.K_BACKSPACE:
                        self.nome = self.nome[:-1]
                    elif len(self.nome) < 16 and evento.unicode.isprintable():
                        if evento.unicode != ",":
                            self.nome += evento.unicode
                elif self.btn_salvar.foi_clicado(evento):
                    salvar_ranking(
                        self.nome,
                        self.dados.get("tempo_jogado", 0),
                        self.final_obtido,
                        self.dados.get("acertos", 0),
                        self.dados.get("erros", 0),
                        arquivo=arquivo,
                    )
                    return self.nome.strip() or "Anonimo"

            self._desenhar(tela, pygame.time.get_ticks())
            pygame.display.flip()
            clock.tick(FPS)


class TelaRanking:
    """
    Tela de exibição do ranking de jogadores com nome, tempo, final e acertos/erros.
    """

    def __init__(self, registros):
        """
        Inicializa o fundo, fontes, botão de retorno e lista de registros do ranking.

        Parâmetros:
            registros (list): lista de dicionários retornada por ler_ranking().

        Saída:
            None
        """
        self.registros = registros
        img_fundo = pygame.image.load(SPRITE_FUNDO_MENU).convert()
        self.fundo = pygame.transform.scale(img_fundo, (LARGURA_TELA, ALTURA_TELA))
        self.flocos = gerar_flocos()
        self.fonte_titulo = pygame.font.Font(FONTE_TITULO[0], 38)
        self.fonte_cabecalho = pygame.font.Font(FONTE_CARTAO[0], 17)
        self.fonte_linha = pygame.font.Font(FONTE_CARTAO[0], 16)
        btn_n, btn_h, fonte_btn = configurar_sprite_botao()
        self.btn_voltar = Botao(
            btn_n, btn_h, "VOLTAR", fonte_btn, (LARGURA_TELA // 2, 535)
        )

    def _desenhar(self, tela):
        """
        Renderiza o fundo nevado, a tabela de ranking e o botão voltar.

        Parâmetros:
            tela (pygame.Surface): superfície principal do jogo.

        Saída:
            None
        """
        tela.blit(self.fundo, (0, 0))
        atualizar_flocos(tela, self.flocos)

        painel = pygame.Surface((LARGURA_TELA - 80, 420), pygame.SRCALPHA)
        painel.fill((8, 22, 12, 220))
        painel_rect = painel.get_rect(topleft=(40, 65))
        tela.blit(painel, painel_rect)
        pygame.draw.rect(tela, VERDE_CRT, painel_rect, 2, border_radius=8)

        titulo = self.fonte_titulo.render("RANKING - OUTPOST ALPHA", True, VERDE_CRT)
        tela.blit(titulo, titulo.get_rect(center=(LARGURA_TELA // 2, 35)))

        colunas = [
            ("#", 62),
            ("NOME", 110),
            ("TEMPO", 325),
            ("FINAL", 435),
            ("ACERTOS/ERROS", 595),
        ]
        for texto, pos_x in colunas:
            tela.blit(self.fonte_cabecalho.render(texto, True, VERDE_CRT), (pos_x, 82))

        pygame.draw.line(tela, VERDE_CRT_ESCURO, (55, 110), (LARGURA_TELA - 55, 110), 1)

        if not self.registros:
            vazio = self.fonte_linha.render(
                "Nenhum jogador registrado no ranking ainda.", True, CINZA
            )
            tela.blit(vazio, vazio.get_rect(center=(LARGURA_TELA // 2, 260)))
        else:
            y = 128
            for pos, reg in enumerate(self.registros[:8], start=1):
                cor = BRANCO if pos == 1 else CINZA
                valores = [
                    (f"{pos}.", 62),
                    (reg["nome"][:16], 110),
                    (formatar_tempo(reg["tempo"]), 325),
                    (reg["final"][:12], 435),
                    (f"{reg['acertos']} / {reg['erros']}", 625),
                ]
                for texto, pos_x in valores:
                    tela.blit(self.fonte_linha.render(texto, True, cor), (pos_x, y))
                y += 40

        self.btn_voltar.desenhar(tela)

    def executar(self, tela, clock, dados):
        """
        Executa o loop da tela de ranking até o usuário voltar às configurações.

        Parâmetros:
            tela (pygame.Surface): superfície principal do jogo.
            clock (pygame.time.Clock): relógio de controle de FPS.
            dados (dict): dicionário global do jogador.

        Saída:
            None
        """
        while True:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    fechar_jogo(dados)
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_F11:
                        pygame.display.toggle_fullscreen()
                    elif evento.key == pygame.K_ESCAPE:
                        dados["tela"] = "config"
                        registrar_dados(dados, DADOS)
                        return
                elif self.btn_voltar.foi_clicado(evento):
                    dados["tela"] = "config"
                    registrar_dados(dados, DADOS)
                    return

            self._desenhar(tela)
            pygame.display.flip()
            clock.tick(FPS)


def executar_ranking(tela, clock, dados, arquivo=RANKING):
    """
    Carrega os registros do ranking e exibe a tela de classificação.

    Parâmetros:
        tela (pygame.Surface): superfície principal do jogo.
        clock (pygame.time.Clock): relógio de controle de FPS.
        dados (dict): dicionário global do jogador.
        arquivo (str): caminho do arquivo de ranking.

    Saída:
        None
    """
    registros = ler_ranking(arquivo)
    TelaRanking(registros).executar(tela, clock, dados)


def executar_cadastro_ranking(tela, clock, dados, final_obtido, arquivo=RANKING):
    """
    Exibe a tela de cadastro de nome, salva o ranking e reinicia o progresso para nova campanha.

    Parâmetros:
        tela (pygame.Surface): superfície principal do jogo.
        clock (pygame.time.Clock): relógio de controle de FPS.
        dados (dict): dicionário global do jogador.
        final_obtido (str): nome do final ('Libertacao' ou 'Destruicao').
        arquivo (str): caminho do arquivo de ranking.

    Saída:
        None
    """
    TelaCadastroRanking(final_obtido, dados).executar(tela, clock, arquivo=arquivo)

    dados["fase"] = 1
    dados["acertos"] = 0
    dados["erros"] = 0
    dados["tempo_jogado"] = 0
    dados["krauss_liberado"] = False
    dados["tela"] = "ranking"
    registrar_dados(dados, DADOS)
