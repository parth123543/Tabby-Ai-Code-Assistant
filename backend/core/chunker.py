class CodeChunker:

    def chunk_code(self, content: str, chunk_size: int = 800, overlap: int = 150):

        if not content:
            return []

        chunks = []

        start = 0
        if not content:
            return []
        length = len(content)

        while start < length:

            end = start + chunk_size

            if end < length:
                # try to split at newline
                newline_pos = content.rfind("\n", start, end)

                if newline_pos != -1:
                    end = newline_pos

            chunk = content[start:end]

            if chunk.strip():
                chunks.append(chunk)

            start = end - overlap

            if start < 0:
                start = 0

        return chunks