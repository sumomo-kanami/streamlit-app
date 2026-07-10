import streamlit as st
import time
import json
import os

JSON_FILE = "todos.json"
DEFAULT_DATA_DIR = "data"

# --- 保存/読み込みユーティリティ ---

def load_todos_from_default():
    """既定の todos.json から読み込む（互換）"""
    if os.path.exists(JSON_FILE):
        try:
            with open(JSON_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []


def save_todos_to_default(todos):
    """既定の todos.json に保存（互換）"""
    try:
        with open(JSON_FILE, "w", encoding="utf-8") as f:
            json.dump(todos, f, ensure_ascii=False, indent=2)
    except IOError as e:
        st.error(f"ファイル保存エラー: {e}")


def save_todos_to_file(todos, path):
    """指定パスに todos を保存する。ディレクトリがなければ作成する"""
    try:
        dirpath = os.path.dirname(path)
        if dirpath and not os.path.exists(dirpath):
            os.makedirs(dirpath, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(todos, f, ensure_ascii=False, indent=2)
    except IOError as e:
        st.error(f"ファイル保存エラー: {e}")
        return False
    return True


def load_todos_from_file(path):
    """指定パスから todos を読み込む。失敗時は None を返す"""
    if not os.path.exists(path):
        st.error("指定したファイルが存在しません")
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data
    except (json.JSONDecodeError, IOError) as e:
        st.error(f"ファイル読み込みエラー: {e}")
        return None


def validate_todos(data):
    """読み込んだデータが期待されるフォーマットか簡易バリデーションする"""
    if not isinstance(data, list):
        return False
    for item in data:
        if not isinstance(item, dict):
            return False
        if 'id' not in item or 'task' not in item or 'done' not in item:
            return False
        # 型チェックはゆるめに行う
        if not isinstance(item['task'], str):
            return False
    return True


def filter_todos(todos, filter_key):
    """フィルター ('すべて','未完了','完了') に基づいて todos を絞り込む"""
    if filter_key == "未完了":
        return [t for t in todos if not t.get('done')]
    if filter_key == "完了":
        return [t for t in todos if t.get('done')]
    return todos

# --- UI ---
st.title("TODO アプリ")

# session_state の初期化
if "todos" not in st.session_state:
    st.session_state.todos = load_todos_from_default()

if "task_input" not in st.session_state:
    st.session_state.task_input = ""

if "filter" not in st.session_state:
    st.session_state.filter = "すべて"

# サイドバー：保存と読み込み
with st.sidebar:
    st.header("データ保存／読み込み")

    # 保存セクション
    save_path = st.text_input("保存先ファイルパス", value=os.path.join(os.getcwd(), JSON_FILE))
    overwrite = st.checkbox("存在する場合は上書きする", value=True)
    save_button = st.button("保存（ファイルへ）")

    st.markdown("---")

    # 読み込みセクション（アップロード優先）
    uploaded_file = st.file_uploader("JSONをアップロードして読み込み", type="json")
    load_path = st.text_input("読み込みファイルパス（アップロードがない場合に使用）", value="")
    load_button = st.button("読み込み（ファイルから）")

# タスク入力フォームとボタン
col1, col2 = st.columns([4, 1])

with col1:
    task = st.text_input("タスクを入力してください", key="task_input")

with col2:
    add_button = st.button("追加")

# フィルター UI
st.radio("表示", ["すべて", "未完了", "完了"], index=["すべて","未完了","完了"].index(st.session_state.filter), key="filter")

# 保存ボタン処理
if save_button:
    target = save_path or os.path.join(os.getcwd(), JSON_FILE)
    if os.path.exists(target) and not overwrite:
        st.warning("ファイルが既に存在します。上書きを有効にしてください。")
    else:
        ok = save_todos_to_file(st.session_state.todos, target)
        if ok:
            st.success(f"データを {target} に保存しました")

# 読み込み処理（アップロード優先）
if uploaded_file is not None:
    try:
        raw = uploaded_file.read()
        data = json.loads(raw.decode('utf-8')) if isinstance(raw, (bytes, bytearray)) else json.loads(raw)
        if validate_todos(data):
            st.session_state.todos = data
            save_todos_to_default(st.session_state.todos)
            st.success("アップロードされた JSON から読み込みました")
            st.rerun()
        else:
            st.error("アップロードされた JSON の形式が期待と異なります")
    except Exception as e:
        st.error(f"アップロード処理中にエラーが発生しました: {e}")

elif load_button:
    target = load_path.strip()
    if not target:
        st.warning("読み込むファイルパスを入力するか、JSONをアップロードしてください")
    else:
        data = load_todos_from_file(target)
        if data is not None:
            if validate_todos(data):
                st.session_state.todos = data
                save_todos_to_default(st.session_state.todos)
                st.success(f"{target} から読み込みました")
                st.rerun()
            else:
                st.error("指定ファイルの JSON 形式が期待と異なります")

# タスク追加処理
if add_button:
    if task.strip():
        new_task = {
            "id": int(time.time() * 1000),
            "task": task,
            "done": False
        }
        st.session_state.todos.append(new_task)
        save_todos_to_default(st.session_state.todos)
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
                save_todos_to_default(st.session_state.todos)
                st.rerun()
            
            # タスクテキストをチェックボックスの横に表示
            task_text = f"~~{todo['task']}~~" if todo['done'] else todo['task']
            st.write(f"• {task_text}")
        
        # 削除ボタン
        with col2:
            if st.button("🗑️", key=f"delete_{todo['id']}"):
                st.session_state.todos = [t for t in st.session_state.todos if t['id'] != todo['id']]
                save_todos_to_default(st.session_state.todos)
                st.rerun()
else:
    st.info("タスクがまだ登録されていません")
