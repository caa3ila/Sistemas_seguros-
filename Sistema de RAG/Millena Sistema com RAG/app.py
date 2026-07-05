import streamlit as st

from chatbot import database, nlp_engine, rag_engine
from chatbot.protocol import gerar_protocolo

st.set_page_config(page_title="Ouvidoria Digital - Chatbot", page_icon="🤖")

database.init_db()

st.title("🤖 Ouvidoria Digital")
st.caption(
    "Chatbot para registro de manifestações"
)

if "mensagens" not in st.session_state:
    st.session_state.mensagens = [
        {
            "role": "assistant",
            "content": (
                "Olá! Sou o assistente da Ouvidoria. Conte-me sua reclamação, "
                "sugestão, elogio ou dúvida que eu registro automaticamente "
                "e gero um protocolo para você. Você também pode digitar "
                "`consultar <protocolo>` para ver o status de um registro."
            ),
        }
    ]

for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


entrada = st.chat_input("Digite sua mensagem...")

if entrada:
    st.session_state.mensagens.append({"role": "user", "content": entrada})
    with st.chat_message("user"):
        st.markdown(entrada)

    # comando de consulta de protocolo
    if entrada.lower().startswith("consultar"):
        partes = entrada.split()
        protocolo = partes[1] if len(partes) > 1 else ""
        registro = database.buscar_por_protocolo(protocolo)
        if registro:
            resposta = (
                f"📄 **Protocolo {registro['protocolo']}**\n\n"
                f"- Tipo: {registro['tipo']}\n"
                f"- Resumo: {registro['resumo']}\n"
                f"- Status: {registro['status']}\n"
                f"- Registrado em: {registro['data_criacao']}"
            )
        else:
            resposta = "Não encontrei nenhuma manifestação com esse protocolo."
    else:
        # pipeline RAG: buscar casos parecidos -> classificar -> resumir
        #                -> registrar (com embedding) -> responder com contexto
        with st.spinner("Analisando sua mensagem..."):
            # 1) RETRIEVAL: busca manifestações anteriores parecidas, ANTES
            #    de gerar a resposta, para poder usá-las como contexto.
            registros_existentes = database.listar_todas()
            similares = rag_engine.buscar_similares(entrada, registros_existentes, top_k=2)

            tipo = nlp_engine.classificar_manifestacao(entrada)
            resumo = nlp_engine.resumir_texto(entrada)
            embedding_novo = rag_engine.gerar_embedding(entrada)

            protocolo = gerar_protocolo()
            database.salvar_manifestacao(protocolo, tipo, entrada, resumo, embedding_novo)

        # 2) AUGMENTED GENERATION: monta a resposta usando os casos
        #    parecidos encontrados como contexto adicional.
        resposta = (
            f"Registrei sua manifestação como **{tipo}**.\n\n"
            f"📝 Resumo automático: _{resumo}_\n\n"
            f"✅ Protocolo gerado: **{protocolo}**\n\n"
        )

        if similares:
            resposta += "🔎 Encontrei manifestações parecidas já registradas:\n\n"
            for caso in similares:
                resposta += (
                    f"- **{caso['protocolo']}** ({int(caso['score'] * 100)}% parecido) — "
                    f"{caso['resumo']}\n"
                )
            resposta += "\nIsso pode ajudar a acelerar o andamento do seu caso.\n\n"

        resposta += (
            f"Guarde o número **{protocolo}** para acompanhar o andamento "
            f"(digite `consultar {protocolo}` a qualquer momento)."
        )

    st.session_state.mensagens.append({"role": "assistant", "content": resposta})
    with st.chat_message("assistant"):
        st.markdown(resposta)

with st.sidebar:
    st.header("📋 Manifestações registradas")
    registros = database.listar_todas()
    if registros:
        for r in registros:
            with st.expander(f"{r['protocolo']} ({r['tipo']})"):
                st.write(f"**Resumo:** {r['resumo']}")
                st.write(f"**Texto original:** {r['texto_original']}")
                st.write(f"**Status:** {r['status']}")
                st.write(f"**Data:** {r['data_criacao']}")
    else:
        st.info("Nenhuma manifestação registrada ainda.")
