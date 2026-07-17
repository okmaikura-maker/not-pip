🐍 npip-transpiler

A lightning-fast, zero-dependency automated venv (virtual environment) transpiler designed to make Python automation smooth and error-free! ✨ 👍

It automatically scans your script's import statements and builds a sandboxed virtual environment in the background using a highly optimized setup (--without-pip + ensurepip). It completely eliminates Windows file lock headaches and environment clutter, launching your script in less than a second after the initial setup.

🚀 Features

Automatic Dependency Detection: Analyzes your code's imports dynamically and sets up required external packages automatically. No manual requirements.txt writing required.

Blazing-Fast venv Creation: Utilizes a customized bootstrapping trick (--without-pip combined with local ensurepip) to spin up virtual environments way faster than the standard venv command.

Sub-Second Launches: Skips the check entirely and boots your user code instantly (under 1 second) on consecutive runs if the environment is already prepared.

Clean Sandboxing: Isolates dependencies inside a local .npip_venv folder, keeping your main global Python environment 100% clean and pristine!

🛠️ How to Use (Quick 2-Step)

1. Run the Transpiler

Place your target scripts in the same folder as npip.py and start the tool:

python npip.py


Simply enter the number of the script you want to run from the interactive menu. The tool will auto-detect external packages (e.g., art, emoji), set them up, and execute your code automatically!

2. Run the Bundled Script Directly

Once generated, you can execute the *_bundled.py file directly without running npip.py again:

python test2_bundled.py


Subsequent runs will bypass the installer network check, giving you near-instant execution!

🎨 Demo Output

On the first run, it installs the necessary packages dynamically, then spits out crisp, clean results immediately:

📦 Creating virtual environment (.npip_venv)... (Fast-track)
🚀 Deploying pip locally...
📡 Setting up required packages ['art', 'emoji']...
🎨 Generating decoration art:
 _  _  ____  ____  ____      _  _  ____  _  _  _  _ 
( \( )(  _ \(_  _)(  _ \    ( \/ )( ___)( \( )( \/ )
 )  (  )___/ _)(_  )___/     \  /  )__)  )  (  \  / 
(_)\_)(__)  (____)(__)        \/  (____)(_)\_)  \/  

🐍 Python automation is truly amazing! ✨ 👍


⚙️ Requirements

Windows 10 / 11 (Supports macOS / Linux as well)

Python 3.10+ (Relies entirely on standard libraries)

📝 License

This project is open-sourced under the MIT License. Feel free to use, modify, and distribute!