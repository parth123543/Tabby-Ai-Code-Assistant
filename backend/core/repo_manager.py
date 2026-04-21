import os
import subprocess


class RepoManager:
    """
    Responsible for cloning and managing repositories.
    """

    def __init__(self, base_dir: str = "repos"):
        self.base_dir = base_dir

        if not os.path.exists(self.base_dir):
            os.makedirs(self.base_dir)

    def clone_repo(self, repo_url: str):

        repo_name = repo_url.split("/")[-1].replace(".git", "")

        repo_path = os.path.join(self.base_dir, repo_name)

        if os.path.exists(repo_path):
            print("Removing old repo")
            import shutil
            shutil.rmtree(repo_path)
        print("Cloning repository...")
        subprocess.run(

[
"git",
"clone",
"--depth","1",
"--single-branch",
"--no-tags",
repo_url,
repo_path

],

check=True,

stdout=subprocess.PIPE,

stderr=subprocess.PIPE

)

        return repo_path


repo_manager = RepoManager()


def clone_repo(repo_url: str):
    return repo_manager.clone_repo(repo_url)