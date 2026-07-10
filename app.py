import streamlit as st
import time

st.title("TODO アプリ")

# session_state の初期化
if "todos" not in st.session_state:
    st.session_state.todos = []

if "task_input" not in st.session_state:
    st.session_state.task_input = ""

# タスク入力フォームとボタン
col1, col2 = st.columns([4, 1])

with col1:
    task = st.text_input("タスクを入力してください", key="task_input")

with col2:
    add_button = st.button("追加")

# タスク追加処理
if add_button:
    if task.strip():
        new_task = {
            "id": int(time.time() * 1000),
            "task": task,
            "done": False
        }
        st.session_state.todos.append(new_task)
        st.session_state.task_input = ""
        st.success(f"タスク「{task}」を追加しました！")
        st.rerun()
    else:
        st.warning("タスクを入力してください")

# タスクリストの表示
if st.session_state.todos:
    st.subheader("タスク一覧")
    for i, todo in enumerate(st.session_state.todos):
        col1, col2 = st.columns([5, 1])
        
        # チェックボックスとタスクテキスト
        with col1:
            done = st.checkbox(
                "",
                value=todo['done'],
                key=f"checkbox_{todo['id']}",
                label_visibility="collapsed"
            )
            if done != todo['done']:
                todo['done'] = done
                st.rerun()
            
            # タスクテキストをチェックボックスの横に表示
            task_text = f"~~{todo['task']}~~" if todo['done'] else todo['task']
            st.write(f"• {task_text}")
        
        # 削除ボタン
        with col2:
            if st.button("🗑️", key=f"delete_{todo['id']}"):
                st.session_state.todos.pop(i)
                st.rerun()
else:
    st.info("タスクがまだ登録されていません")
