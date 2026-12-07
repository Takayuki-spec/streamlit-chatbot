from openai import AzureOpenAI
import streamlit as st
import os

azure_endpoint = os.environ["CHATBOT_AZURE_OPENAI_ENDPOINT"]
api_key = os.environ["CHATBOT_AZURE_OPENAI_API_KEY"]
deployment_name = "gpt-4.1-mini"
api_version = "2024-10-21"

client = AzureOpenAI(
    azure_endpoint=azure_endpoint,
    api_key=api_key,
    api_version=api_version
)

st.title("🇺🇸 自分専用の英会話＆添削パートナー")
st.write("英語（または日本語まじりでもOK！）で話しかけると、会話の返事と英文の添削をしてくれます。")

# シチュエーションとレベルの選択
st.sidebar.header("レッスン設定")
scene = st.sidebar.selectbox(
    "シチュエーション",
    [
        "カフェでの注文・日常雑談",
        "海外旅行（ホテル・空港・レストラン）",
        "IT・ビジネス英語（会議・メール）",
        "フリートーク（趣味・映画・グルメ）"
    ]
)
level = st.sidebar.radio("あなたの英語レベル", ["超初心者（中学英語から）", "日常会話レベル", "ビジネス・上級"])

if st.sidebar.button("新しいレッスンを始める"):
    st.session_state.english_history = []
    st.rerun()

system_prompt = f"""
あなたは親切で優秀な英会話講師です。
現在のシチュエーションは「{scene}」、生徒のレベルは「{level}」です。
ユーザーがメッセージを送ったら、必ず以下の3つのセクション構成でわかりやすく返答してください。

### 💬 Partner's Reply（会話の返事）
（シチュエーションに合わせた自然な英語の返事と、そのすぐ下に日本語訳を記載）

### ✍️ Better Expression（あなたの英語の添削）
（ユーザーの英文の文法チェックや、より自然でネイティブらしい言い換え表現を1〜2個提案。日本語で入力された場合は、言いたかった内容の自然な英語表現を教える）

### 💡 Next Hint（次に返せるフレーズ例）
（会話が続くように、次にユーザーが使える返答のヒントを英語＋日本語訳で1つ提示）
"""

if "english_history" not in st.session_state:
    st.session_state.english_history = []

def get_english_response(prompt: str):
    st.session_state.english_history.append({"role": "user", "content": prompt})
    messages = [{"role": "system", "content": system_prompt}] + st.session_state.english_history
    response = client.chat.completions.create(
        model=deployment_name,
        messages=messages,
        temperature=0.7,
        stream=True
    )
    return response

for chat in st.session_state.english_history:
    with st.chat_message(chat["role"]):
        st.markdown(chat["content"])

if prompt := st.chat_input("英語で話しかけてみよう（例: Hello! I want a hot coffee.）"):
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        stream = get_english_response(prompt)
        response = st.write_stream(stream)
        st.session_state.english_history.append({"role": "assistant", "content": response})