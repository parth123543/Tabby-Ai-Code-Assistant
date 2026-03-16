class CodeChunker:

    def chunk_code(self, content, chunk_size=600):

        chunks = []

        start = 0

        while start < len(content):

            end = start + chunk_size

            chunk = content[start:end]

            chunks.append(chunk)

            start += chunk_size

        return chunks