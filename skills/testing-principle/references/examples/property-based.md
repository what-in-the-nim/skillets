# Property example · tests/unit/audio/test_chunks.py

Assume `split_audio` returns a list of byte chunks, fills every non-final chunk, and rejects nonpositive sizes with `ValueError`. The explicit example explains the contract. The property also catches reordered bytes, truncation, empty padding, and undersized intermediate chunks.

```python
import pytest
from hypothesis import given, strategies as st

from audio import split_audio


class TestAudioChunking:
    def test_preserves_partial_final_chunk(self):
        audio = b"abcdef"

        chunks = split_audio(audio, chunk_size=4)

        assert chunks == [b"abcd", b"ef"]

    def test_empty_input_produces_no_chunks(self):
        assert split_audio(b"", chunk_size=4) == []

    @given(
        audio=st.binary(min_size=1, max_size=4096),
        chunk_size=st.integers(min_value=1, max_value=512),
    )
    def test_preserves_bytes_in_full_chunks_and_one_final_chunk(
        self, audio, chunk_size
    ):
        chunks = split_audio(audio, chunk_size=chunk_size)

        assert b"".join(chunks) == audio
        assert all(len(chunk) == chunk_size for chunk in chunks[:-1])
        assert 0 < len(chunks[-1]) <= chunk_size

    @pytest.mark.parametrize("chunk_size", [0, -1])
    def test_rejects_nonpositive_chunk_size(self, chunk_size):
        audio = b"abc"

        with pytest.raises(ValueError):
            split_audio(audio, chunk_size=chunk_size)
```
