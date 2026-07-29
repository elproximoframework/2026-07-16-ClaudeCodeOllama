import os
import shutil
import stat
import subprocess
from pathlib import Path

# ─── Importaciones con manejo de errores claros ────────────────────────────────
try:
    from github import Github, GithubException, Auth
except ImportError:
    raise SystemExit("[ERROR] Falta la librería PyGithub. Ejecuta: pip install PyGithub")

def load_env_file(env_path: Path):
    """Carga variables desde el archivo .env indicado."""
    if env_path.exists():
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, val = line.split("=", 1)
                    key = key.strip()
                    val = val.strip().strip("'\"")
                    if key:
                        os.environ.setdefault(key, val)
        print(f"[OK] Archivo .env cargado desde: {env_path}")
    else:
        print(f"[WARN] No se encontro el archivo .env en: {env_path}")

# Ruta al .env del proyecto
ENV_PATH = Path("D:/PropuestaCanalYoutube/2026-07-16-ClaudeCodeOllama/.env")
load_env_file(ENV_PATH)

CONFIG = {
    "GITHUB_TOKEN"      : os.environ.get("GITHUB_TOKEN", ""),
    "GITHUB_USERNAME"   : os.environ.get("GITHUB_USERNAME", "elproximoframework"),
    "REPO_NAME"         : "2026-07-16-ClaudeCodeOllama",
    "REPO_PRIVATE"      : False,
    "REPO_DESCRIPTION"  : "Recursos, tutoriales y pipeline para Claude Code Local con Ollama",
    "LOCAL_PROJECT_PATH": "D:/PropuestaCanalYoutube/2026-07-16-ClaudeCodeOllama",
}

def remove_readonly(func, path, excinfo):
    """Manejador para eliminar archivos de solo lectura (necesario para .git en Windows)."""
    os.chmod(path, stat.S_IWRITE)
    func(path)

def clean_local_git(project_path: str):
    """Elimina el repositorio git local (.git) si existe."""
    git_dir = Path(project_path) / ".git"
    if git_dir.exists():
        print(f"[CLEAN] Eliminando repositorio git local existente en {git_dir}...")
        try:
            shutil.rmtree(git_dir, onerror=remove_readonly)
            print("[OK] Repositorio git local eliminado.")
        except Exception as e:
            print(f"[ERROR] Error al eliminar el repositorio local: {e}")
            raise
    else:
        print("[INFO] No existe un repositorio git local previo.")

def run_git(cmd: list, cwd: str):
    """Ejecuta un comando git en el directorio indicado."""
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Git error en '{' '.join(cmd)}':\n{result.stderr}")
    return result.stdout.strip()

def create_repository(gh: Github) -> object:
    print("\n[PASO 1] Crear repositorio en GitHub")
    user = gh.get_user()

    try:
        repo = user.get_repo(CONFIG["REPO_NAME"])
        print(f"[WARN] El repositorio '{CONFIG['REPO_NAME']}' ya existe en GitHub.")
    except GithubException:
        repo = user.create_repo(
            name=CONFIG["REPO_NAME"],
            description=CONFIG["REPO_DESCRIPTION"],
            private=CONFIG["REPO_PRIVATE"],
            auto_init=False,
        )
        print(f"[OK] Repositorio creado en GitHub: {repo.html_url}")

    return repo

def init_and_push(repo) -> None:
    print("\n[PASO 2] Inicializar Git local y subir codigo")
    project_path = CONFIG["LOCAL_PROJECT_PATH"]
    remote_url = f"https://{CONFIG['GITHUB_TOKEN']}@github.com/{CONFIG['GITHUB_USERNAME']}/{CONFIG['REPO_NAME']}.git"

    # Inicializar el repositorio local
    run_git(["git", "init"], cwd=project_path)
    run_git(["git", "config", "user.name", CONFIG["GITHUB_USERNAME"]], cwd=project_path)
    run_git(["git", "config", "user.email", f"{CONFIG['GITHUB_USERNAME']}@gmail.com"], cwd=project_path)
    print("[OK] Repositorio local inicializado y configurado.")

    # Asegurarse de que estamos en la rama main
    run_git(["git", "checkout", "-B", "main"], cwd=project_path)

    # Configurar remote
    try:
        run_git(["git", "remote", "add", "origin", remote_url], cwd=project_path)
    except RuntimeError:
        run_git(["git", "remote", "set-url", "origin", remote_url], cwd=project_path)
    print("[OK] Remote 'origin' configurado.")

    # Añadir archivos y hacer commit
    run_git(["git", "add", "."], cwd=project_path)
    run_git(["git", "commit", "-m", "feat: initial commit for 2026-07-16-ClaudeCodeOllama"], cwd=project_path)
    print("[OK] Commit inicial creado en 'main'.")

    # Push a main
    print("[PUSH] Subiendo archivos a la rama 'main' en GitHub (push --force)...")
    run_git(["git", "push", "-u", "origin", "main", "--force"], cwd=project_path)
    print("[OK] Rama 'main' subida con exito a GitHub.")

def main():
    print("=" * 60)
    print(f"  SETUP GITHUB - {CONFIG['REPO_NAME']}")
    print("=" * 60)

    # Validar token
    if not CONFIG["GITHUB_TOKEN"]:
        raise SystemExit("[ERROR] GITHUB_TOKEN no configurado en el entorno ni en el .env de referencia.")

    # Conectar con GitHub
    auth = Auth.Token(CONFIG["GITHUB_TOKEN"])
    gh = Github(auth=auth)
    try:
        user = gh.get_user()
        print(f"Conectado a GitHub como: {user.login}")
    except GithubException as e:
        raise SystemExit(f"[ERROR] No se pudo conectar a GitHub: {e}")

    # Limpiar repositorio local previo
    clean_local_git(CONFIG["LOCAL_PROJECT_PATH"])

    # Crear el repositorio en GitHub
    repo = create_repository(gh)

    # Inicializar y subir código
    init_and_push(repo)

    print("\n" + "=" * 60)
    print("  PROCESO COMPLETADO CON EXITO")
    print("=" * 60)
    print(f"Repositorio: {repo.html_url}")
    print(f"Rama unica: main")

if __name__ == "__main__":
    main()
