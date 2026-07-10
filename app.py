import streamlit as st
import time
import json
import os

JSON_FILE = "todos.json"

def load_todos():
    """todos.json からTODOリストを読み込む"""
    if os.path.exists(JSON_FILE):
        try:
            with open(JSON_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []

def save_todos(todos):
    """TODOリストを todos.json に保存"""
    try:
        with open(JSON_FILE, "w", encoding="utf-8") as f:
            json.dump(todos, f, ensure_ascii=False, indent=2)
    except IOError as e:
        st.error(f"ファイル保存エラー: {e}")

def filter_todos(todos, filter_key):
    """フィルター ('すべて','未完了','完了') に基づいて todos を絞り込む"""
    if filter_key == "未完了":
        return [t for t in todos if not t.get('done')]
    if filter_key == "完了":
        return [t for t in todos if t.get('done')]
    return todos

st.title("TODO アプリ")

# session_state の初期化
if "todos" not in st.session_state:
    st.session_state.todos = load_todos()

if "task_input" not in st.session_state:
    st.session_state.task_input = ""

if "filter" not in st.session_state:
    st.session_state.filter = "すべて"

# タスク入力フォームとボタン
col1, col2 = st.columns([4, 1])

with col1:
    task = st.text_input("タスクを入力してください", key="task_input")

with col2:
    add_button = st.button("追加")

# フィルター UI
st.radio("表示", ["すべて", "未完了", "完了"], index=["すべて","未完了","完了"].index(st.session_state.filter), key="filter")

# タスク追加処理
if add_button:
    if task.strip():
        new_task = {
            "id": int(time.time() * 1000),
            "task": task,
            "done": False
        }
        st.session_state.todos.append(new_task)
        save_todos(st.session_state.todos)
        st.session_state.task_input = ""
        st.success(f"タスク「{task}」を追加しました！")
        st.rerun()
    else:
        st.warning("タスクを入力してください")

# タスクリストの表示
if st.session_state.todos:
    st.subheader("タスク一覧")
    filtered = filter_todos(st.session_state.todos, st.session_state.get("filter", "すべて"))
    for todo in filtered:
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
                # オリジナルリストから該当 id を探して更新
                for orig in st.session_state.todos:
                    if orig['id'] == todo['id']:
                        orig['done'] = done
                        break
                save_todos(st.session_state.todos)
                st.rerun()
            
            # タスクテキストをチェックボックスの横に表示
            task_text = f"~~{todo['task']}~~" if todo['done'] else todo['task']
            st.write(f"• {task_text}")
        
        # 削除ボタン
        with col2:
            if st.button("🗑️", key=f"delete_{todo['id']}"):
                st.session_state.todos = [t for t in st.session_state.todos if t['id'] != todo['id']]
                save_todos(st.session_state.todos)
                st.rerun()
else:
    st.info("タスクがまだ登録されていません")
