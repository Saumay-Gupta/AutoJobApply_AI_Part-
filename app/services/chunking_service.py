from langchain_text_splitters import RecursiveCharacterTextSplitter


class ChunkingService:

    def __init__(self):

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=200, # change it to 700
            chunk_overlap=40, # change it to 100
            separators=[
                "\n\n",
                "\n",
                ". ",
                " ",
                ""
            ]
        )

    def split_resume(self, resume_text: str) -> list[str]:

        if not resume_text or not resume_text.strip():
            return []

        chunks = self.text_splitter.split_text(resume_text)

        return [
            chunk.strip()
            for chunk in chunks
            if chunk.strip()
        ]


chunking_service = ChunkingService()
