import os


class CodeParser:

    def __init__(self, repo_path):

        self.repo_path = repo_path

        self.allowed_extensions = [

            ".py",".js",".ts",".tsx",".jsx",

            ".css",".html",".json",

            ".md",".java",".cpp",".c"

        ]

        self.ignore_folders = [

            "node_modules",

            ".git",

            "dist",

            "build",

            "__pycache__",

            ".next",

            "venv"

        ]


    def should_skip(self,path):

        for folder in self.ignore_folders:

            if f"/{folder}" in path:
                return True

        return False


    def valid_file(self,file):

        return any(

            file.lower().endswith(ext)

            for ext in self.allowed_extensions

        )


    def read_file(self,path):

        try:

            with open(

                path,

                "r",

                encoding="utf-8",

                errors="ignore"

            ) as f:

                return f.read()

        except:

            return ""


    def build_documents(self):

        documents=[]

        for root,dirs,files in os.walk(self.repo_path):

            if self.should_skip(root):
                continue


            for file in files:

                if not self.valid_file(file):
                    continue


                full_path=os.path.join(root,file)

                content=self.read_file(full_path)

                if not content.strip():
                    continue


                documents.append({

                    "file_path":full_path.replace("\\","/"),

                    "content":content

                })


        return documents