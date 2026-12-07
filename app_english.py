from openai import AzureOpenAI
import streamlit as st
from gtts import gTTS
import io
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

st.title("🇺🇸 発音付き・英会話＆添削パートナー")
st.write("返事のすぐ下にある音声プレーヤー（▶）を押すと、ネイティブ発音が再生されます！")

# 英語テキストを無料(gTTS)でMP3音声データに変換する関数
def text_to_speech_bytes(english_text: str) -> bytes:
    tts = gTTS(text=english_text, lang="en", tld="com")
    audio_fp = io.BytesIO()
    tts.write_to_fp(audio_fp)
    audio_fp.seek(0)
    return audio_fp.read()

# レッスン設定（サイドバー）
st.sidebar.header("レッスン設定")
scene = st.sidebar.selectbox(
    "シチュエーション",
    ["カフェでの注文・日常雑談", "海外旅行（ホテル・空港・レストラン）", "IT・ビジネス英語", "フリートーク"]
)
level = st.sidebar.radio("あなたの英語レベル", ["超初心者（中学英語から）", "日常会話レベル", "ビジネス・上級"])

if st.sidebar.button("新しいレッスンを始める"):
    st.session_state.english_voice_history = []
    st.rerun()

system_prompt = f"""
あなたは親切で優秀な英会話講師です。
シチュエーションは「{scene}」、レベルは「{level}」です。
ユーザーがメッセージを送ったら、必ず1行目に「ENGLISH_REPLY: 」に続けて英語の返事だけを1〜2文で書き、
その下に以下の3セクション構成でわかりやすく解説してください。

ENGLISH_REPLY: （ここに英語の返事のみを記載）

### 💬 Partner's Reply（日本語訳）
（上の英語の自然な日本語訳）

### ✍️ Better Expression（あなたの英語の添削）
（文法チェックや、よりネイティブらしい言い換え表現の提案）

### 💡 Next Hint（次に返せるフレーズ例）
（次に使える返答のヒントを英語＋日本語訳で1つ提示）
"""

if "english_voice_history" not in st.session_state:
    st.session_state.english_voice_history = []

# 過去の履歴表示
for chat in st.session_state.english_voice_history:
    with st.chat_message(chat["role"]):
        if chat["role"] == "assistant" and "audio_bytes" in chat:
            st.markdown(f"**🗣️ {chat['english_only']}**")
            st.audio(chat["audio_bytes"], format="audio/mp3")
            st.markdown(chat["body"])
        else:
            st.markdown(chat["content"])

# ユーザー入力
if prompt := st.chat_input("英語で話しかけてみよう（例: Can I have an iced latte?）"):
    st.session_state.english_voice_history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("先生が返事と音声を準備しています..."):
            api_msgs = [{"role": "system", "content": system_prompt}] + [
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.english_voice_history
            ]
            res = client.chat.completions.create(
                model=deployment_name,
                messages=api_msgs,
                temperature=0.7
            )
            full_text = res.choices[0].message.content.strip()

            lines = full_text.splitlines()
            english_only = ""
            body_lines = []
            for line in lines:
                if line.startswith("ENGLISH_REPLY:"):
                    english_only = line.replace("ENGLISH_REPLY:", "").strip()
                else:
                    body_lines.append(line)
            body_text = "\n".join(body_lines).strip()

            if english_only:
                audio_bytes = text_to_speech_bytes(english_only)
                st.markdown(f"**🗣️ {english_only}**")
                st.audio(audio_bytes, format="audio/mp3")
                st.markdown(body_text)
                st.session_state.english_voice_history.append({
                    "role": "assistant",
                    "content": full_text,
                    "english_only": english_only,
                    "audio_bytes": audio_bytes,
                    "body": body_text
                })
            else:
                st.markdown(full_text)
                st.session_state.english_voice_history.append({
                    "role": "assistant",
                    "content": full_text
                })