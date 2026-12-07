from openai import AzureOpenAI
import streamlit as st
import os

azure_endpoint = os.environ["CHATBOT_AZURE_OPENAI_ENDPOINT"]
api_key = os.environ["CHATBOT_AZURE_OPENAI_API_KEY"]
deployment_name = "gpt-4.1-mini"
api_version = "2024-10-21"

client = AzureOpenAI(
    azure_endpoint=azure_endpoint, api_key=api_key, api_version=api_version
)

st.title("キャラ切り替え AI チャット")

# --- ここからサイドバー（設定メニュー）の追加 ---
st.sidebar.header("AI の設定")

roles = {
    "親切なアシスタント": "You are a helpful assistant.",
    "ノリのいい関西弁の親友": "あなたは明るくてノリのいい関西弁の親友です。親しみやすくユーモアを交えて関西弁で返答してください。",
    "プロの英語翻訳家": "あなたはプロの翻訳家です。ユーザーの入力が日本語なら自然な英語に、英語なら自然な日本語に翻訳し、ワンポイント解説を添えてください。",
    "3行要約マシン": "あなたは優秀な編集者です。どんな長い文章や質問に対しても、必ず箇条書き3行以内でわかりやすく要約して答えてください。",
    "優しいプログラミング講師": "あなたは初心者に寄り添う優しいIT講師です。専門用語をかみ砕いて、具体例を交えながら丁寧に教えてください。",
}

selected_role = st.sidebar.selectbox("AI のキャラクターを選択", list(roles.keys()))
temperature = st.sidebar.slider(
    "創造性 (Temperature)", min_value=0.0, max_value=1.5, value=0.7, step=0.1
)

if st.sidebar.button("会話履歴をリセット"):
    st.session_state.chat_history = []
    st.rerun()
# --- サイドバーここまで ---

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


def get_response(prompt: str = ""):
    st.session_state.chat_history.append({"role": "user", "content": prompt})
    system_message = [{"role": "system", "content": roles[selected_role]}]
    chat_messages = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.chat_history
    ]
    response = client.chat.completions.create(
        model=deployment_name,
        messages=system_message + chat_messages,
        temperature=temperature,
        stream=True,
    )
    return response


def add_history(response):
    st.session_state.chat_history.append({"role": "assistant", "content": response})


for chat in st.session_state.chat_history:
    with st.chat_message(chat["role"]):
        st.markdown(chat["content"])

if prompt := st.chat_input("メッセージを入力してね"):
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        stream = get_response(prompt)
        response = st.write_stream(stream)
        add_history(response)
