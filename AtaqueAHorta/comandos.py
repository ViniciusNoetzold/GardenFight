import os
import re
import time
try:
    import speech_recognition as sr
except Exception:
    sr = None


def cleanScreen():
    os.system('cls')


def timeWait(segundos):
    time.sleep(segundos)


def startDatabase(log_path='log.dat'):
    try:
        with open(log_path, 'r', encoding='utf-8', errors='replace'):
            pass
    except FileNotFoundError:
        with open(log_path, 'w', encoding='utf-8'):
            pass


def save_score(nome, pontuacao, data_hora, log_path='log.dat'):
    """Salva uma pontuação mantendo o formato compatível com o log.dat original."""
    novo_registro = f"Jogador: {nome} - Pontuação: {pontuacao} - Data/Hora: {data_hora}\n"
    with open(log_path, 'a', encoding='utf-8') as arquivo:
        arquivo.write(novo_registro)


def load_scores(log_path='log.dat'):
    """Lê todos os registros do log.dat (compatível com utf-8 e latin-1 antigos)."""
    registros = []
    if not os.path.exists(log_path):
        return registros

    # Tenta ler em UTF-8; se houver bytes antigos em cp1252/latin-1, faz fallback limpo
    raw = open(log_path, 'rb').read()
    try:
        texto = raw.decode('utf-8')
    except UnicodeDecodeError:
        texto = raw.decode('cp1252', errors='replace')

    padrao = re.compile(
        r"Jogador:\s*(.+?)\s*-\s*Pontua[çc][ãa]o:\s*(\d+)\s*-\s*Data/Hora:\s*(.+)$"
    )
    for linha in texto.splitlines():
        linha = linha.strip()
        if not linha:
            continue
        m = padrao.match(linha)
        if m:
            registros.append({
                "nome": m.group(1).strip(),
                "pontuacao": int(m.group(2)),
                "data_hora": m.group(3).strip(),
                "raw": linha,
            })
    return registros


def get_top_scores(limit=10, log_path='log.dat'):
    """Retorna os maiores recordes ordenados da maior pontuação para a menor."""
    registros = load_scores(log_path)
    registros.sort(key=lambda r: r["pontuacao"], reverse=True)
    return registros[:limit]


def get_best_score(log_path='log.dat'):
    """Retorna a maior pontuação salva até hoje."""
    top = get_top_scores(limit=1, log_path=log_path)
    return top[0]["pontuacao"] if top else 0


def get_last_player_name(log_path='log.dat'):
    """Retorna o último nickname usado para preencher automaticamente o menu."""
    registros = load_scores(log_path)
    return registros[-1]["nome"] if registros else ""


def nameInput():
    """Captura o nome do jogador por voz (sem travar com popups Tkinter).
    Retorna (nome, mensagem_erro)."""
    if sr is None:
        return None, "Reconhecimento de voz não instalado neste ambiente."
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.4)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=4)
        nome_falado = recognizer.recognize_google(audio, language='pt-BR')
        return nome_falado.strip(), None
    except sr.UnknownValueError:
        return None, "Não entendi o que você falou. Tente novamente!"
    except sr.RequestError:
        return None, "Sem conexão com o serviço de voz."
    except sr.WaitTimeoutError:
        return None, "Tempo esgotado. Tente falar mais perto do microfone."
    except Exception:
        return None, "Microfone indisponível neste dispositivo."
