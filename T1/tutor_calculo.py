from pathlib import Path
import requests
from langchain_core.prompts import PromptTemplate


def carregar_base_conhecimento():
    caminho_base = Path(__file__).parent / "base_calculo.txt"

    if not caminho_base.exists():
        print(f"Aviso: Arquivo base_calculo.txt não encontrado em {caminho_base.resolve()}.")
        return ""

    with open(caminho_base, "r", encoding="utf-8") as f:
        texto = f.read()

    return texto[:5000]


def chamar_llm(mensagens, token_hf, modelo):
    url = "https://router.huggingface.co/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {token_hf}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": modelo,
        "messages": mensagens,
        "max_tokens": 1000,
        "temperature": 0.5,
    }
    resposta = requests.post(url, headers=headers, json=payload, timeout=60)
    resposta.raise_for_status()
    return resposta.json()["choices"][0]["message"]["content"]


def iniciar_tutor():
    token_hf = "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"
    modelo_repo = "meta-llama/Llama-3.1-8B-Instruct"

    print("Conectando ao modelo LLM no HuggingFace.")

    contexto_calculo = carregar_base_conhecimento()

    while True:
        print("Escolha o idioma de atendimento / Choose your language / Elija su idioma:")
        print("1 - Português (pt)")
        print("2 - English (en)")
        print("3 - Español (es)")
        opcao_idioma = input("Opção / Option / Opción [1, 2, 3]: ").strip().lower()

        if opcao_idioma in ["1", "pt", "portugues", "português"]:
            idioma = "Português"
            instrucao_idioma = "Você deve responder sempre em português do Brasil, de forma clara, amigável e didática."
            txt_usuario = "Você"
            txt_tutor = "Tutor de Cálculo"
            txt_encerrar = "Digite 'sair' para encerrar."
            txt_saindo = "Chat encerrado. Bons estudos de cálculo!"
            break
        elif opcao_idioma in ["2", "en", "english"]:
            idioma = "English"
            instrucao_idioma = "You must always answer in English, in a clear, friendly, and pedagogical way."
            txt_usuario = "You"
            txt_tutor = "Calculus Tutor"
            txt_encerrar = "Type 'exit' or 'sair' to end."
            txt_saindo = "Chat closed. Happy calculus studies!"
            break
        elif opcao_idioma in ["3", "es", "español", "espanol"]:
            idioma = "Español"
            instrucao_idioma = "Debe responder siempre en español, de forma clara, amigable y didáctica."
            txt_usuario = "Tú"
            txt_tutor = "Tutor de Cálculo"
            txt_encerrar = "Escriba 'salir' o 'sair' para terminar."
            txt_saindo = "Chat cerrado. ¡Buenos estudos de cálculo!"
            break
        else:
            print("\n[Erro] Opção inválida! Escolha 1, 2 ou 3 / Invalid option! Choose 1, 2 or 3 / Opción inválida! Elija 1, 2 o 3.\n")

    print(f"\n[{txt_tutor} - {idioma}]")
    print(txt_encerrar)

    historico_conversa = []

    template_sistema = """Você é um Tutor de Cálculo amigável para estudantes de engenharia. {instrucao_idioma}

Utilize como base de informações preferencial o seguinte conteúdo de cálculo: {contexto_calculo}


Instruções importantes:
1. Explique passo a passo o raciocínio matemático para resolver as dúvidas.
2. Seja didático e incentive o estudante.
3. Se a informação necessária não estiver na base de cálculo, use seus conhecimentos gerais para ajudar, mas mencione que não estava na base de dados original."""

    prompt_tutor = PromptTemplate(
        input_variables=["instrucao_idioma", "contexto_calculo"],
        template=template_sistema
    )

    while True:
        try:
            pergunta = input(f"\n{txt_usuario}: ")

            if pergunta.strip().lower() in ["sair", "exit", "salir", "quit"]:
                print(f"\n{txt_tutor}: {txt_saindo}")
                break

            if pergunta.strip() == "":
                continue

            conteudo_sistema = prompt_tutor.format(
                instrucao_idioma=instrucao_idioma,
                contexto_calculo=contexto_calculo,
            )

            mensagens = [{"role": "system", "content": conteudo_sistema}]
            for item in historico_conversa[-10:]:
                mensagens.append({"role": "user", "content": item["usuario"]})
                mensagens.append({"role": "assistant", "content": item["tutor"]})
            mensagens.append({"role": "user", "content": pergunta})

            print(f"\n{txt_tutor}: ", end="", flush=True)
            resposta_limpa = chamar_llm(mensagens, token_hf, modelo_repo).strip()

            print(resposta_limpa)

            historico_conversa.append({
                "usuario": pergunta,
                "tutor":   resposta_limpa,
            })

        except Exception as e:
            print(f"\nErro no sistema: {e}")
            break


if __name__ == "__main__":
    iniciar_tutor()
