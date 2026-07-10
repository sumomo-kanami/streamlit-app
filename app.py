import streamlit as st

st.title("TODO アプリ")

task = st.text_input("タスクを入力してください")

if st.button("追加"):
    if task:
        st.success(f"タスク「{task}」を追加しました！")
    else:
        st.warning("タスクを入力してください")
