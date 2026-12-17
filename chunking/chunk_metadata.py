# This module handles metadata for chunks of data.


class ChunkMetadata:

    def __init__(self, chunk_id, source, start_pos, end_pos):
        self.chunk_id = chunk_id
        self.source = source
        self.start_pos = start_pos
        self.end_pos = end_pos

    def to_dict(self):
        return {
            "chunk_id": self.chunk_id,
            "source": self.source,
            "start_pos": self.start_pos,
            "end_pos": self.end_pos
        }


    

