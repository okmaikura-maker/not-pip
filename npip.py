# =====================================================================
#  npip.py (完全動的解析・超高速自動 venv 隔離実行トランスパイラ)
# =====================================================================
import sys
import os
import glob
import re

# 🎛️ ブートストラップ（誤検知対策・高速検知モデル）
BOOTSTRAP_TEMPLATE = """# -*- coding: utf-8 -*-
import os
import sys
import subprocess

# 必要なパッケージの一覧（コンパイル時に自動解析されて埋め込まれます）
REQUIRED_PACKAGES = __REQUIRED_PACKAGES_PLACEHOLDER__

def setup_and_run():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    venv_dir = os.path.join(script_dir, ".npip_venv")
    
    # OSに応じたPythonバイナリとライブラリパスの設定
    if os.name == "nt":
        python_exe = os.path.join(venv_dir, "Scripts", "python.exe")
        pip_exe = os.path.join(venv_dir, "Scripts", "pip.exe")
        site_packages = os.path.join(venv_dir, "Lib", "site-packages")
    else:
        python_exe = os.path.join(venv_dir, "bin", "python")
        pip_exe = os.path.join(venv_dir, "bin", "pip")
        py_ver = f"python{sys.version_info.major}.{sys.version_info.minor}"
        site_packages = os.path.join(venv_dir, "lib", py_ver, "site-packages")

    # 1. すでにライブラリがインポート可能なら、セットアップを完全にスキップして爆速起動！
    need_install = False
    if not os.path.exists(venv_dir) or not REQUIRED_PACKAGES:
        if REQUIRED_PACKAGES:
            need_install = True
    else:
        sys.path.insert(0, site_packages)
        for pkg in REQUIRED_PACKAGES:
            try:
                mod_name = pkg.lower().replace('-', '_')
                __import__(mod_name)
            except ImportError:
                need_install = True
                break
        if site_packages in sys.path:
            sys.path.remove(site_packages)

    # 2. 必要に応じて環境構築（初回のみ実行）
    if need_install and REQUIRED_PACKAGES:
        if not os.path.exists(venv_dir):
            print("📦 仮想環境 (.npip_venv) を作成中... (初回のみ)")
            subprocess.run([sys.executable, "-m", "venv", venv_dir], check=True)
            
            print("🚀 pip を最適化中...")
            subprocess.run([python_exe, "-m", "pip", "install", "--upgrade", "pip"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        print(f"📡 必要なパッケージ {REQUIRED_PACKAGES} をセットアップ中...")
        install_cmd = [pip_exe, "install", "--disable-pip-version-check", "-q"] + REQUIRED_PACKAGES
        subprocess.run(install_cmd, check=True)

    # 3. ユーザーコードを実行
    current_file = os.path.abspath(__file__)
    with open(current_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
        
    user_code_start = 0
    target_marker = "# === USER " + "CODE START ==="
    for idx, line in enumerate(lines):
        if target_marker in line:
            user_code_start = idx + 1
            break
            
    user_code = "".join(lines[user_code_start:])
    
    temp_run_file = os.path.join(script_dir, "_wrapped_run.py")
    with open(temp_run_file, "w", encoding="utf-8") as tmp_f:
        tmp_f.write(user_code)
        
    try:
        res = subprocess.run([python_exe, temp_run_file] + sys.argv[1:])
        sys.exit(res.returncode)
    finally:
        if os.path.exists(temp_run_file):
            try:
                os.remove(temp_run_file)
            except Exception:
                pass

if __name__ == "__main__":
    setup_and_run()

# === USER CODE START ===
"""

def extract_packages(code):
    """コード内から import 文をスキャンして標準ライブラリ以外のパッケージ名を抽出する"""
    # 標準ライブラリの簡易リスト（主要なもの＋組み込み）
    std_libs = {
        "os", "sys", "time", "math", "re", "json", "random", "datetime", 
        "subprocess", "glob", "shutil", "urllib", "hashlib", "io", "socket", 
        "select", "threading", "queue", "collections", "itertools", "functools",
        "ctypes", "struct", "pickle", "logging", "argparse", "traceback"
    }
    
    found_packages = set()
    
    # パターン1: import package_name
    # パターン2: from package_name import ...
    import_matches = re.findall(r'^\s*import\s+([a-zA-Z0-9_\-, ]+)', code, re.MULTILINE)
    from_matches = re.findall(r'^\s*from\s+([a-zA-Z0-9_\-]+)', code, re.MULTILINE)
    
    # import x, y みたいな複数指定もバラす
    for match in import_matches:
        parts = [p.strip().split('.')[0] for p in match.split(',')]
        for p in parts:
            if p and p not in std_libs:
                found_packages.add(p)
                
    for match in from_matches:
        p = match.strip().split('.')[0]
        if p and p not in std_libs:
            found_packages.add(p)
            
    return sorted(list(found_packages))

def build_bundled_script(script_path):
    script_abs = os.path.abspath(script_path)
    if not os.path.exists(script_abs):
        print(f"❌ [ERROR] ファイルが見つかりません: {script_path}")
        return

    print("---------------------------------------------------")
    print(f"📂 ターゲットスクリプト: {script_path}")
    print("---------------------------------------------------")
    
    with open(script_abs, "r", encoding="utf-8") as f:
        original_code = f.read()

    # 💡 元コードから必要な外部パッケージを自動でスキャン！
    target_packages = extract_packages(original_code)
    print(f"🔍 自動検出された外部パッケージ: {target_packages}")
    
    packages_repr = repr(target_packages)
    output_code = BOOTSTRAP_TEMPLATE.replace(
        "__REQUIRED_PACKAGES_PLACEHOLDER__", packages_repr
    )
    
    output_code += original_code

    base, ext = os.path.splitext(script_abs)
    output_path = f"{base}_bundled{ext}"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(output_code)

    print("---------------------------------------------------")
    print(f"✨ 自動解析版スクリプトのコンパイルが完了！")
    print(f"💾 出力ファイル: {os.path.basename(output_path)}")
    print("---------------------------------------------------")


def show_menu():
    current_script = os.path.basename(__file__)
    py_files = [f for f in glob.glob("*.py") if os.path.basename(f) != current_script and not f.endswith("_bundled.py")]
    
    print("\n--- 📁 バンドル可能なスクリプト一覧 ---")
    if not py_files:
        print("  [同じフォルダに *.py ファイルを配置してください]")
        return []
        
    for i, file_name in enumerate(py_files, 1):
        print(f"  [{i}] {file_name}")
    print("--------------------------------------")
    return py_files


def main():
    os.system("cls" if os.name == "nt" else "clear")
    print("===================================================")
    print("   ⚡ npip Transpiler - Auto-Analysis Edition ⚡")
    print("===================================================")

    while True:
        py_files = show_menu()
        print()
        try:
            cmd_input = input("npip bundle cmd (番号 または ファイル名)> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n終了します。")
            break

        if not cmd_input:
            continue

        if cmd_input.lower() == "exit":
            break

        if cmd_input.isdigit():
            idx = int(cmd_input) - 1
            if 0 <= idx < len(py_files):
                build_bundled_script(py_files[idx])
            else:
                print(f"❌ [ERROR] 番号が範囲外です")
        else:
            if os.path.exists(cmd_input):
                build_bundled_script(cmd_input)
            else:
                print("[ERROR] 対象のファイルが存在しません。")
        print("\n" + "="*50)


if __name__ == "__main__":
    main()
