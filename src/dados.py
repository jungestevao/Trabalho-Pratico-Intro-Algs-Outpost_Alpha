import ast
from src.config import DADOS, RANKING

def iniciar_dados(arquivo = DADOS):
    """
    Confere se existe um dicionário pra iniciar um ou não:

    Parâmetros:
        arquivo (str): Caminho do arquivo de dados
    
    Saída:
        None
    """
    dic = {}
    formato_dados = [
        "tela", "abertura",
        "fase", 1,
        "erros", 0,
        "acertos", 0,
        "historia", True,
        "volume", 0.8,
        "tempo_jogado", 0,
        "krauss_liberado", False,
    ]

    try:
        with open(arquivo,"r",encoding="utf-8"):
            print("Arquivo aberto")

    except FileNotFoundError:
        with open(arquivo,"w",encoding="utf-8")as arquivo:
            for i in range(0, len(formato_dados),2):
                  arquivo.write(f"{formato_dados[i]},{formato_dados[i+1]}\n")

def ler_dados(arquivo):
    """
    Lê os dados em data/dados_jogador.txt e transforma em dicionário.

    Parâmetros:
        arquivo (str): caminho do arquivo.

    Saída:
        (dict): dicionário com o nome dos dados em chaves e seu valor atribuído.
    """
    dic = {}

    with open(arquivo,"r",encoding="utf-8")as dados:
        for linha in dados:
            chave,dado = linha.strip().split(",")

            try:
                dic[chave] = ast.literal_eval(dado)
            except (ValueError, SyntaxError):
                dic[chave] = dado

    dic.setdefault("tempo_jogado", 0)
    dic.setdefault("krauss_liberado", False)

    return dic

def registrar_dados(dicionario,arquivo):
    """
    Lê os dados do dicionário local e registra em arquivo.

    Parâmetros:
        dicionario (dict): dicionário com os dados organizados.
        arquivo (str): caminho do arquivo onde os dados serão salvos.

    Saídas:
        None

    OBS: Após o fim da execução, o arquivo é atualizado.
    """
    with open(arquivo,"w",encoding="utf-8")as dados:
        for chave in dicionario.keys():
            dados.write(f"{chave},{dicionario[chave]}\n")

def iniciar_personagens(dados_personagens = "data/dados_personagens.txt"):
    """
    Lê o arquivo de personagens e monta o dicionário estruturado de visitantes.

    Parâmetros:
        dados_personagens (str): caminho do arquivo de dados dos personagens.

    Saída:
        (dict): dicionário indexado pelo nome do personagem com todos os seus atributos.

    OBS: Preserva a ordem de inserção dos personagens no arquivo.
    """

    dic = {}

    with open(dados_personagens, "r", encoding="utf-8") as dados:
        q_personagens = int(dados.readline().strip())
        q_dados = int(dados.readline().strip())
        for i in range(q_personagens):
            chave_nome, nome = dados.readline().strip().split(":")
            nome = nome.lstrip()
            dic[nome] = {}
            for j in range(q_dados):
                linha = dados.readline()
                chave, resto = linha.strip().split(":", 1)
                dado = resto.split("|") if "|" in resto else resto.split(",")
                if len(dado) == 1:
                    try:
                        dado = ast.literal_eval(dado[0])
                    except (ValueError, SyntaxError):
                        dado = dado[0]
                try:
                    dic[nome][chave] = ast.literal_eval(dado)
                except (ValueError,SyntaxError):
                    dic[nome][chave] = dado
            dados.readline()
    return dic


def formatar_tempo(segundos):
    """
    Converte uma duração em segundos para o formato MM:SS.

    Parâmetros:
        segundos (int | float): tempo total jogado em segundos.

    Saída:
        (str): texto formatado em minutos e segundos (ex: '04:35').
    """
    total = max(0, int(segundos))
    minutos = total // 60
    resto = total % 60
    return f"{minutos:02d}:{resto:02d}"


def salvar_ranking(nome, tempo_segundos, final, acertos, erros, arquivo=RANKING):
    """
    Registra o resultado de uma partida concluída no arquivo de ranking.

    Parâmetros:
        nome (str): nome digitado pelo jogador.
        tempo_segundos (int | float): tempo total da campanha em segundos.
        final (str): nome do final obtido ('Libertacao' ou 'Destruicao').
        acertos (int): quantidade total de acertos.
        erros (int): quantidade total de erros.
        arquivo (str): caminho do arquivo de ranking.

    Saída:
        None

    OBS: Remove vírgulas do nome para manter o formato simples separado por vírgula.
    """
    nome_limpo = str(nome).replace(",", "").strip() or "Anonimo"
    tempo_int = max(0, int(tempo_segundos))
    with open(arquivo, "a", encoding="utf-8") as arq:
        arq.write(f"{nome_limpo},{tempo_int},{final},{int(acertos)},{int(erros)}\n")


def ler_ranking(arquivo=RANKING):
    """
    Lê os registros salvos no arquivo de ranking e ordena pelos melhores desempenhos.

    Parâmetros:
        arquivo (str): caminho do arquivo de ranking.

    Saída:
        ranking (list): lista de dicionários ordenados por mais acertos, menos erros e menor tempo.
    """
    ranking = []
    try:
        with open(arquivo, "r", encoding="utf-8") as arq:
            for linha in arq:
                partes = linha.strip().split(",")
                if len(partes) != 5:
                    continue
                ranking.append(
                    {
                        "nome": partes[0].strip(),
                        "tempo": int(partes[1]),
                        "final": partes[2].strip(),
                        "acertos": int(partes[3]),
                        "erros": int(partes[4]),
                    }
                )
    except FileNotFoundError:
        return []

    ranking.sort(key=lambda item: (-item["acertos"], item["erros"], item["tempo"]))
    return ranking


if __name__ == "__main__":
    print(iniciar_personagens())