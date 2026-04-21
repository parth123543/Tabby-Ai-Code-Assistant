from collections import Counter
import os


class RepoAnalyzer:

    def __init__(self,documents):

        self.documents=documents


    def detect_languages(self):

        counter=Counter()

        for doc in self.documents:

            lang=doc.get("language","unknown")

            counter[lang]+=1

        return dict(counter)


    def detect_framework(self):

        frameworks=set()

        for doc in self.documents:

            content=doc.get("content","").lower()

            if "react" in content:

                frameworks.add("React")

            if "next" in content:

                frameworks.add("Next.js")

            if "fastapi" in content:

                frameworks.add("FastAPI")

            if "django" in content:

                frameworks.add("Django")

            if "flask" in content:

                frameworks.add("Flask")

            if "express" in content:

                frameworks.add("Express")

        return list(frameworks)


    def important_files(self):

        important=[]

        for doc in self.documents:

            path=doc.get("file_path","").lower()

            if any(x in path for x in [

                "app.",
                "index.",
                "main.",
                "package.json",
                "readme"

            ]):

                important.append(path)

        return list(set(important))[:10]


    def file_count(self):

        files=set()

        for doc in self.documents:

            files.add(

                doc.get("file_path")

            )

        return len(files)


    def project_type(self):

        for doc in self.documents:

            path=doc.get("file_path","")

            if "package.json" in path:

                return "Frontend / Node project"

            if ".py" in path:

                return "Python project"

        return "Unknown"


    def summary(self):

        return {

            "languages":
            self.detect_languages(),

            "frameworks":
            self.detect_framework(),

            "important_files":
            self.important_files(),

            "total_files":
            self.file_count(),

            "project_type":
            self.project_type()

        }